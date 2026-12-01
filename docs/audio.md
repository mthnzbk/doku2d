# Audio

[TR](audiotr.md) · [Documentation](index.md)

**How do I play one sound?** Put a WAV file in the asset folder and use an `AudioPlayer` in a running game.

```python
from doku2d import AudioPlayer

chime = game.add(AudioPlayer('res://chime.wav'))
chime.play()
```

The [tutorial sound step](tutorials/en/tutorial6.md) generates a WAV with Python. Use `play(from_position=...)`, `seek()`, `pause()`, `resume()` or `stop()` to control playback. Use `autoplay=True` to start on registration, `loop=True` to repeat, `max_polyphony` for concurrent copies on one player and `pitch_scale` for playback pitch. Volume is 0–100 and `volume_db` provides a decibel scale.

## Music

```python
music = game.add(AudioPlayer('res://music.ogg', bus='Music', stream=True, loop=True))
music.play()
```

Use `loop_region=(4, 28)` to begin with the intro and loop a time range in a streamed track. Use `game.audio.crossfade_music(old, new, duration=.8)` to fade between two registered players. Streamed packed files are read into memory to open them from the protected archive. Use WAV or Ogg Vorbis for portable examples.

## Position and listening

`PositionalAudio` changes volume with distance and pans left or right. Place an `AudioListener(target=player)` to listen from a moving character. A camera or the game center is the fallback when there is no listener. Adjust `max_distance`, `attenuation`, `panning_distance` and `panning_strength`. Set `occlusion_mask` to choose which physics layers block a sound. `occluded_gain` attenuates it and buffered sounds also lose high frequencies.

## Buses, variants and effects

```python
game.audio['Music'].volume = 55
game.audio.add_bus('Ambience', volume=70)
game.audio['SFX'].voice_limit = 24
```

The `Master` bus scales the other buses. `SFX` is the default. Muting a bus silences it while playback advances. Use `duck(source, target, amount=...)` to reduce one group while another plays. Assign higher `priority` to important players when a bus has a voice limit. A `SoundCue([...], pitch_range=(.95, 1.05))` chooses a sound variant on each play. An `AudioReverbZone` gradually adds reverb to buffered effects when the listener enters its rectangle.

Doku2D can persist bus levels, mute and input settings when the project enables preferences. [Mixer API](api-reference.md#audiomixer) · [Project settings](project.md)

## Occlusion and music transitions

When a body on `occlusion_mask` stands between a `PositionalAudio` source and the listener, the engine applies `occluded_gain`. Buffered sounds also lose some high frequencies. Streams only change volume.

```python
water = game.add(PositionalAudio('res://audio/water.wav', position=(500, 300),
                                 occlusion_mask=2, occluded_gain=.35))
explore = game.add(AudioPlayer('res://audio/explore.ogg', bus='Music',
                               stream=True, loop=True, loop_region=(4, 28)))
combat = game.add(AudioPlayer('res://audio/combat.ogg', bus='Music', stream=True, loop=True))
explore.play()
game.audio.crossfade_music(explore, combat, duration=.8)
```

The loop points are in seconds. The first pass starts at the beginning. Later passes repeat the specified range. Read playback time with `get_playback_position()` and use the player's `finished` signal for a non-looping sound.
