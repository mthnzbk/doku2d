# Core

[TR](coretr.md) · [Documentation](index.md)

**How do I put an object in the game?** Register it with `Game.add()`. The game calls `update(dt)` to let the object react during a frame.

```python
from doku2d import Game, StaticBody

game = Game()
game.add(StaticBody(position=(160, 120), size=(48, 48), color=(90, 190, 190)))
game.run()
```

A square appears. To give an object your own behavior, inherit from `Entity` and implement `update(dt)`, where `dt` is elapsed time in seconds. The [first player lesson](tutorials/en/tutorial2.md) shows how this fits in a complete file.

## Objects and lifecycle

- A game owns a flat collection of objects. Link two objects by passing ordinary Python references.
- `add` accepts an instance, a class or a no-argument factory. `run(*objects)` registers any objects passed before the frame loop.
- `on_added()` runs whenever an object is registered. `on_ready()` runs once per object. `on_removed()` runs while `self.game` remains available. The corresponding signals are `added`, `ready` and `removed`.
- Use `game.remove(obj)` or `obj.destroy()` to remove an object. Changes queued inside callbacks run at safe boundaries. Use `game.call_deferred(fn, ...)` for the same scheduling.
- `position`, `rotation` in degrees, `scale`, `visible`, `z_index` and `canvas` control placement and drawing. Assign a new vector to update a position.

## Canvas and process modes

A `Canvas` groups drawing rules. A low `order` draws first. `screen_space=True` makes a HUD stay fixed relative to the screen. `parallax=(.2, .2)` moves a background slowly with the camera. Objects without an assigned canvas draw on `game.world`. Enable `y_sort` to sort objects with the same `z_index` by vertical position. Use `y_sort_offset` to choose a foot position below a sprite's center.

`game.paused = True` pauses objects using `process_mode='pausable'`. Use `always`, `when_paused` or `disabled` to change when an object updates. Use `physics_update(dt)` for fixed steps.

## Signals and services

```python
from doku2d import Signal

done = Signal()
done.connect(lambda: print('Ready'), one_shot=True)
done.emit()
```

Use `disconnect(callback)` or `is_connected(callback)` to manage a subscription. A descriptor declared on a class gives each object its own signal. Bound methods are held weakly when possible. `game.services.add('session', factory)` stores a service with the game. An `Entity` service becomes a persistent object. `game.replace(Menu())` replaces temporary objects. To replace only one level, create an `EntityScope`. [Runtime guide](runtime.md)

`Range` is the common numeric base for sliders, progress bars, scroll bars and spin boxes. It holds `min_value`, `max_value`, `step`, `rounded`, `value` and `ratio`. Use `step=0` for continuous values. `value_changed(value)` reports the current value. [GUI guide](gui.md)
