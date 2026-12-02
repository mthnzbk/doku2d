# Graphics, camera and effects

[TR](graphicstr.md) · [Documentation](index.md)

Copy a PNG into `assets/` and create a `Sprite`. Try this in the starter
project. A sprite sheet can use `hframes`, `vframes` and `frame`. You
can also use a crop rectangle or an atlas region.
[Animation](animation.md) · [Atlas tool](project.md)

```python
from doku2d import Game, Sprite

game = Game.from_project()
player = game.add(Sprite('res://player.png'))
player.position = (120, 140)
game.run()
```

## Camera and layers

```python
from doku2d import Camera

camera = game.add(Camera())
camera.follow(player, smoothing=8, dead_zone=(160, 100))
camera.bounds = world.world_bounds
camera.zoom = (1.25, 1.25)

camera.shake(10, .3)
```

Follow an entity or a callable that returns its position. The camera
resolves its target after entities update, regardless of registration
order. `dead_zone` is a width and height in world pixels. Zero tracks
continuously. `position_smoothing` and `smoothing_speed` smooth position
and `rotation_smoothing` smooths the angle. `follow(..., smoothing=0)`
tracks directly. Use `reset_smoothing()` after teleporting, `offset`
to shift the target center or `target=None` for manual movement.

Use `bounds=(x,y,width,height)` or `limit=(left,top,right,bottom)` to
contain the view even when zoomed or rotated. A map smaller than the
viewport is centered on that axis. `limit_enable=False` disables limits.
`screen_center` is the final view center. `shake()` leaves `position`
unchanged and stops when its duration elapses. Call `stop_shake()` to
end it sooner. Limits clip the shake and screen-space canvases stay still.

Canvases can use screen coordinates or parallax. For objects that overlap
in the world, put them on a canvas with Y-sorting enabled and equal
`z_index`. Use `y_sort_offset` to sort by their feet. The renderer groups
compatible sprite draws and skips objects outside the camera. Use
`game.batching` and `game.culling` to compare, `ScreenNotifier` for
screen entry and exit events, and `game.world.pixel_snap = True` for
pixel art. [Runtime and F3](runtime.md#debugging-and-performance)

## Particles

```python
from doku2d import Particles

smoke = game.add(Particles.smoke(position=(200, 400)))
sparks = game.add(Particles.sparks(position=(200, 400)))
sparks.burst()
rain = game.add(Particles.rain(position=(500, 0), amount=180))
```

Presets return normal `Particles` instances whose properties can be changed.
`Particles.sparks` starts disabled and emits once. Call `burst()` or
`restart()` to start it. Smoke and rain run continuously by default.
Constructor arguments can override preset amount, lifetime and emitting.

```python
p = game.add(Particles(amount=80, lifetime=1.2, one_shot=True, emitting=False))
p.direction = (0, -1)
p.spread = 110
p.initial_velocity = (90, 220)
p.gravity = (0, 300)
p.scale_range = (1, 4)
p.color = (255, 210, 120)
p.end_color = (230, 70, 20, 0)
p.explosiveness = 1
p.restart()
```

| Property | Meaning |
| --- | --- |
| `amount` | Maximum live count, from 1 to 10,000 |
| `amount_ratio` | Density multiplier from 0 to 1 |
| `lifetime`, `randomness` | Lifetime in seconds and variation from 0 to 1 |
| `one_shot`, `emitting` | One cycle or continuous emission, and whether to emit |
| `explosiveness` | 0 spreads emission evenly and 1 emits the burst at once |
| `direction`, `spread` | Direction and total spread in degrees |
| `initial_velocity` | Speed range in pixels per second |
| `gravity`, `damping` | Acceleration and exponential damping |
| `scale_range`, `end_scale` | Initial radius in pixels and scale multiplier at the end |
| `rotation_range`, `angular_velocity` | Ranges in degrees and degrees per second |
| `color`, `end_color` | Lifetime color and alpha endpoints |
| `texture`, `blend_mode` | Optional texture or path, and alpha or additive blending |
| `speed_scale`, `seed` | Simulation speed and random seed |

Textured particles retain their aspect ratios. The size is half their long
edge. Use `color_ramp=[(0, Color(...)), (.5, Color(...)), (1, Color(...))]`
for intermediate colors. `emission_shape` supports `point`, `box` and
`circle`. Set the box dimensions with `emission_size` or the filled
circle radius with `emission_radius`.

The emitter transform determines the spawn shape. By default
`local_coords=False` keeps emitted particles in world space as the emitter
moves. Set it to `True` to transform particles and gravity with the
emitter. Call `clear()` before switching modes while particles are alive.

`emitting=False` stops new particles. `clear()` removes existing ones.
`restart(clear=True)` resets the cycle and `burst(count=None)` emits up
to capacity. `finished()` fires once when emission has stopped and the
last particle expires. Use `finished.connect(p.destroy)` to remove a
one-shot effect. `alive_count` reports live particles. Simulation runs on
the CPU and pauses with the game by default.
[Particles reference](api-reference.md#particles)

## Lighting and ambient color

```python
from doku2d import CanvasModulate, PointLight, DirectionalLight, LightOccluder

game.add(CanvasModulate(color=(45, 55, 75)))
lamp = game.add(PointLight(position=(250, 200), radius=260,
                           color=(255, 200, 135), energy=1.4, shadow=True))
game.add(DirectionalLight(direction=(.6, 1), energy=.15, shadow=True))
game.add(LightOccluder.from_body(wall))
```

Lights, tints and occluders interact on the same canvas. Lighting the
world leaves a separate HUD unaffected. `canvas.ambient=(r,g,b)` sets the
base color. `CanvasModulate` multiplies it and alpha also affects canvas
opacity. `canvas.lighting=False` disables the lighting and ambient pass.
A canvas with white ambient color and no lights draws directly. Canvases
with equal order draw in registration order as separate surfaces, with
`z_index` sorting inside each surface. Keep the HUD's order above the world.

`PointLight` exposes `radius`, `falloff`, `color`, `energy`, `enabled`,
`shadow`, `offset`, `texture_scale` and `texture`. The default is a soft
circle. Position, rotation and scale affect the light. With `target=player`,
position and offset are local to the target. `DirectionalLight` uses
`direction` and `shadow_length`, also available as `max_distance`.
It acts independently of position and rotation turns its direction.

```python
blocker = game.add(LightOccluder(
    points=[(-30, -40), (30, -40), (30, 40), (-30, 40)],
    position=(400, 250)))
```

`LightOccluder.points` are local. `closed=False` gives an open line.
`target=wall` follows the wall's transform. `from_body` copies box,
circle, polygon or segment geometry. Update the occluder if the shape
changes. `enabled=False` disables its shadow. Removing a target removes
its light or occluder from rendering. A closed occluder containing the
source blocks that point light.

`canvas.light_mask`, `light.light_mask` and `occluder.light_mask` are
32-bit lighting filters, independent of physics masks. Add a separate
occluder to make a body cast a shadow. Point lights use visibility rays
and directional lights use extruded shadow polygons. The shader pass
composites sharp shadows and standard 8-bit colors in reusable surfaces
that resize with the window. It requires SFML/OpenGL shader support.
Normal maps, SDF, soft shadows and HDR/bloom are outside this API.
[AmbientLight, DayNightCycle and CanvasGroup](runtime.md)

## Custom shaders

Create `assets/shaders/tint.frag`.

```glsl
uniform sampler2D u_texture;
uniform vec4 tint;

void main() {
    vec4 pixel = texture2D(u_texture, gl_TexCoord[0].xy);
    gl_FragColor = pixel * gl_Color * tint;
}
```

```python
from doku2d import Color, ShaderMaterial

material = ShaderMaterial('res://shaders/tint.frag')
sprite.material = material
material.set_shader_parameter('tint', Color(255, 140, 100))
```

Assign the material to a `Sprite`, `AnimatedSprite`, `TileMap`,
`CanvasGroup` or another drawable. In custom `render(target, states)`
code, pass `states` to the SFML draw call. Set `material = None` to
restore ordinary drawing. Shared materials share parameter values.
Create separate materials for independent values.

`game.world.material` runs after lighting on the world canvas. A separate
HUD retains its own material. `CanvasGroup.material` runs after members
are composited and tinted. Both uses require an intermediate surface.
UI popups draw later, using their own controls' materials.

Shader code uses SFML/OpenGL-compatible GLSL. The engine binds the draw
texture to `u_texture`. Use `texture_uniform` to change the sampler name
or `texture_uniform=None` for a shader with no texture. Optionally pass
`vertex='res://shaders/move.vert'`. Use `ShaderMaterial.from_source(...)`
for inline GLSL. [Effect demo](../examples/effects_demo.py) · [ShaderMaterial reference](api-reference.md#shadermaterial)

## Shape masks

Assign a mask to a sprite or GUI group to show the area inside the mask.
For a circular portrait, give the circle center in the image's local
coordinates.

```python
from doku2d import CircleMask, PolygonMask, TextureMask

portrait.mask = CircleMask(center=(32, 32), radius=32)
```

Use polygon points for irregular edges or the alpha channel of a PNG for
soft edges. Transparent pixels hide the drawing and partial alpha reduces
its opacity.

```python
chest_contents.mask = PolygonMask([(4, 4), (44, 4), (40, 20), (8, 20)])
panel.mask = TextureMask('res://ui/panel-mask.png')
```

The mask follows the target. A group mask applies to the whole group.
Set `mask = None` to clear it.

## 2D reflections

Specify a world-space `rect` with top-left position, width and height.
The top edge is the reflection line. Use `sources` to select world canvases.

```python
from doku2d import ReflectionSurface

pond = game.add(ReflectionSurface(
    rect=(320, 180, 240, 96),
    sources=[actors],
    opacity=0.35,
    wave_strength=2,
))
```

Here `actors` is the canvas containing characters that should appear in
the pond. The reflection is clipped to the rectangle. For still water or
a mirror, use `wave_strength=0`. `opacity` ranges from 0 to 1. Waves require
shader support. Reflection redraws the chosen canvases, so include the
layers you want reflected.

## Surface decals

Place a `DecalLayer` above the ground and below characters. On a footstep,
stamp the artwork at its world position and rotation. `lifetime` is how
many seconds it remains and `fade` is how many seconds it takes to fade.

```python
from doku2d import DecalLayer

footprints = game.add(DecalLayer(limit=200))
footprints.stamp('res://effects/footprint.png', position=foot_position,
                 rotation=foot_angle, lifetime=4, fade=0.5)
```

Decals stay where you stamped them. The oldest one is evicted when the
layer reaches `limit`. Set `lifetime=None` to keep a decal until it is
evicted or the layer is cleared. [DecalLayer reference](api-reference.md#decallayer)
