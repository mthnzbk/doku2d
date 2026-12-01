# Physics and collisions

[TR](physicstr.md) · [Documentation](index.md)

**How do I stop a character at a wall?** Add a moving `CharacterBody` and a `StaticBody`. Call the character's movement once per physics step.

```python
from doku2d import CharacterBody, Game, StaticBody

class Player(CharacterBody):
    def physics_update(self, dt):
        self.velocity = self.input.get_vector() * 220
        self.move_and_slide()

game = Game()
game.add(StaticBody(position=(400,250), size=(30,250), color=(60,90,110)))
game.run(Player(position=(100,200), color=(100,224,199)))
```

Velocity is in world units per second. The engine applies time in its physics step. Collision layers say which group a body belongs to, while the mask says which groups it interacts with.

## Bodies and shapes

| Type | Choose it for |
|---|---|
| `CharacterBody` | A controlled top-down or platform actor |
| `RigidBody` | A crate or object that responds to force and impulse |
| `StaticBody` | Fixed walls or floors |
| `AnimatableBody` | A platform whose movement is controlled by the game |
| `Area` | A pickup, trigger or sensor that reports overlap |

Use `Box`, `Circle`, `Polygon` or `Segment` for the shape. Use `position`, `gravity_scale`, damping, rotation lock, velocity, impulses and torque to configure a body. `Area` reports `body_entered`, `body_exited` and comparable area signals. A `PhysicsMaterial(friction=.05, elasticity=0)` can be assigned to a body or registered on a TileMap. Concave Tiled collision polygons are divided into convex parts.

## Platform motion

Choose the grounded motion mode for a side view. Set gravity on `game.physics.gravity`. Check `is_on_floor()` before a jump, or configure `coyote_time` and `jump_buffer` so near-edge inputs feel forgiving. Use `floor_layers`, `wall_layers`, `up_direction` and `safe_margin` to tune contacts. Moving platforms use `AnimatableBody`; the rider keeps platform movement information while it remains in contact. Set `one_way=True` for a platform that can be approached from below and call `drop_through()` to descend. Enable physics interpolation for smoother drawing between fixed steps. [Platform example](../examples/platform_demo.py)

For a top-down game, use floating motion to treat contact normals as walls. Read `contacts` or the slide collision methods after the physics step. For a platform character, use `get_floor_normal()`, `get_floor_angle()` and `get_platform_velocity()` when the character is on a floor. To jump directly to another position, call `teleport()`. If you set a position manually during a reset, clear its interpolation history with `reset_physics_interpolation()` and call `camera.reset_smoothing()` for a following camera.

## Queries and joints

Use `game.physics.raycast(start, end)` to find the first hit along a line or `shapecast(shape, start, end)` to sweep a shape. The query result includes `collider`, `point` and `normal`. `RayCast` and `ShapeCast` entities retain their last result and can be refreshed with `force_update()`. Use masks and exclusions to narrow the query.

Add both bodies first. For two bodies in one game, with a dynamic body, use:

```python
from doku2d import HingeJoint, RopeJoint, SpringJoint

game.add(HingeJoint(wall, door, anchor=(320,160)))
game.add(RopeJoint(ceiling, sign, max_length=64))
game.add(SpringJoint(base, platform, rest_length=32))
```

A hinge pivots at a world point. A rope limits distance and a spring pulls toward its rest length. Use local anchors for ropes and springs. A hinge can limit angles in degrees. The joint leaves when either body is removed.

## Collision geometry from tiles

Load the map with `collisions=True`. Tiled collision shapes, marked layers and properties determine which tiles block passage. Use `collision_mode = "solid"` to treat a layer as fully solid. You can author tile-level polygons, ellipses and polylines, select `collision_layer` and `collision_mask`, or use `physics_material` and `one_way`. Animation changes the artwork while preserving its collision geometry. [TileMap guide](tilemap.md) · [PhysicsBody reference](api-reference.md#physicsbody)
