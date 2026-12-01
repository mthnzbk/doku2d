# Graphics, camera and effects

[TR](graphicstr.md) · [Documentation](index.md)

**How do I put an image on screen?** Save a PNG in the asset directory, create a `Sprite` and set its position.

```python
from doku2d import Game, Sprite

game = Game.from_project()
player = game.add(Sprite('res://player.png'))
player.position = (120, 140)
game.run()
```

Use the starter project's asset folder for this example. An image with multiple frames can use `hframes`, `vframes`, `frame`, a crop region or an atlas region. See [animation](animation.md) for playback and [project tools](project.md) for atlas generation.

## Camera, layers and culling

Add a `Camera` and call `camera.follow(player, smoothing=8)`. Use `zoom`, limits and a dead zone to control how much of the world is shown. Use `shake()` for short motion. A `Canvas` can draw in screen coordinates or apply parallax. Elements with equal `z_index` can be Y-sorted, using `y_sort_offset` to move the depth point to their feet.

The renderer can group compatible sprite draws and skip sprites outside the camera. Toggle these optimizations on `game.batching` and `game.culling`. Use a `ScreenNotifier` when entering or leaving the screen should trigger a game action. Snap a pixel-art layer with `game.world.pixel_snap = True`. [Runtime and F3](runtime.md#debugging-and-performance)

## Lights and particles

Use `AmbientLight` for a whole-canvas tint and `DayNightCycle` to vary it over time. A `PointLight` emits in a radius around its position or target. A `DirectionalLight` casts in one direction. `LightOccluder` makes shapes cast shadows, and `LightOccluder.from_body(body)` reuses a collision shape. Light masks select the affected canvases and occluders. The glow texture and falloff control the shape of a light. Dynamic lighting needs shader support.

Add `Particles` to emit sparks or fog. Set count, lifetime, initial velocity, spread, gravity, scale, angle and color through the emitter. Use `emitting` for continuous emission and `burst()` for a one-shot effect. Use a seed for repeatable effects and choose world or local coordinates depending on whether particles should move with the emitter. [Particles properties](api-reference.md#particles)

## Materials and compositing

A `CanvasGroup` composites several objects together before applying a common tint and opacity. Give a sprite, map, group or canvas a `ShaderMaterial('res://tint.frag')` via its `material` property. Set parameters with `set_shader_parameter()`. The default texture uniform is `u_texture`. A material can use a custom vertex shader or inline GLSL from `from_source()`. Canvas materials run after lighting. [Effect example](../examples/effects_demo.py) · [ShaderMaterial reference](api-reference.md#shadermaterial)

## Masks, reflections and decals

- Assign `sprite.mask = CircleMask(center=(0, 0), radius=18)` to clip locally. Use `PolygonMask` for an outline or `TextureMask` for soft alpha. Apply a mask to a group to clip it as one image.
- Use `ReflectionSurface(rect=(320,180,240,96), sources=[actors], opacity=.35, wave_strength=2)` for a horizontal reflection of one or more world canvases. A wave requires shader support.
- Add a `DecalLayer(limit=200)` and call `stamp('res://footprint.png', position=(100, 120), lifetime=4, fade=.5)`. The oldest mark is dropped when the limit is reached. Use `lifetime=None` to keep a mark until eviction or clear. [DecalLayer reference](api-reference.md#decallayer)
