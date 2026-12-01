# Animation and motion

[TR](animationtr.md) · [Documentation](index.md)

**How do I play a sprite animation?** Tell `AnimatedSprite` how large a frame is, name a set of frames and play it.

```python
from doku2d import AnimatedSprite

sprite = game.add(AnimatedSprite('res://player.png', frame_size=(24, 32)))
sprite.add_animation('walk', range(4, 8), fps=10)
sprite.play('walk')
```

The starter's `assets/player.png` supplies frames for this example. Frames can also come from an atlas. An animated sprite can be attached to a physics body via its `sprite` property. Use motion-driven animation for idle, running, jumping and falling. For top-down movement, choose animations by direction. Frame markers are useful for actions that should occur at a particular animation frame. [AnimatedSprite reference](api-reference.md#animatedsprite) · [MotionAnimation reference](api-reference.md#motionanimation)

For a sprite attached to a body, register the body with the game and set `player.sprite = sprite`. Call `sprite.follow_motion(player, directions=8)` and name clips `idle_south`, `run_east` or `run_north_east`. The controller uses a directionless clip such as `idle` or `run` if a directional clip is missing. It stores the last direction in `facing` and preserves the current cycle position when the direction changes during a run.

Pass `markers={1: 'footstep'}` to `add_animation()` and connect `marker_reached` to play a footstep. The key is the zero-based frame index within the clip. Its callback receives the marker name, animation name and frame index. Use `Animation` when you would rather define multiple clips in the `sprite_frames` mapping.

## Tween

A tween moves a value over time. A tween made with `game.create_tween(owner=obj)` follows its owner's lifecycle.

```python
tween = game.create_tween(owner=sprite)
tween.tween_property(sprite, 'position', (220, 120), 1.0)
tween.tween_interval(0.2)
tween.tween_callback(print, 'Arrived')
```

Steps run in order. Use `parallel()` for simultaneous steps and `chain()` to resume sequencing. Configure easing with `set_ease`, and control playback with `play`, `pause`, `stop` or `kill`. You can animate one vector component with a path such as `position:x`.

## Timeline and AnimationPlayer

Use a `Timeline` to define explicit times, properties, callbacks and signals. An `AnimationPlayer` stores named timelines. For example, add frames with `timeline.property(sprite, 'rotation', [(0, 0), (1, 45)])`, add it with `player.add_animation('turn', timeline)` and call `player.play('turn')`. For an effect at a key time, use `timeline.call(...)` or `timeline.signal(...)`. [Timeline reference](api-reference.md#timeline)

## Curved routes

```python
from doku2d import Path2D, PathMotion

route = Path2D([(32, 64), (160, 48), (240, 96)])
game.add(PathMotion(sprite, route, speed=80, mode='ping_pong'))
```

Use `once`, `loop` or `ping_pong`. A closed path can loop continuously. Enable `face_motion=True` to turn the target along the path. `route.sample(distance)` reads a point without animating an object. For routes that avoid map walls, use the [navigation guide](navigation.md).
