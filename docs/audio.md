# Audio

[TR](audiotr.md) · [Documentation](index.md)

**How do I play a sound?** Put an audio file in the asset folder, add an `AudioPlayer` to the game and call `play()`. The snippets below use a `Game` with the asset directory configured.

Use WAV or Ogg Vorbis for the examples. The audio tutorial shows how to
generate a WAV with Python. [Audio tutorial](tutorials/en/tutorial6.md)

## Sound effects, music and listening

```python
from doku2d import AudioPlayer, PositionalAudio, AudioListener

music = game.add(AudioPlayer("music.ogg", bus="Music", stream=True, loop=True,
                            autoplay=True, volume=40))
click = game.add(AudioPlayer("click.wav", max_polyphony=4))
click.play()

listener = game.add(AudioListener(target=player))
water = game.add(PositionalAudio("water.wav", position=(500, 300),
                                 max_distance=700, autoplay=True, loop=True))
```

`AudioPlayer` plays independently of position. `PositionalAudio` computes volume and stereo balance from a 2D location. `AudioListener` defines where the player hears from. Use `target` to follow an object and `offset` to adjust the listening position. The first listener becomes current automatically. Change it with `make_current()`. With no listener, audio uses the active camera or the screen center. The listener's rotation turns the stereo axis.

Set `volume` from 0 to 100, `volume_db` up to 0 dB, and a positive `pitch_scale` for playback rate and pitch. Use `loop`, `autoplay` and `max_polyphony` as needed. The source can be a file path or an SFML `SoundBuffer`. `game.resources.get_sound` caches buffered effects. `stream=True` uses SFML Music to stream longer tracks without loading the complete file into memory.

Use `play(from_position=0)`, `stop()`, `pause()`, `resume()`, `seek(seconds)` and `get_playback_position()`. `stream_paused` reports a manual pause. `playing` still includes paused sounds that have not ended. The `finished` signal has no arguments and fires when the last voice finishes naturally. Calling `stop()` stops playback without that event. The oldest voice stops when the player exceeds its polyphony limit. Removing the player stops its voices.

The game pauses ordinary sounds at their playback position and resumes them on return. Set `process_mode="always"` for audio that continues through a pause menu. A voice paused manually stays paused after the game resumes.

Beyond `max_distance` the source is silent. Attenuation follows `volume * max(0, 1-distance/max_distance) ** attenuation`. `panning_distance` is the horizontal distance at which stereo balance reaches the side. `panning_strength=0` centers it. Read `effective_volume` and `pan` for the computed values. The calculation belongs to the game instance. Audio plays through the operating system's selected device and speaker configuration.

## Audio buses

```python
game.audio['Master'].volume = 80
game.audio['Music'].volume = 55
game.audio['SFX'].muted = True

game.audio.add_bus('Ambience', volume=70)
water.bus = 'Ambience'
```

Each game has `Master`, `Music` and `SFX`. A player defaults to `SFX`. Its level is multiplied by the group and master levels, and positional players also apply attenuation. Changes to bus volume and mute take effect during playback. A muted bus continues progressing through the track.

Create additional groups with `game.audio.add_bus("Ambience", volume=70)`. Use `duck(source, target, amount=...)` to lower one bus while another is active. To remember levels and mute settings across runs, turn on [player preferences](runtime.md#player-preferences). [AudioMixer reference](api-reference.md#audiomixer)

## Variations, reverb and priority

### Sound variants

`SoundCue` picks a sample and a pitch in the configured range each time it plays. Call `steps.play()` on each footstep.

```python
from doku2d import SoundCue

grass_step = SoundCue(
    ['res://audio/grass-1.wav', 'res://audio/grass-2.wav'],
    pitch_range=(0.95, 1.05),
)
steps = game.add(AudioPlayer(grass_step, bus='SFX'))
steps.play()
```

### Reverb zones

Define the center and dimensions in world coordinates. Reverb fades in and out as the listener crosses the zone. `wet` sets how much of the mix is reverb. This example affects buffered effects on `SFX`.

```python
from doku2d import AudioReverbZone

game.add(AudioReverbZone(position=(640, 320), size=(300, 180),
                         bus='SFX', wet=0.35, fade=0.25))
```

### Voice priority

Set a bus's `voice_limit` to bound simultaneous voices. A higher-priority warning can take the place of a lower-priority ambience sound when the group is full.

```python
game.audio['SFX'].voice_limit = 24
leaves = game.add(AudioPlayer('res://audio/leaves.wav', bus='SFX', priority=0))
warning = game.add(AudioPlayer('res://audio/warning.wav', bus='SFX', priority=10))
```

### Occlusion and music transitions

`occlusion_mask` selects the collision layers that can block sound. If a body on one of those layers sits between the listener and source, `occluded_gain` scales the volume. Buffered effects also lose high frequencies. Streams change volume.

```python
water = game.add(PositionalAudio('res://audio/water.wav', position=(500, 300),
                                 occlusion_mask=2, occluded_gain=0.35))
exploration = game.add(AudioPlayer('res://audio/explore.ogg', bus='Music',
                                    stream=True, loop=True, loop_region=(4, 28)))
combat = game.add(AudioPlayer('res://audio/combat.ogg', bus='Music', stream=True, loop=True))
exploration.play()
game.audio.crossfade_music(exploration, combat, duration=0.8)
```

`loop_region` takes start and end times in seconds. The first pass starts at the beginning. Later passes repeat the chosen segment.
