# Navigation and exploration

[TR](navigationtr.md) · [Documentation](index.md)

**How does an NPC walk around a wall?** Load a map with authored obstacles, then tell a floating character body to navigate to its target.

```python
from doku2d import CharacterBody

tilemap = game.add(game.resources.load_map('res://level.tmj', collisions=True))
npc = game.add(CharacterBody(position=(120, 180), size=(20, 24)))
follower = npc.navigate_to(tilemap, (420, 180), speed=100)
```

Both must belong to the same game. The target can be a world point or another entity. An `arrived` signal reports success. `path_failed` reports no currently reachable route. Navigation considers the agent's size and collision layers. `avoid_bodies=False` leaves live bodies out of route planning. Add custom blocked cells when gameplay rules need them.

## Routes and clearance

`find_path(start, goal)` uses cell coordinates. `find_world_path(start, goal)` returns world waypoints. Use `map_to_world` and `world_to_map` to convert. Pass `blocked_layers` to choose layers explicitly, `diagonal=True` for diagonals and `radius` for clearance. An empty list means no route was found.

`TileMapStream` can route through loaded and unloaded chunks when the map data is available. Missing chunks are blocked. NPCs keep current and near-future chunks loaded while following their routes. The search budget is controlled by `max_nodes`. [Stream setup](tilemap.md)

## Bridges and ramps

```python
from doku2d import LayeredNavigation

navigation = LayeredNavigation(tilemap)
navigation.add_layer('ground', walkable='Ground', collision_layer=1, collision_mask=1)
navigation.add_layer('bridge', walkable='Bridge', collision_layer=2, collision_mask=2)
navigation.connect(('ground', 10, 4), ('bridge', 11, 4))
route = navigation.find_path(('ground', 4, 4), ('bridge', 15, 4))
```

Each node is `(layer, x, y)`. Both ends of a link must be walkable. A bridge can sit over an ordinary ground path in the same cell. Layers meet only at explicit links. Use `bidirectional=False` for a one-way ramp and `navigation.follow(npc, 'ground', goal)` to move a character through it. Match the map's collision filters to each floor.

## Sight and fog

`game.add(FogOfWar(tilemap, player, radius=8, blocked_layers='Walls'))` hides tiles the player has never seen and darkens visited tiles outside current sight. The radius is in cells. `visible_cells` contains the currently visible cells and `seen_cells` also includes explored cells for a minimap. Add the named obstacle layer before using this example. [FogOfWar reference](api-reference.md#fogofwar)
