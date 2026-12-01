"""Game-local audio playback and explicit 2D distance/pan mixing."""
from pathlib import Path
from math import isfinite, hypot, cos, sin, radians, log10
from sfml.audio import Sound, SoundBuffer, Music, Status
from sfml.system import Vector2, seconds
from ..core import Entity, Signal
from .cue import SoundCue


class AudioPlayer(Entity):
    finished = Signal()
    _is_audio_player = True

    def __init__(self, audio=None, *, name=None, autoplay=False, loop=False, stream=False,
                 volume=100, pitch_scale=1, max_polyphony=1, bus='SFX', priority=0, loop_region=None):
        super().__init__(name)
        self._audio = None
        self._buffer = None
        self._voices = []
        self._voice_pitch = {}
        self._voice_buffers = {}
        self._auxiliary = {}
        self.priority = priority
        self.loop_region = loop_region
        self._volume = 100.0
        self._pitch_scale = 1.0
        self._stream_paused = False
        self._max_polyphony = 1
        self._loop = bool(loop)
        self._autoplay = bool(autoplay)
        self._stream = bool(stream)
        self.bus = bus
        self.audio = audio
        self.volume = volume
        self.pitch_scale = pitch_scale
        self.max_polyphony = max_polyphony

    @property
    def audio(self): return self._audio
    @audio.setter
    def audio(self,value):
        if value is not None and not isinstance(value,(str,Path,SoundBuffer,SoundCue)):
            raise TypeError('audio must be a path, SoundBuffer, SoundCue or None')
        self.stop()
        self._audio = value
        self._buffer = value if isinstance(value,SoundBuffer) else None
    @property
    def volume(self): return self._volume
    @volume.setter
    def volume(self,value):
        if not isfinite(value) or not 0 <= value <= 100: raise ValueError('Volume must be in [0,100]')
        self._volume = float(value)
        self._configure_all()
    @property
    def volume_db(self): return 20*log10(self.volume/100) if self.volume else float('-inf')
    @volume_db.setter
    def volume_db(self,value):
        if value == float('-inf'): self.volume = 0
        elif not isfinite(value) or value > 0: raise ValueError('volume_db must be at most 0 dB')
        else: self.volume = 100*10**(value/20)
    @property
    def pitch_scale(self): return self._pitch_scale
    @pitch_scale.setter
    def pitch_scale(self,value):
        if not isfinite(value) or value <= 0: raise ValueError('Pitch must be positive and finite')
        self._pitch_scale = float(value)
        self._configure_all()
    @property
    def loop(self): return self._loop
    @loop.setter
    def loop(self,value):
        self._loop = bool(value)
        self._configure_all()
    @property
    def autoplay(self): return self._autoplay
    @autoplay.setter
    def autoplay(self,value): self._autoplay = bool(value)
    @property
    def stream(self): return self._stream
    @stream.setter
    def stream(self,value): self._stream = bool(value)
    @property
    def max_polyphony(self): return self._max_polyphony
    @max_polyphony.setter
    def max_polyphony(self,value):
        if not isinstance(value,int) or value < 1: raise ValueError('Polyphony must be a positive integer')
        self._max_polyphony = value
        while len(self._voices) > value: self._drop_voice(self._voices[0])

    @property
    def priority(self):
        return self._priority

    @priority.setter
    def priority(self, value):
        if type(value) is not int:
            raise TypeError('Audio priority must be an integer')
        self._priority = value

    @property
    def loop_region(self):
        """Start and end time of the loop in seconds for streamed music."""
        return self._loop_region

    @loop_region.setter
    def loop_region(self, value):
        if value is not None:
            start, end = value
            if not all(isfinite(time) for time in (start, end)) or not 0 <= start < end:
                raise ValueError('Loop region needs an ordered start and end')
            value = (start, end)
        self._loop_region = value
        for voice in self._voices:
            if isinstance(voice, Music):
                self._apply_loop_region(voice)

    def _apply_loop_region(self, voice):
        start, end = self.loop_region or (0, voice.duration.seconds)
        if end > voice.duration.seconds + 1e-6:
            raise ValueError('Loop region exceeds the music duration')
        voice.loop_points = seconds(start), seconds(end - start)
    @property
    def playing(self): return any(voice.status != Status.STOPPED for voice in self._voices)
    @playing.setter
    def playing(self,value):
        if value and not self.playing: self.play()
        elif not value: self.stop()
    @property
    def stream_paused(self): return self._stream_paused
    @stream_paused.setter
    def stream_paused(self,value):
        self._stream_paused = bool(value)
        self._audio_update(suspended=self.game is not None and not self.can_process())
    @property
    def bus(self):
        return self._bus

    @bus.setter
    def bus(self, value):
        if not isinstance(value, str) or not value or value != value.strip():
            raise ValueError('Name must be a nonempty audio bus name')
        if self.game is not None:
            self.game.audio[value]
        self._bus = value
        self._configure_all()

    @property
    def effective_volume(self):
        gain = self.game.audio._gain(self.bus) if self.game else 1.0
        return self.volume * gain
    @property
    def pan(self): return 0.0

    def _effect_levels(self):
        reverb = self.game.audio._reverb_gain(self.bus) if self.game is not None else 0
        return {'reverb': reverb}

    def _configure(self,voice):
        voice.spatialization_enabled = False
        voice.relative_to_listener = True
        voice.volume = self.effective_volume
        voice.pan = self.pan
        voice.pitch = self.pitch_scale * self._voice_pitch.get(id(voice), 1)
        voice.loop = self.loop
        associated = self._auxiliary.get(id(voice))
        if associated:
            levels = self._effect_levels()
            if 'lowpass' in associated:
                voice.volume *= 1-levels.get('lowpass', 0)
            for effect, (extra, _) in associated.items():
                extra.volume = self.effective_volume * levels.get(effect, 0)
                extra.pan = voice.pan
                extra.pitch = voice.pitch
                extra.loop = voice.loop

    def _prepare_effects(self, voice):
        buffer = self._voice_buffers.get(id(voice))
        if buffer is None or self.game is None or voice.status == Status.STOPPED:
            return
        effects = self._effect_levels()
        if not any(effects.values()):
            return
        associated = self._auxiliary.setdefault(id(voice), {})
        for effect, gain in effects.items():
            if gain and effect not in associated:
                altered = self.game.audio._effect_buffer(buffer, effect, self.loop)
                extra = Sound(altered)
                extra.volume = 0
                extra.spatialization_enabled = False
                extra.relative_to_listener = True
                extra.play()
                extra.playing_offset = voice.playing_offset
                associated[effect] = extra, altered

    def _configure_all(self):
        for voice in self._voices: self._configure(voice)

    def play(self, from_position=0.0):
        if self.audio is None: raise ValueError('Set audio before calling play()')
        if not isfinite(from_position) or from_position < 0: raise ValueError('Playback position cannot be negative')
        audio, pitch = self.audio._select() if isinstance(self.audio, SoundCue) else (self.audio, 1)
        buffer = None
        if self.stream and isinstance(audio,(str,Path)):
            resources = self.game.resources if self.game else None
            voice = (resources._native_asset(Music, resources.resolve(audio))
                     if resources else Music.from_file(str(Path(audio))))
            if self.loop_region is not None:
                self._apply_loop_region(voice)
        else:
            buffer = audio if isinstance(audio, SoundBuffer) else self._buffer
            if buffer is None:
                if self.game:
                    with self.game._using_scope(self.scope):
                        buffer = self.game.resources.get_sound(audio)
                else:
                    buffer = SoundBuffer.from_file(str(audio))
                if not isinstance(self.audio, SoundCue):
                    self._buffer = buffer
            voice = Sound(buffer)
        if self.game is not None and not self.game.audio._request_voice(self):
            return
        self._voice_pitch[id(voice)] = pitch
        if buffer is not None:
            self._voice_buffers[id(voice)] = buffer
        self._configure(voice)
        while len(self._voices) >= self.max_polyphony: self._drop_voice(self._voices[0])
        self._voices.append(voice)
        voice.play()
        voice.playing_offset = seconds(from_position)
        if self.stream_paused or self.game is not None and (self.game.suspended or not self.can_process()): voice.pause()

    def _drop_voice(self, voice):
        voice.stop()
        self._voices.remove(voice)
        for extra, _ in self._auxiliary.pop(id(voice), {}).values():
            extra.stop()
        self._voice_pitch.pop(id(voice), None)
        self._voice_buffers.pop(id(voice), None)

    def stop(self):
        for voice in tuple(self._voices): self._drop_voice(voice)

    def pause(self): self.stream_paused = True
    def resume(self): self.stream_paused = False

    def seek(self,position):
        if not isfinite(position) or position < 0: raise ValueError('Playback position cannot be negative')
        for voice in self._voices:
            voice.playing_offset = seconds(position)
            for extra, _ in self._auxiliary.get(id(voice), {}).values():
                extra.playing_offset = seconds(position)

    def get_playback_position(self):
        return self._voices[-1].playing_offset.seconds if self._voices else 0.0

    def _audio_update(self,*,suspended=False):
        had_voices = bool(self._voices)
        for voice in tuple(self._voices):
            wet = self._auxiliary.get(id(voice), {}).get('reverb')
            audible_tail = wet and wet[0].status != Status.STOPPED and self._effect_levels().get('reverb',0) > 0
            if voice.status == Status.STOPPED and not audible_tail:
                self._drop_voice(voice)
        for voice in self._voices:
            self._prepare_effects(voice)
            self._configure(voice)
            for sample in (voice, *(extra for extra, _ in self._auxiliary.get(id(voice), {}).values())):
                if suspended or self.stream_paused:
                    if sample.status == Status.PLAYING: sample.pause()
                elif sample.status == Status.PAUSED: sample.play()
        if had_voices and not self._voices: self.finished.emit()

    def on_added(self):
        self.game.audio[self.bus]
        self._configure_all()
        if self.autoplay and not self.playing: self.play()
    def on_removed(self):
        self.stop()
        self._buffer = self.audio if isinstance(self.audio, SoundBuffer) else None


class PositionalAudio(AudioPlayer):
    def __init__(self, audio=None, *, position=(0,0), max_distance=2000, attenuation=1,
                 panning_strength=1, panning_distance=400, occlusion_mask=0, occluded_gain=.35, **options):
        # These fields are needed before AudioPlayer's property setters run.
        self._max_distance = 2000.0
        self._attenuation = 1.0
        self._panning_strength = 1.0
        self._panning_distance = 400.0
        self.occlusion_mask = occlusion_mask
        self.occluded_gain = occluded_gain
        self._occlusion = 1.0
        self._occluded = False
        super().__init__(audio,**options)
        self.position = position
        self.max_distance = max_distance
        self.attenuation = attenuation
        self.panning_strength = panning_strength
        self.panning_distance = panning_distance

    @property
    def max_distance(self): return self._max_distance
    @max_distance.setter
    def max_distance(self,value):
        if not isfinite(value) or value <= 0: raise ValueError('max_distance must be positive')
        self._max_distance = float(value)
        self._configure_all()
    @property
    def attenuation(self): return self._attenuation
    @attenuation.setter
    def attenuation(self,value):
        if not isfinite(value) or value <= 0: raise ValueError('Attenuation must be positive')
        self._attenuation = float(value)
        self._configure_all()
    @property
    def panning_strength(self): return self._panning_strength
    @panning_strength.setter
    def panning_strength(self,value):
        if not isfinite(value) or value < 0: raise ValueError('Panning strength cannot be negative')
        self._panning_strength = float(value)
        self._configure_all()
    @property
    def panning_distance(self): return self._panning_distance
    @panning_distance.setter
    def panning_distance(self,value):
        if not isfinite(value) or value <= 0: raise ValueError('Panning distance must be positive')
        self._panning_distance = float(value)
        self._configure_all()

    def _listener_pose(self):
        listener = self.game.audio_listener if self.game else None
        if listener:
            origin,angle = listener.position,radians(listener.rotation)
        elif self.game and self.game.camera and self.game.camera.enabled:
            origin,angle = self.game.camera.screen_center,radians(self.game.camera.view_rotation)
        else:
            origin,angle = (self.game.size/2 if self.game else Vector2(0,0)),0
        return origin, angle

    def _relative(self):
        origin, angle = self._listener_pose()
        delta = self.position-origin
        return Vector2(delta.x*cos(angle)+delta.y*sin(angle),-delta.x*sin(angle)+delta.y*cos(angle))

    @property
    def occluded_gain(self):
        return self._occluded_gain

    @occluded_gain.setter
    def occluded_gain(self, value):
        if not isfinite(value) or not 0 <= value <= 1:
            raise ValueError('Occluded gain must be in [0, 1]')
        self._occluded_gain = value

    @property
    def occlusion_mask(self):
        return self._occlusion_mask

    @occlusion_mask.setter
    def occlusion_mask(self, value):
        if type(value) is not int or not 0 <= value <= 0xffffffff:
            raise ValueError('Occlusion needs a 32-bit collision mask')
        self._occlusion_mask = value

    def _audio_update(self, *, suspended=False):
        self._occlusion = 1.0
        self._occluded = False
        if self.playing and self.game and self.game._physics is not None and self.occlusion_mask:
            origin, _ = self._listener_pose()
            listener = self.game.audio_listener
            ignore = (listener.target,) if listener else ()
            if self.game.physics.raycast(origin, self.position, mask=self.occlusion_mask, exclude=ignore):
                self._occlusion = self.occluded_gain
                self._occluded = True
        super()._audio_update(suspended=suspended)

    def _effect_levels(self):
        return {**super()._effect_levels(), 'lowpass': int(self._occluded)}

    @property
    def effective_volume(self):
        delta = self._relative()
        gain = max(0,1-hypot(delta.x,delta.y)/self.max_distance)**self.attenuation
        return super().effective_volume * gain * self._occlusion
    @property
    def pan(self):
        return max(-1,min(1,self._relative().x/self.panning_distance*self.panning_strength))


class AudioListener(Entity):
    def __init__(self,name=None,*,target=None):
        super().__init__(name)
        self._target = None
        self._offset = Vector2(0,0)
        self.target = target
    @property
    def target(self): return self._target
    @target.setter
    def target(self,value):
        if value is not None and not isinstance(value,Entity) and not callable(value):
            raise TypeError('Listener target must be an Entity, callable or None')
        self._target = value
    @property
    def offset(self): return Vector2(*self._offset)
    @offset.setter
    def offset(self,value): self._offset = self._vector(value)
    def _listener_update(self):
        if self.target is not None:
            point = self.target() if callable(self.target) else self.target.position
            self.position = self._vector(point)+self.offset
    @property
    def current(self): return self.game is not None and self.game.audio_listener is self
    @current.setter
    def current(self,value):
        if value: self.make_current()
        elif self.current: self.game.audio_listener = None
    def make_current(self):
        if self.game is None: raise RuntimeError('Add the listener to the Game first')
        self._listener_update()
        self.game.audio_listener = self
    def on_added(self):
        if self.game.audio_listener is None: self.make_current()
    def on_removed(self):
        if self.current: self.game.audio_listener = None


__all__ = ['AudioPlayer','PositionalAudio','AudioListener','SoundCue']
