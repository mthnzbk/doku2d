# Physics and collisions

[TR](physicstr.md) · [Documentation](index.md)

Add a `StaticBody` for a wall and a `CharacterBody` for the player. Move
the player in a fixed physics update.

```python
from doku2d import CharacterBody, Game, StaticBody

class Player(CharacterBody):
    def physics_update(self, dt):
        self.velocity = self.input.get_vector() * 220
        self.move_and_slide()

game = Game()
game.add(StaticBody(position=(400, 250), size=(30, 250), color=(60, 90, 110)))
game.run(Player(position=(100, 200), color=(100, 224, 199)))
```

Register both with `game.add(...)`. `self.game` and `self.input` are available
after registration. Velocity is in pixels per second. `move_and_slide()`
prepares it for the next fixed step, which applies the elapsed time internally.
`contacts`, `get_slide_collision(index)`, `is_on_floor()` and `is_on_wall()`
report the last completed step.

## Bodies and areas

`game.physics` creates the Pymunk 7 world when needed. Gravity starts at
`(0, 0)`. Use `game.physics.gravity = (0, 900)` for a platform game.

| Type | Use |
| --- | --- |
| `StaticBody` | Fixed wall or floor |
| `RigidBody` | Object that responds to gravity, force, impulse, rotation and friction |
| `CharacterBody` | Controlled actor with locked rotation. Defaults to `gravity_scale=0` and slides along static surfaces |
| `AnimatableBody` | Kinematic obstacle whose position or velocity your code controls |
| `Area` | Non-blocking pickup, trigger or sensor |

```python
from doku2d import Area, Circle, RigidBody

crate = game.add(RigidBody(position=(250, 100), size=(32, 32), mass=2))
crate.linear_damp = 2
crate.apply_impulse((80, -160))

trigger = game.add(Area(position=(400, 200), shape=Circle(24)))
trigger.body_entered.connect(lambda body: print("Entered:", body.name))
trigger.body_exited.connect(lambda body: print("Exited:", body.name))
```

`size=(w,h)` and `radius=r` are shortcuts for `shape=Box(...)` and
`shape=Circle(...)`. Shapes are centered on the body. Circles require uniform
scale. Use convex `Polygon` shapes for solid outlines and `Segment` for line
collision. The body exposes `position`, `rotation` in degrees, `scale`,
`velocity` or `linear_velocity`, `angular_velocity` in degrees per second,
`mass`, `gravity_scale`, `friction`, `elasticity`, `linear_damp`,
`angular_damp`, `lock_rotation`, `freeze` and `sleeping`. `force` and
`torque` act continuously. `apply_force` acts for one step and `apply_impulse`
acts immediately. Set `color` to draw the shape when it has no sprite.

`collision_layer` and `collision_mask` are 32-bit values. Use `1` for the
first layer, `2` for the second or `3` for both. Solid bodies match each
other's masks. An `Area` uses its own mask independently. `monitoring=False`
disables detection and `monitorable=False` hides the area from other areas.
`get_overlapping_bodies()` and `get_overlapping_areas()` report the last
physics step. Enter and exit signals are dispatched after the solver, so
their handlers can remove entities.

```python
hit = game.physics.raycast((100, 100), (500, 100), exclude=(player,))
if hit:
    print(hit.collider, hit.point, hit.normal)
```

`game.paused=True` stops the physics world. Menus with `process_mode="always"`
continue processing. `physics_fps` sets the fixed tick rate.

Run `python -m examples.platform_demo`. Move with A/D, the arrows or a
gamepad and jump with Space or gamepad button 0. P and Escape pause, and R
resets. Paint ground with left-click, animated water with right-click and
erase with middle-click. You can drag to paint. A press that starts on the
GUI stays with the GUI. Climb the slope and use the moving platform to reach
the yellow goal. Open `examples/assets/platform/platform.tmj` and its
`terrain.tsj` tileset in Tiled to inspect its edge Wang rules and water
animations. Use `--frames 120` for automatic exit.
[Platform demo](../examples/platform_demo.py)

## Character movement

```python
from doku2d import CharacterBody, Game

class Player(CharacterBody):
    def __init__(self):
        super().__init__(motion_mode="grounded", size=(20, 30),
                         coyote_time=0.10, jump_buffer=0.12)

    def physics_update(self, dt):
        x = self.input.get_axis("move_left", "move_right")
        self.velocity = (x * 240, self.velocity.y)
        if self.input.is_action_just_pressed("jump"):
            self.jump(500)
        self.move_and_slide()

game = Game()
game.physics.gravity = (0, 900)
```

The default `motion_mode="floating"` suits top-down movement and treats contacts
as walls. Selecting `grounded` sets `gravity_scale=1` and selecting `floating`
sets it to `0`. Adjust `gravity_scale` afterwards if needed. The engine
applies gravity on its own.

`jump(speed)` returns `True` when the jump begins immediately. If the
request is buffered in midair it returns `False` and the engine jumps when
the character lands before the buffer expires. `coyote_time` allows a jump
briefly after walking off an edge. `jump_buffer` remembers a press shortly
before landing. Both are seconds and default to `0`. `teleport(position)`
clears velocity, contacts and pending jumps. A successful `drop_through()`
also clears the buffered jump and coyote time.

- `is_on_floor()`, `is_on_wall()` and `is_on_ceiling()` are independent.
  A corner can be a floor and wall contact at the same time.
- `get_floor_normal()` and `get_floor_angle()` describe the floor.
- `get_slide_collision_count()` and `get_slide_collision(i)` expose contacts.
- `get_real_velocity()` includes the platform's carry motion. `velocity`
  remains the character's own velocity.

`up_direction` defaults to `(0,-1)` and is normalized. Supply a nonzero
vector. `max_angle=45` is the maximum floor angle. `stop_on_slope=True`
holds an idle character in place on a slope. `constant_speed=True` keeps
the requested horizontal speed along the slope. `block_on_wall=True`
prevents walking up a surface beyond the floor angle. `slide_on_ceiling`
defaults to `True` for sideways movement at a ceiling. Set it to `False`
to cut contact velocity when rising into the ceiling.

`snap_length=4` lets a grounded character follow small downward steps.
Snap is suspended while jumping. `apply_floor_snap()` applies it manually
and returns a boolean. `safe_margin=.08` sets the probe tolerance without
changing the collision shape. A zero snap distance allows brief airtime
on down steps.

### Moving platforms

```python
from doku2d import AnimatableBody

class Platform(AnimatableBody):
    def physics_update(self, dt):
        self.move_to(self.position + (80 * dt, 0))
```

Changes in position or rotation produce velocity during the fixed step so
the platform carries characters. You can also set `velocity` and
`angular_velocity` directly. A rotation adds velocity at the contact point.
Read the contact's world velocity with `get_platform_velocity()`.

`floor_layers` defaults to all layers and `wall_layers` defaults to `0`.
They determine which platforms transfer velocity while preserving contact
detection. `on_leave` can be `"add_velocity"`, `"add_upward_velocity"` or
`"none"`. These modes transfer all velocity, discard its downward component,
or transfer no extra momentum, respectively.

The Pymunk solver uses a limited number of substeps based on speed and shape
size. This reduces missed contacts with thin obstacles at typical game speeds.
Very fast bodies can still pass through obstacles.

## Physics interpolation

Set `Game(physics_interpolation=True)` or enable the following project setting
when using `Game.from_project()`.

```toml
[window]
physics_fps = 60
physics_interpolation = true
```

Interpolation is off by default. When enabled, rendering moves between the
last two physics steps, up to one step behind the simulation. `position`,
`rotation`, `transform` and physics queries show the last completed step.
Use `render_position`, `render_rotation` and `render_transform` for custom
drawing. Cameras following a body and lights and shadows attached to it
use the interpolated transform. Call a moving platform's `move_to()` inside
`physics_update()` to include its motion in interpolation.

`CharacterBody.teleport()` resets interpolation. Position and rotation
changes outside a physics update are also rendered immediately. Call
`body.reset_physics_interpolation()` after a custom teleport inside a physics
update, and `camera.reset_smoothing()` to reset the camera's own smoothing.

## Physics joints

Add both bodies before creating the connection. For a door, one can be a
fixed wall and the other a dynamic body. Place the hinge at the world point
where the door should pivot.

```python
from doku2d import HingeJoint, RopeJoint, SpringJoint

game.add(HingeJoint(duvar, kapi, anchor=(320, 160)))
```

A rope limits the distance between bodies. A spring pulls toward a rest
length. Lengths are in world units.

```python
game.add(RopeJoint(tavan, tabela, max_length=64))
game.add(SpringJoint(taban, platform, rest_length=32))
```

Ropes and springs default to the body centers and can use separate local
anchors. Hinge angle limits in degrees, spring stiffness and damping are
optional. The engine removes the joint when either body leaves the game.

## Materials and concave Tiled shapes

```python
from doku2d import PhysicsMaterial, StaticBody

ice = PhysicsMaterial(friction=0.05, elasticity=0)
game.add(StaticBody(position=(100, 160), physics_material=ice))
world = game.resources.load_map('res://maps/cave.tmj', collisions=True)
world.set_physics_material('ice', ice)
game.add(world)
```

Use `PhysicsMaterial(friction=.05, elasticity=0)` on a body or register the
material on the map. Add a Tiled string property `physics_material` on a
tile, object or layer and give it the registered value, such as `ice`.
`friction` and `elasticity` on that item take precedence.

For an L-shaped wall, draw one polygon around the outline, including the
recess. Its edges must avoid crossing. The engine divides the concave
polygon into convex physics shapes. Editing a tile refreshes its collision
chunk.

## Queries and ShapeCast

`game.physics.raycast(start, end)` returns the first hit along a line.
`game.physics.shapecast(shape, start, end)` sweeps a circle or box to the
end point. Results expose `collider`, `point` and `normal`. A box roughly
the size of a character can measure how far it can dash.

```python
from doku2d import Circle, ShapeCast
from doku2d.physics import Box

start = player.position
hit = game.physics.shapecast(Box((20, 28)), start, start + (96, 0),
                            mask=1, exclude=(player,))
if hit:
    print(hit.collider, hit.point, hit.normal, hit.distance)

probe = game.add(ShapeCast(Circle(8), target=player, target_position=(64, 0)))
```

`fraction` is the fraction of the path traveled before first contact and
`distance` is how far the shape center travels. Both are `0` if the shape
overlaps at the start. Pass the same start and end to query overlap alone.
The query uses world coordinates. Rotate the box in degrees with `rotation`,
which stays constant over the sweep.

A `RayCast` or `ShapeCast` entity stores the result each update. Call
`force_update()` to refresh it in the current frame. With a `ShapeCast`
`target`, its local pose follows the target and the target's body is excluded.
Shape sizes are in world units. Use masks and exclusions to narrow results.
Pass `areas=True` on the query or `include_areas=True` on the probe to
include areas. Queries see one-way platforms as surfaces. The character
applies the pass-through rule while moving.

## Collision geometry from tiles

```python
from doku2d import TileMap

world = game.add(TileMap.from_tiled("level.tmx", collisions=True))
world.layers["Ground"].collision_enabled = False
```

Rectangles, polygons, polylines and ellipses drawn in the Tiled Tile Collision
Editor become static bodies. Concave outlines split into parts and ellipses
use 24-sided polygons. Cell flips and rotations, tile offsets, group and
layer offsets, and the map transform also affect collision shapes. Tile
objects use tileset shapes with their own scale and rotation. Animated
tiles retain the collision data of the selected base tile.

`collisions=True` enables existing shapes on tile layers. For object
layers, add `collision_enabled=true` in Tiled or select the layers by name.

```python
world.enable_collisions(layers=["Ground", "Collision"])
world.disable_collisions()
```

Use a layer's `collision_mode="solid"` to make each occupied cell solid.
`solid=true` on a tile affects that tile ID. Adjacent full cells merge.
`collision_enabled=false` can disable collisions on a layer, tile or
object. Set the layer's `collision_enabled` property to toggle it at runtime.
`collision` is also accepted as a layer-level boolean shorthand.

Properties `collision_layer`, `collision_mask`, `friction` and
`elasticity` apply in layer, tile, object order. `collision_layer=2`
therefore selects physics layer two. Point and text objects stay metadata.
Hidden collision layers remain active. Physics layers require
`parallax=(1,1)`.

For a hand-authored atlas, flag tiles explicitly.

```python
tiles.set_solid(range(16))       # The first 16 tiles use full-cell collision.
world = TileMap(tile_set=tiles, collisions=True)
ground = world.add_layer("Ground")
```

Edits to cells, terrain variants, layer settings or the map transform refresh
collisions on the next physics step. `world.colliders` exposes generated
bodies, whose instances can change on refresh. Removing the map cleans up
its bodies. [TileMap guide](tilemap.md) · [PhysicsBody reference](api-reference.md#physicsbody)

## Idle, run, jump and fall

```python
sprite.add_animation("idle", [0, 1], fps=4)
sprite.add_animation("run", [2, 3, 4, 5], fps=10)
sprite.add_animation("jump", [6], fps=1)
sprite.add_animation("fall", [7], fps=1)
player.sprite = sprite
sprite.follow_motion(player, run_speed=240)
```

The motion controller uses floor contact and velocity to choose an
animation. It updates `flip_h` and playback speed without restarting the
same animation each frame. Use alternate names via
`follow_motion(player, run="walk", jump="rise", fall="drop")`. Floating
characters only need idle and run. Vertical speed also counts toward their
movement. `run_speed` is the movement speed that gives ordinary playback.

Read the controller at `sprite.motion` and the current state at
`sprite.motion.state`. `changed.connect(callback)` receives the state
name. Set `sprite.motion.enabled=False` during a manual animation such as
an attack. `sprite.follow_motion(None)` detaches the controller. A body
registers its assigned sprite when the body is added.

## One-way platforms

```python
from doku2d import StaticBody

game.add(StaticBody(position=(320, 160), size=(144, 12), one_way=True))
```

`one_way=True` supports the character from above while allowing approach
from the sides or below. The option also works on `AnimatableBody`. In a
grounded character's physics update, use down and jump to drop through.

```python
if self.input.is_action_just_pressed('jump'):
    if not (self.input.is_action_pressed('move_down') and self.drop_through()):
        self.jump()
```

`drop_through()` returns `True` only while standing on a one-way surface.
It ignores these surfaces for `0.2` physics seconds by default. Change the
time with `duration`. Ordinary floors still collide.

In Tiled, add a boolean `one_way=true` to an object layer, collision
object or tile. If you mark one object, also set `collision=true` on its
layer. Mark a whole layer with `one_way=true`. An object's `one_way=false`
overrides that layer setting. Marked tiles with no collision shape use the
top edge as the platform.
