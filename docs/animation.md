# Animation and motion

[TR](animationtr.md) · [Documentation](index.md)

**How do I play a sprite animation?** Give `AnimatedSprite` the frame size, define a clip and call `play()`.

## Sprite animation

This example needs a sheet of at least eight 32 × 32 frames named `hero.png` in the asset folder. The starter's `player.png` uses 24 × 32 frames if you want to use it instead.

```python
from doku2d import AnimatedSprite

sprite = AnimatedSprite("hero.png", frame_size=(32, 32))
sprite.add_animation("idle", [0, 1], fps=4)
sprite.add_animation("walk", [2, 3, 4, 5], fps=10)
sprite.add_animation("hit", [6, 7], fps=12, loop=False)
sprite.play("idle")

# Attach it to a physics body.
player.sprite = sprite
# For a standalone sprite, use game.add(sprite).
```

Frame IDs count left to right and top to bottom. `sprite.frame` is the current index within the selected clip. Repeating `play("walk")` keeps the current frame. `pause()` keeps the position and `stop()` resets to the first frame. Use `speed_scale` and `play(..., speed=-1, from_end=True)` to control playback, and `flip_h`, `flip_v`, `offset` and `scale` to adjust the artwork. Use `play("walk_east", preserve_phase=True)` to keep cycle progress between looping clips.

`animation_changed`, `frame_changed`, `animation_looped` and `animation_finished` have no arguments. A non-looping clip emits its finished signal once. Add a marker for footsteps, dust or other game events.

```python
sprite.add_animation("run_south", [0, 1, 2, 3], fps=10,
                     markers={1: "footstep", 3: ("footstep", "dust")})
sprite.marker_reached.connect(on_marker)  # on_marker(marker, animation, frame)
```

The indices start at zero within the clip. If a single update passes several markers, they fire in sequence. Switching clips with preserved phase avoids repeating the marker at the preserved position.

To define multiple clips at once, import `Animation` and assign `sprite.sprite_frames = {"walk": Animation((0, 1, 2), 10, True)}`. The getter exposes a read-only view. For an attached sprite, the body handles updating, drawing and pausing the sprite in its local coordinates. Register the body with the game. Frames can also come from a sprite atlas. [AnimatedSprite reference](api-reference.md#animatedsprite)

### Top-down characters

Once the directional clips exist, attach the sprite to the moving body.

```python
player.sprite = sprite
motion = sprite.follow_motion(player, directions=8)
```

Use names such as `idle_south`, `run_east` or `run_north_east`. Four directions use the cardinal axes. Eight include diagonals. A missing clip falls back to a directionless clip such as `idle` or `run`. Pass `idle="stand"` and `run="walk"` to use different names. The character starts facing south. When it stops, `motion.facing` keeps the last direction. Switching directions while running keeps the cycle phase. Prepare the artwork for each direction you want to show. This also works for NPCs moved by `navigate_to()`. A platform character can use idle, running, jumping and falling clips. [MotionAnimation reference](api-reference.md#motionanimation)

## Tween

A tween changes a value over time. In an entity method, call `self.create_tween()` to bind it to that entity.

```python
tween = self.create_tween()
tween.tween_property(self, "position", (500, 200), 1, ease="out_cubic")
tween.parallel().tween_property(self, "scale", (1.5, 1.5), 1)
tween.tween_interval(.2)
tween.tween_callback(self.arrived)
```

Or call `game.create_tween(owner=obj)` with an explicit owner. `game.create_tween()` without an owner creates an independent tween. Removing the owner cancels its tween. A completed tween removes itself by default. Set `auto_remove=False` in time if you plan to reuse it. Create a new tween after it has been removed or killed.

Steps run in sequence. `parallel()` starts the next step in the current group, `set_parallel(True)` makes that the default, and `chain()` opens the next group. A group finishes after its longest step.

```python
tween = game.create_tween().set_loops()  # Infinite loops. set_loops(3) plays three times.
tween.tween_property(lamp, "energy", 1.8, .8, ease="in_out_sine")
tween.tween_property(lamp, "energy", .7, .8, ease="in_out_sine")
```

`tween_property()` returns a `PropertyTweener`. Use `set_delay(seconds)`, `set_ease(name)`, `from_(value)`, `from_current()` and `as_relative()`. The step reads the starting value when it begins and reuses that captured value on subsequent loops. Relative values are added to the start.

Tweens interpolate numbers, Vector2, equal-length numeric tuples and lists, and Color. Use `"position:x"` or `"position.x"` to animate a component. Properties that return vector copies are assigned back to the owner. Boolean values switch at the end. Property validation still applies to easing that overshoots.

Use `linear`, `in_sine`, `out_sine` or `in_out_sine`. The same prefixes are available for `quad`, `cubic`, `quart`, `quint`, `expo`, `back`, `bounce` and `elastic`. You can supply a callable. `tween.set_ease(...)` changes the default for subsequent steps.

Control playback with `pause()`, `play()`, `stop()`, `restart()`, `kill()` and `speed_scale`. `stop()` rewinds the tween. Playback applies the starting values when it resumes. `kill()` cancels without emitting `finished`. Use `finished()`, `step_finished(index)` and `loop_finished(completed_loops)`. Infinite loops require nonzero duration.

Tweens advance in frame updates and pause with the game by default. Owned tweens follow the owner's `process_mode` and whether it can process. An independent tween with `process_mode="always"` can animate a pause menu.

## Timeline and AnimationPlayer

Use `Timeline` for timed changes to several objects or when you need explicit keys and events.

```python
from doku2d import AnimationPlayer, Timeline

clip = Timeline(3, loop=True)
clip.property(crate, "position", [(0, (100, 200)), (1.5, (400, 200)), (3, (100, 200))],
              ease="in_out_sine")
clip.property(crate, "rotation", [(0, 0), (3, 360)])
clip.call(1.5, sparks.burst)
clip.signal(2, my_signal, "cue")

player = game.add(AnimationPlayer())
player.add_animation("crate", clip)
player.play("crate")
```

Tracks reference Python objects directly. `Timeline(length=None)` derives the duration from the last key. Key times are in seconds, unique within a track and nonnegative. `interpolation="step"` suits discrete changes such as visibility. The first and last key values hold outside the track's keyed time range. An empty, non-looping timeline can finish immediately.

`play(name)` starts at the beginning and `play_backwards(name)` starts at the end. `pause()` and `resume()` preserve playback position. `stop(reset=True)` applies the first frame. `seek(seconds)` updates properties. Add `events=True` to emit crossed events or `update=False` to move the playhead only. `speed_scale` can be negative.

`playback_position` is in seconds. `position` is the entity's world position. Read `animation`, `playing` and `animations` to inspect the player. The signals are `animation_started(name)`, `animation_finished(name)` and `animation_looped(name)`. Looping clips emit the loop signal. Several events or loops may be crossed in one frame and each is handled. Playback pauses with the game by default. Give a property only one animation owner at a time. [Timeline reference](api-reference.md#timeline)

## Curved routes

`Path2D` builds a smooth curve through control points. `PathMotion` moves a target along the curve at a speed in world units per second.

```python
from doku2d import Path2D, PathMotion

route = Path2D([(32, 64), (160, 48), (240, 96)])
game.add(PathMotion(camera, route, speed=80, mode='ping_pong'))
```

Use `once`, `loop` or `ping_pong`. Build the path with `closed=True` for a continuous loop. Enable `face_motion=True` to turn the target and use `route.sample(distance)` to query a point on the path. For routes that avoid walls, see [navigation](navigation.md).
