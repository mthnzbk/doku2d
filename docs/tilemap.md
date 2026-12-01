# TileMap and Tiled

[TR](tilemaptr.md) · [Documentation](index.md)

**How do I load the map I made in Tiled?** Copy the map, tilesets and images into the game's asset folder.

```python
from doku2d import Game

game = Game.from_project()
world = game.add(game.resources.load_map('res://level.tmj', collisions=True))
game.run()
```

The starter includes `level.tmj` and the images it uses. Tiled JSON (`.tmj`) and XML (`.tmx`) are accepted. Orthogonal and isometric orientations are supported. Tiled may refer to external `.tsx` or `.tsj` tilesets. Keep paths relative to the corresponding map or tileset. Staggered and hexagonal orientations, zstd and external object templates are outside the parser's supported set.

## Layers and editing

A map can contain tile, image and object layers. Choose order, tint, opacity, visibility and parallax per layer. Convert a cell center with `map_to_world((3, 4))` and convert a picked world point back via `world_to_map(point)`. This also works with diamond tiles. For independent objects that overlap in an isometric scene, enable Y-sorting on their canvas.

Use `TileSet(texture, tile_size=(16, 16))` for a custom map. Add a layer with `add_layer('Ground')`, set cells with `set_cell((x, y), local_id)` and clear a cell with `erase_cell()`. `fill((x, y, width, height), local_id)` paints a rectangle. [Tile collisions](physics.md#collision-geometry-from-tiles)

## Object markers

Read `world.objects` to find spawn points and custom data. Positions belong to the map. Convert a marker position with `world.transform.transform_point(marker.position)`.

To create game objects automatically, register a maker before adding the map:

```python
world = game.resources.load_map('res://level.tmj')
world.register_object('Chest', lambda marker: Chest(loot=marker.properties['loot']))
game.add(world)
```

Here `Chest` is a class defined by the game and the marker uses the `Chest` class in Tiled. The map sets the resulting entity's world position. Map-owned entities leave with it. `TiledParser.parse()` can read raw map data without a window or GPU. Pass `resources=game.resources` for protected assets.

## Large worlds

Use `TileMapStream.from_directory(...)` or a chunk provider to load regions close to the camera or player. A `TileMapChunk` can include objects whose lifetime follows the region. Prepare tile data in the background when practical. Create textures and game bodies on the game thread. Existing tile layers cache chunk geometry. Editing a tile rebuilds its collision chunk when collisions are enabled. See the checked-in [streaming API](api-reference.md#tilemapstream), [navigation](navigation.md) and [Tiled formats](https://doc.mapeditor.org/en/stable/reference/tmx-map-format/).

## Autotile and animated terrain

Autotile selects artwork based on neighboring cells of the same terrain. Use an atlas where the first row contains 16 connection shapes and the next two rows repeat those shapes for animation.

```python
from doku2d import TileMap, TileSet

tiles = TileSet('terrain.png', tile_size=(32, 32))
tiles.add_autotile('water', range(16))
for mask in range(16):
    tiles.add_animation(mask, [mask, mask + 16, mask + 32], fps=5)

world = TileMap(tile_set=tiles)
water = world.add_layer('Water')
water.paint_terrain([(4, 2), (5, 2), (5, 3)], 'water')
game.add(world)
```

The four edge bits are north 1, east 2, south 4 and west 8. East plus west is mask 10, which selects the eleventh tile above. Pass a `{mask: tile_id}` dictionary to use another layout. `mode='blob'` adds corners with bits 16, 32, 64 and 128 clockwise from northeast. A corner counts when both adjacent edges are connected. Use `fallback` for undefined masks.

Use `set_terrain()` for one cell and `erase_cell()` to remove it. Adjacent tiles update with the edit. Tiled edge Wang sets supply rules named `Set/Color`. Mixed or corner Wang data stays in the parsed data and can be paired with manually defined blob rules. Use `update_terrain()` after changing a rule.

Tiles in the map share an animation clock. Regions in the same `TileMapStream` also share a clock, so newly loaded regions join an animation at its current frame. Edits preserve the current animation phase. An artwork frame change keeps collision geometry intact. Use `durations` to assign a time in seconds to each frame.
