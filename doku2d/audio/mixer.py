"""Independent volume and mute controls for each game's audio buses."""
from math import isfinite
from collections import OrderedDict
from dataclasses import dataclass
from types import MappingProxyType
from sfml.audio import Status


@dataclass
class _Ducking:
    amount: float
    attack: float
    release: float
    level: float = 0.0


class AudioBus:
    def __init__(self, mixer, name, volume, muted):
        self._mixer = mixer
        self._name = name
        self._volume = self._checked_volume(volume)
        self._muted = bool(muted)
        self.voice_limit = None

    @property
    def voice_limit(self):
        """Maximum simultaneous playback voices for this bus, or None."""
        return self._voice_limit

    @voice_limit.setter
    def voice_limit(self, value):
        if value is not None and (type(value) is not int or value < 1):
            raise ValueError('Voice limit must be a positive integer or None')
        self._voice_limit = value

    @staticmethod
    def _checked_volume(value):
        if not isfinite(value) or not 0 <= value <= 100:
            raise ValueError('Audio bus volume must be in [0, 100]')
        return float(value)

    @property
    def name(self):
        return self._name

    @property
    def volume(self):
        return self._volume

    @volume.setter
    def volume(self, value):
        value = self._checked_volume(value)
        if value != self._volume:
            self._volume = value
            self._mixer._refresh(self.name)

    @property
    def muted(self):
        return self._muted

    @muted.setter
    def muted(self, value):
        value = bool(value)
        if value != self._muted:
            self._muted = value
            self._mixer._refresh(self.name)

    @property
    def _gain(self):
        return 0.0 if self.muted else self.volume / 100


class AudioMixer:
    """Master scales every bus. Music and SFX are available by default."""

    def __init__(self, game, *, preferences=None, save=None):
        self._game = game
        self._buses = {}
        self._ducking = {}
        self._reverb_zones = set()
        self._reverb_levels = {}
        self._effect_buffers = OrderedDict()
        self._preferences = dict(preferences) if isinstance(preferences, dict) else {}
        self._save_preferences = save
        for name in ('Master', 'Music', 'SFX'):
            self.add_bus(name)

    @property
    def buses(self):
        return MappingProxyType(self._buses)

    def __getitem__(self, name):
        return self._buses[name]

    def add_bus(self, name, *, volume=100, muted=False):
        if not isinstance(name, str) or not name or name != name.strip():
            raise ValueError('Name must be a nonempty audio bus name')
        if name in self._buses:
            raise ValueError(f'Audio bus already exists: {name}')
        saved = self._preferences.get(name)
        if isinstance(saved, dict):
            saved_volume, saved_mute = saved.get('volume'), saved.get('muted')
            if type(saved_volume) in (int, float) and 0 <= saved_volume <= 100:
                volume = saved_volume
            if isinstance(saved_mute, bool):
                muted = saved_mute
        bus = AudioBus(self, name, volume, muted)
        self._buses[name] = bus
        return bus

    def _gain(self, name):
        master = self['Master']._gain * self.duck_gain('Master')
        return master if name == 'Master' else master * self[name]._gain * self.duck_gain(name)

    def _request_voice(self, player):
        limit = self[player.bus].voice_limit
        if limit is None:
            return True
        voices = [(entity, voice) for entity in self._game.objects
                  if getattr(entity, '_is_audio_player', False) and entity.bus == player.bus
                  for voice in entity._voices if voice.status != Status.STOPPED]
        own = sum(entity is player for entity, _ in voices)
        if len(voices) - (own >= player.max_polyphony) < limit:
            return True
        entity, voice = min(voices, key=lambda pair: pair[0].priority)
        if entity.priority > player.priority:
            return False
        entity._drop_voice(voice)
        if not entity.playing:
            entity.finished.emit()
        return True

    def _effect_buffer(self, source, kind, loop):
        from .effects import _buffer_effect

        key = id(source), kind, loop
        if key not in self._effect_buffers:
            self._effect_buffers[key] = source, _buffer_effect(source, kind, loop)
            if len(self._effect_buffers) > 24:
                self._effect_buffers.popitem(last=False)
        else:
            self._effect_buffers.move_to_end(key)
        return self._effect_buffers[key][1]

    def _discard_effects(self, source):
        for key in tuple(self._effect_buffers):
            if key[0] == id(source):
                del self._effect_buffers[key]

    def _reverb_gain(self, name):
        return max(self._reverb_levels.get(name, (0,0))[0], self._reverb_levels.get('Master', (0,0))[0])

    def _update_reverb(self, dt):
        if not self._reverb_zones and not self._reverb_levels:
            return
        game = self._game
        listener = game.audio_listener
        position = listener.position if listener else (game.camera.screen_center if game.camera and game.camera.enabled else game.size/2)
        goals = {}
        for zone in self._reverb_zones:
            if zone._contains(position) and zone._wet > goals.get(zone._bus, (0,0))[0]:
                goals[zone._bus] = (zone._wet, zone._fade)
        for name in self._reverb_levels.keys() | goals.keys():
            level, previous_fade = self._reverb_levels.get(name, (0,0))
            goal, fade = goals.get(name, (0,previous_fade))
            change = dt/fade if fade else 1
            level = max(level-change, min(level+change, goal))
            if level or goal:
                self._reverb_levels[name] = level, fade
            else:
                self._reverb_levels.pop(name, None)

    def crossfade_music(self, outgoing, incoming, *, duration=0.5):
        """Start the incoming player and fade out the outgoing player."""
        if outgoing is incoming or any(player.game is not self._game for player in (outgoing, incoming)):
            raise ValueError('Crossfade needs two different players in this game')
        if not isfinite(duration) or duration < 0:
            raise ValueError('Crossfade duration must be finite and nonnegative')
        first, second = outgoing.volume, incoming.volume
        if not duration:
            incoming.play()
            outgoing.stop()
            return None
        incoming.volume = 0
        try:
            incoming.play()
        except Exception:
            incoming.volume = second
            raise
        if not incoming.playing:
            incoming.volume = second
            return None
        tween = self._game.create_tween(owner=incoming)
        tween.tween_property(outgoing, 'volume', 0, duration)
        tween.parallel().tween_property(incoming, 'volume', second, duration)

        def finish():
            outgoing.stop()
            outgoing.volume = first

        tween.finished.connect(finish, one_shot=True)
        return tween

    def duck(self, source, target, *, amount=55, attack=.18, release=.45):
        """Reduce target volume by a percentage while source is playing."""
        self[source], self[target]
        if source == target or not all(isfinite(value) and value >= 0 for value in (amount, attack, release)) or amount > 100:
            raise ValueError('Ducking needs two buses, a percentage from 0 to 100, and nonnegative times')
        previous = self._ducking.get((source, target))
        self._ducking[source, target] = _Ducking(amount/100, attack, release,
                                                previous.level if previous is not None else 0.0)

    def remove_ducking(self, source, target):
        self._ducking.pop((source, target), None)

    def duck_gain(self, name):
        """Current ducking multiplier for a bus, independently of its volume."""
        return 1-max((rule.level for (_, target), rule in self._ducking.items() if target == name), default=0)

    def _update_ducking(self, dt):
        if not self._ducking:
            return
        sources = {entity.bus for entity in self._game.objects if getattr(entity, '_is_audio_player', False)
                   and entity.playing and entity.can_process() and not entity.stream_paused
                   and entity.volume > 0 and self[entity.bus]._gain > 0}
        for (source, _), rule in self._ducking.items():
            goal, duration = (rule.amount, rule.attack) if source in sources else (0, rule.release)
            delta = rule.amount*dt/duration if duration and rule.amount else abs(goal-rule.level)
            rule.level = max(rule.level-delta, min(rule.level+delta, goal))

    def _refresh(self, name):
        if self._save_preferences is not None:
            bus = self[name]
            self._preferences[name] = {'volume': bus.volume, 'muted': bus.muted}
            self._save_preferences(dict(self._preferences))
        for entity in self._game.objects:
            if getattr(entity, '_is_audio_player', False) and (name == 'Master' or entity.bus == name):
                entity._configure_all()
