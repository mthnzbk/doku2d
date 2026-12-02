# Core

[TR](coretr.md) · [Documentation](index.md)

**How do I put an object in the game?** Register it with `Game.add()`. This example shows a turquoise square near the top-left of the window.

```python
from doku2d import Game, StaticBody

game = Game()
game.add(StaticBody(position=(160, 120), size=(48, 48), color=(90, 190, 190)))
game.run()
```

`Entity` is the common base for game objects. Characters, cameras and controllers share a flat collection. Organize a menu or level with ordinary Python classes and references.

```python
from doku2d import Canvas, Entity, Game

class Player(Entity):
    def update(self, dt):
        self.position += (100 * dt, 0)

    def render(self, target, states):
        pass  # states.transform holds the entity position, rotation and scale

game = Game()
player = game.add(Player())
interface = Canvas("Interface", order=10, screen_space=True)
# game.add(MyLabel(), canvas=interface)
game.run()
```

`game.run(Player(), AnotherObject())` registers objects and starts the loop. Pass an instance, a class or a zero-argument factory. For example, a following camera can hold the player directly and read its position. Define any parent-relative transform or object lookup your game needs explicitly.

## Canvas

A `Canvas` describes drawing settings. Any number of entities can share one. The game and its scopes manage entity lifetimes.

```python
background = Canvas("Mountains", order=-1, parallax=(0.2, 0.2))
world = game.world
interface = Canvas("Interface", order=1, screen_space=True)

game.add(Mountains(), canvas=background)
game.add(Player(), canvas=world)
game.add(StatusBar(), canvas=interface)
```

`order` orders canvases. `screen_space` uses screen coordinates. `parallax` scales camera movement. Unassigned objects use `game.world`. Within a canvas, `z_index` orders items and ties preserve registration order by default. With the default camera zoom and rotation, world and screen coordinates coincide when the camera is centered on the logical screen.

### Y-sorting

`Canvas("World", y_sort=True)` sorts objects with equal `z_index` by their rendered Y coordinate. Set `tree.y_sort_offset = 36` to sort by the feet or base instead of the center. Different `z_index` values still take priority.

## Lifecycle

- `on_added()` runs whenever an object registers. `self.game` is ready.
- `on_ready()` runs once, on the object's first successful registration.
- `on_removed()` runs as the object leaves. `self.game` is still available.
- `added`, `ready` and `removed` are the corresponding signals.

Remove an object with `game.remove(obj)` or `obj.destroy()`. A Python reference can keep the object alive afterward. Adds, removes and replacements requested in a callback wait for a safe loop boundary. Entities expose `position`, `rotation` in degrees, `scale`, `visible`, `z_index` and `canvas`. The game calls `update(dt)` per frame and `physics_update(dt)` at a fixed step. `game.paused = True` pauses normal updates and gameplay input. Drawing continues. Set `process_mode` to `pausable`, `always`, `when_paused` or `disabled`.

## Replacing content and keeping services

`game.replace(Menu())` replaces temporary entities and keeps objects registered with `persistent=True`. Use an `EntityScope` when you only need to close one level. [Runtime guide](runtime.md)

```python
from dataclasses import dataclass
from doku2d import Game

@dataclass
class Session:
    score: int = 0

game = Game(services={"session": Session})
game.services["session"].score += 10
```

Services belong to an individual game. A normal Python service is stored by name. An `Entity` service is registered as persistent and can receive updates. Use `game.services.add(name, instance_or_factory)` and `game.services.remove(name)`. A code reference such as `"package.module:ClassName"` is also supported. Registration order controls initialization order.

## Signals and numeric controls

A `Signal()` declared on a class gives each instance its own connections. Use `connect(callback, one_shot=True)`, `disconnect(callback)`, `is_connected(callback)` and `emit(*args)`. Bound methods are held weakly when possible.

`Range` supplies `min_value`, `max_value`, `value`, `step`, `rounded` and `ratio` to sliders, progress bars, spin boxes and scrollbars. `step=0` allows continuous values. `value_changed(value)` fires when the value changes. `changed()` reports changes to range settings. [GUI guide](gui.md)

## Example

Run `python -m examples.example1` from the repository to see camera movement, parallax and a fixed screen-space canvas. Use WASD or the arrows to move, P to pause, R to reset the position and Escape to exit. Add `--frames 120` for an automatic exit. This example draws SFML shapes and text directly and loads the Windows Segoe UI font. The engine itself has no dependency on that font.

See [input](input.md), [TileMap](tilemap.md), [graphics and effects](graphics.md), [runtime and saves](runtime.md) and [project tools](project.md) to continue.
