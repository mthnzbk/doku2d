# Public API and 1.x compatibility

[TR](apitr.md) · [Documentation](index.md) · [API reference](api-reference.md)

Import the types documented here from `doku2d`. The public API covers the documented package exports, lifecycle hooks, signal arguments and `doku2d.toml` keys. Internal modules and underscore-prefixed names can change.

| Name to use | Purpose |
|---|---|
| `Entity`, `Game`, `EntityScope` | Register objects, run them, and remove a level's objects together |
| `Canvas` | Group drawing by layer and coordinate system |
| `Resources` | Load textures, maps, fonts, sound and data from the project |
| `AmbientLight` and `DayNightCycle` | Change the ambient color of a canvas |
| `ShaderMaterial` | Set a real shader on a drawable entity or canvas via `material` |
| `Path2D` and `PathMotion` | Describe and follow a smooth route |
| `RayCast` and `game.physics.raycast` | Query an obstacle along a line |

`Resource` and `CanvasModulate` remain supported aliases during 1.x. Breaking removals are reserved for a later major version. The engine's feature scope was frozen in `1.0.0rc4`. Before 1.0 stable, changes focus on fixes, compatibility, verification and documentation.

Position and size getters may return copies. Set `entity.position = (x, y)` to update the entity. The project owns its save schema. `game.saves` reads and writes JSON slots, and the game decides how to interpret its older slot format. [Runtime guide](runtime.md)
