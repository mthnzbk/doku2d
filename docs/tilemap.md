# TileMap and Tiled

[TR](tilemaptr.md) · [Documentation](index.md)

Copy your Tiled map, tilesets and images into the asset directory. The
starter includes `level.tmj` and the images it uses. Run
`python -m examples.world_demo` to try `examples/assets/world/forest.tmj`.
Move with WASD, arrows or a gamepad. Space shakes the camera and P or
Escape pauses. The bottom controls change the foreground, sound and zoom.
Positional sounds grow louder near their source and pan as you pass it.
Use `--frames 120` to exit automatically.

## Load a Tiled map

```python
from doku2d import Game, TileMap

game = Game()
world = game.add(TileMap.from_tiled("assets/level.tmx"))
world.layers["Ground"].visible = True
world.layers["Canopy"].z_index = 20

game.run()
```

Access layers by name. Tiled groups become paths such as `World/Ground`.
Combined visibility, opacity, tint, offset and parallax are preserved.
Tile, image and object layers are supported. Image layers can repeat.
Tile objects draw their images while other objects remain game data.

The map registers its layers and removes them when it leaves.
The map's position, rotation and scale affect layer rendering. A layer
can set its own `position`, `rotation`, `scale`, `visible`, `opacity`,
`tint`, `parallax`, `canvas` and `z_index`. Layer depth is added to map
depth. For example, use depths 0 for ground, 10 for actors and 20 for
foreground leaves. Canvas order still applies. `layer.parallax=(.5,.5)`
scrolls a layer more slowly.

### Read map data directly

```python
from doku2d import TiledParser, TileMap

data = TiledParser.parse("assets/level.tmj")  # Only reads and parses data.
world = TileMap(data)                        # Loads textures at this point.
```

The parser runs without opening a window or creating GPU textures.
`MapData` exposes `tile_size`, `size`, `layers`, `tilesets`, `properties`,
`infinite`, `render_order`, `parallax_origin` and `background_color`.
`TileCell` stores a tileset index and local tile ID. Flip flags have
separate fields.

Supported Tiled data includes the following.

- Orthogonal and isometric maps in TMX and JSON (`.tmj` or `.json`).
- Embedded or external TSX and TSJ tilesets, including multiple tilesets.
- Atlas and image collection tilesets, margins, spacing and tile offsets.
- Arrays, TMX XML tile lists, CSV and Base64. Compressed data can use zlib or gzip.
- Finite or infinite chunked maps and negative cell coordinates.
- Horizontal, vertical and diagonal flips and all four orthogonal render orders.
- Groups, animated tiles, layer tint, opacity, parallax and repeating images.
- Object ID, name, class, position, size, rotation, points and custom properties.
- File properties and images resolved from the map or tileset that refers to them.

The parser raises an error for staggered and hexagonal maps, zstd and
external object templates. Orthogonal tile objects are bottom-left aligned.
Edge Wang sets become autotile rules. Text and polygon objects remain
metadata. [Tile collisions](physics.md#collision-geometry-from-tiles)

### Isometric maps

Select **Isometric** in Tiled and save a `.tmj` or `.tmx` file.
Mark walkable tiles and obstacles. `load_map` reads the orientation.
Drawn tiles appear as diamonds while pathfinding works with row and
column coordinates. Convert a picked point with `world_to_map`,
calculate the route with `find_path`, and convert the result back
to world positions with `map_to_world`.

```python
tilemap = game.add(game.resources.load_map('res://maps/town.tmj'))
start = tilemap.world_to_map(player.position)
goal = tilemap.world_to_map(clicked_world_position)
route = [tilemap.map_to_world(cell) for cell in tilemap.find_path(start, goal)]
```

Draw overlapping actors and independent objects on a shared
`Canvas(y_sort=True)` with equal `z_index`. Set `y_sort_offset` to
sort them by their feet.

### Object markers and custom properties

```python
spawn = next(obj for obj in world.objects if obj.name == "PlayerSpawn")
player.position = world.transform.transform_point(spawn.position)
speed = spawn.properties.get("speed", 220)
```

`world.objects` combines object layers. `MapObject` exposes `id`,
`name`, `type`, `position`, `size`, `rotation`, `shape`, `points`,
`tile`, `properties`, `layer`, `visible` and `text`. Positions use
map-local pixels and include group and layer offsets. Convert one to
world coordinates with `world.transform.transform_point(marker.position)`.
Object-reference properties preserve the referenced ID. Object and
layer visibility remain separate.

### Spawn entities from Tiled objects

Add a point to an object layer, set its class to `Chest` and give
it a string property `loot` with a value such as `iron_key`.
Register a factory before adding the map.

```python
world = game.resources.load_map('res://maps/village.tmj')
world.register_object('Chest', lambda marker: Chest(loot=marker.properties['loot']))
game.add(world)
```

`Chest` is your game's class. The engine calls the factory once per
matching marker and moves the result to the marker's world position.
Your factory decides how to use the properties. Spawned entities leave
with the map. Unregistered markers remain readable in `world.objects`.

## Build and edit a map in code

```python
from doku2d import TileMap, TileSet

world = TileMap(tile_set=TileSet("tiles.png", tile_size=(32, 32)))
ground = world.add_layer("Ground", z_index=0)
ground.fill((0, 0, 30, 20), 0)
ground.set_cell((4, 6), 3)
ground.set_cell((5, 6), 3, flip_h=True)
ground.erase_cell((7, 6))
game.add(world)
```

Local tile ID `0` is the first tile. `None` is empty. Use `erase_cell()`
or pass `None` or `-1` to `set_cell` to clear a cell. Specify a tileset
with an index such as `tileset=1` or a name such as `tileset="Forest"`.
`add_tileset` returns the new tileset index. `get_cell((x,y))` returns
a `TileCell` or `None`. `layer.cells` is a read-only view. Use
`fill((x, y, width, height), local_id)` to paint a rectangle, `clear`
to empty cells and `remove_layer` to detach a layer. Listen for
`changed` to react to edits. The tileset artwork can use dimensions
different from the map grid's `tile_size`.

`map_to_local((x,y))` returns a cell's center and `local_to_map(point)`
returns its coordinates. `map_to_world` and `world_to_map` also apply
the map transform. `bounds` is in local pixels and `world_bounds` is
the transformed box. For example, use `camera.bounds = world.world_bounds`.

The renderer caches geometry in `chunk=(16,16)` cell blocks. It prepares
and draws visible blocks, rebuilds a block after a cell edit, and updates
animated geometry as frames change. Render chunks are independent of
the chunk sizes stored in infinite Tiled maps.

## Stream a large world

`TileMapStream` follows a player or position function. It loads nearby
`TileMap` regions and removes their layers, colliders and entities as
they leave range. Each region still caches its own render chunks.

```python
from doku2d import TileMapStream

world = game.add(TileMapStream.from_directory(
    'res://regions', size=(10_000, 10_000), tile_size=(16, 16),
  chunk_size=(32, 32), target=player, radius=1, loads_per_step=1, lookahead=8,
))
```

Name Tiled regions `0_0.tmj`, `1_0.tmj`, `0_1.tmj` and so on. Each
file starts at its local `(0, 0)`. The loader also accepts `.tmx`.
Tiled data is prepared in the background ahead of travel. `lookahead`
is measured in tiles. Use zero to disable direction prediction. Map
and entity creation run on the game thread. If a teleport needs a
region immediately, the engine waits for preparation or prepares it
directly. Regions share matching textures.

With `cover_view=True`, camera-visible regions outside the target radius
stay loaded. Newly visible regions load before drawing. This can exceed
the target's usual region count and the `loads_per_step` budget.

For a procedural world, pass `loader(origin, size)`. If you also pass
`prepare=prepare_region`, the engine runs `prepare_region(origin, size)`
in the background and passes its result to `loader(origin, size, prepared)`.
Prepare plain data in the worker and create tile maps, textures and physics
bodies in the loader. `origin` and `size` are in tiles. An edge region
may be smaller. Return a fresh local `TileMap`, a
`TileMapChunk(tilemap, entities)` or `None` for empty space. Store
persistent player edits separately and apply them in the loader.

`radius=1` keeps up to a 3 × 3 area around the target. The engine spreads
loads across physics steps, nearest first. Use `world.refresh(full=True)`
to load the surroundings immediately at startup or after fast travel.
`world.loaded_chunks` lists active maps and `world.world_bounds` gives
the full pixel bounds. Regions and collisions stay within those bounds.
Choose the world origin with `position`.
[Streaming API](api-reference.md#tilemapstream) · [Navigation](navigation.md)

## File formats

[Tiled JSON](https://doc.mapeditor.org/en/stable/reference/json-map-format/) ·
[TMX](https://doc.mapeditor.org/en/stable/reference/tmx-map-format/) ·
[Global tile IDs and flip flags](https://doc.mapeditor.org/en/stable/reference/global-tile-ids/)

Use `game.resources.load_map(path)` or
`TileMap.from_tiled(path, resources=game.resources)` to share the
project asset root and cache. For direct parsing of protected assets,
pass `resources=game.resources` to `TiledParser.parse()`.

## Autotile

```python
from doku2d import TileSet, TileMap

tiles = TileSet("terrain.png", tile_size=(32, 32))
tiles.add_autotile("grass", range(16))
world = TileMap(tile_set=tiles)
ground = world.add_layer("Ground")
ground.paint_terrain([(0, 0), (1, 0), (2, 0)], "grass")
ground.set_terrain((1, 1), "grass")
ground.erase_cell((1, 0))
```

The example's `range(16)` assumes the first 16 atlas tiles follow
mask order. For another layout, supply `{mask: tile_id}`. Use
`set_terrain()` to paint and `erase_cell()` to remove. Every edit
refreshes the cell and its neighbors. Tile ID `0` is usable.

| Neighbor | Bit |
| --- | --- |
| North | 1 |
| East | 2 |
| South | 4 |
| West | 8 |
| Northeast | 16 |
| Southeast | 32 |
| Southwest | 64 |
| Northwest | 128 |

`mode="sides"` uses the first four bits for 16 patterns. East plus
west is `2+8=10`. `mode="blob"` includes corners. A corner only
counts when both adjacent edges connect, which allows the classic
47-pattern blob set.

```python
tiles.add_autotile("stone", {0: 20, 3: 21, 19: 22}, mode="blob", fallback=20)
```

An undefined mask uses `fallback`, the tile for mask 0 if there
is no fallback, or the first defined tile. Supply already oriented
tile IDs. Separate terrain names do not connect. Use separate
variants if automatic inference would otherwise find the same ID
in multiple terrains. Use `tileset=...` to select another tileset's rule.

Tiled edge Wang rules use `Set/Color` names. Single-color sets also
support the short `Set` name. The examples use `"Ground"` and `"Water"`.
These rules match two states per edge. Corner and mixed Wang data
remains in the parsed map, and you can define blob rules by hand.
Existing Tiled cells that match a rule are recognized as neighbors.
`layer.update_terrain("Water")` associates and updates existing cells
for that rule. After changing a rule, `update_terrain()` refreshes cells
already associated with it.

## Animated autotile

Define a regular tile animation for a tile ID selected by autotile.

```python
tiles.add_autotile("water", range(16))
for mask in range(16):
    tiles.add_animation(mask, [mask, mask + 16, mask + 32], fps=5)

water = world.add_layer("Water")
water.paint_terrain([(4, 2), (5, 2), (5, 3)], "water")
```

The atlas has three rows, each with the same 16 connection variations.
The engine picks the variation from neighbors, then draws its current
frame. Use `durations=[.1,.2,.1]` for per-frame durations in seconds.
Tiled animations use the same system.

Tiles share the map's animation clock. Painting or erasing preserves
its current phase. Pausing the game pauses the clock. Animated
autotile can carry collision data. Collision refreshes when a
connection variant changes and stays intact as the artwork animates.
`TileMapStream` regions share a clock, so newly loaded regions start at
the current frame.
