# 7. Reset a level

[TR](../tr/tutorialtr7.md) · [Lesson index](index.md) · [Previous](tutorial6.md) · [Next](tutorial8.md)

**Goal.** Reset the map, player and lights together.

Copy [tutorial7.py](../code/tutorial7.py) to `grove/main.py`. `game.create_scope()` creates a level lifetime. Add its map, player and lights through `scope.add(...)`. `scope.close()` removes them together. The label and audio player belong to the game and stay available during the reset.

Run `doku2d run`. Collect a light, then press F2.

**Check.** The player returns to the spawn point and the score returns to zero. The F5 save remains available on disk. [Runtime guide](../../runtime.md)
