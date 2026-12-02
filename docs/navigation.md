# Navigation and exploration

[TR](navigationtr.md) · [Documentation](index.md)

**How does an NPC walk around a wall?** Load a map with obstacles. Query its cells for a route or let a floating character body navigate to a destination.

## Routes and clearance

```python
# In tile coordinates
cells = tilemap.find_path((2, 3), (18, 11))

# From world coordinates
waypoints = tilemap.find_world_path(npc.position, target.position, diagonal=True)
```

The path includes the start and destination. If no route is reachable, the result is `[]`. `find_world_path()` returns the cell centers as world-space waypoints. Use `map_to_world()` and `world_to_map()` to convert. Diagonal movement respects blocked corners.

By default, the search accounts for tiles marked with `TileSet.set_solid`, Tiled tile collision shapes and collision-enabled object layers. On an object layer, the shape's bounding rectangle blocks the cells it covers. Use `blocked_layers='Walls'` to treat occupied cells in a named wall layer as blocked, or supply additional cells with `blocked=[(8, 5)]`. Edits are reflected in the next query. Finite Tiled maps bound the search. For a manually built or infinite map, supply cell bounds with `bounds=(x, y, width, height)` as needed.

## Following a route

```python
from doku2d import CharacterBody

npc = game.add(CharacterBody(position=(40, 68), radius=5))
follower = npc.navigate_to(tilemap, goal.position, speed=90)
follower.arrived.connect(on_arrival)
```

Add both the body and TileMap to the same game. Pass a world point or an `Entity` as the target. If the entity moves, the follower updates its route until it arrives. It drives the character on physics steps and stops at the destination. You can connect `arrived` to handle success.

Map changes are handled the next time the route is checked. When no route is found, the follower waits and retries. `path_failed` reports the start of that wait. Read `follower.path` for remaining points, call `follower.stop()` to cancel, or assign a new `follower.target`. The default route refresh interval is 0.25 seconds.

`navigate_to()` accepts `diagonal`, `blocked_layers` and `bounds` like `find_path()`. It is for floating top-down bodies. It derives the clearance radius from the body shape and rejects narrow gaps. For a box or polygon it uses a surrounding circle. Pass `radius=6` to set an explicit clearance in world units.

### Routes through streamed regions

```python
follower = npc.navigate_to(world_stream, goal, speed=120, diagonal=True)
```

`TileMapStream` can use tile data from loaded and unloaded regions to find a route. Missing regions are blocked. The follower pins its current and upcoming route regions as it moves. A tile edit causes the route to be recalculated.

`world_stream.find_path((2, 3), (150, 30))` uses cells relative to the whole stream. Use `find_world_path()` for world points. Adjacent regions share the same tile dimensions. Tile and map object obstacles are considered in distant chunks. Independent bodies added at runtime are included in physical queries where the region is loaded. The search runs on the game thread and defaults to a budget of 16,384 node expansions. Change it with `max_nodes` in a direct query. An exhausted budget also returns `[]`. [Stream setup](tilemap.md)

The follower respects physical collision filters and considers live static and dynamic bodies. Sensors do not block movement. When the target is a physics body, the NPC approaches it and stops nearby. Use `avoid_bodies=False` to leave live bodies out of route planning or pass a `blocked` callback for game-defined obstacles. NPCs do not reserve right of way with each other. Use `tilemap.find_path(start, goal, agent=npc)` for a direct query with the same body size and collision rules. Outside a live game, pass `radius` explicitly to check clearance.

## Bridges and ramps

1. Add two walkable layers in Tiled, such as ground and bridge. Mark walkable tiles and obstacles on each floor. Both layers can be walkable in the same cell.
2. Add a connection at each ramp or stair. Specify the layer and cell at each end. Routes change floors at those links.
3. Choose a starting layer for the character and include a layer in its destination. Finishing a ramp updates the character's navigation layer and collision filters.

For example, an NPC on a bridge reaches a target directly below it by following the bridge to a ramp and then walking back along the ground.

```python
from doku2d import LayeredNavigation

navigation = LayeredNavigation(tilemap)
navigation.add_layer('ground', walkable='Ground', blocked='GroundWalls',
                     collision_layer=1, collision_mask=1)
navigation.add_layer('bridge', walkable='Bridge', blocked='BridgeWalls',
                     collision_layer=2, collision_mask=2)
navigation.connect(('ground', 10, 4), ('bridge', 11, 4))
route = navigation.find_path(('ground', 4, 4), ('bridge', 15, 4))
navigation.follow(npc, 'ground', ('bridge', 15, 4), speed=90)
```

Match collision layers to the bodies on each floor. Use `bidirectional=False` for a one-way ramp. Both link endpoints must be walkable.

## Sight and fog

Pass the player or a position callback to `FogOfWar`. `radius` is measured in tiles. `blocked_layers` selects view-blocking layers.

```python
from doku2d import FogOfWar

fog = game.add(FogOfWar(tilemap, player, radius=8, blocked_layers='Walls'))
```

`visible_cells` contains tiles visible now. `seen_cells` contains tiles already discovered. Use both for a minimap. Fog hides unexplored tiles and darkens explored tiles outside current sight. [FogOfWar reference](api-reference.md#fogofwar)
