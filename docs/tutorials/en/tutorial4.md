# 4. Load the map and its walls

[TR](../tr/tutorialtr4.md) · [Lesson index](index.md) · [Previous](tutorial3.md) · [Next](tutorial5.md)

**Goal.** Walk on a Tiled map and stop at a wall.

Check that `grove/assets/level.tmj` and `grove/assets/tiles.png` are still present. They came from `doku2d create`. Replace `main.py` with [tutorial4.py](../code/tutorial4.py). The new line loads `res://level.tmj` with `collisions=True`, then adds it before the player. `res://` means the project's asset directory. The wall shapes use collision data authored in Tiled.

Run `doku2d run` from `grove/`. If loading fails, check the asset filenames and the image path saved in the map.

**Check.** The map appears and the player stops at its edge walls. [TileMap guide](../../tilemap.md)
