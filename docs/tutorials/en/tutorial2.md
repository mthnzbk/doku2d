# 2. Put a player on screen

[TR](../tr/tutorialtr2.md) · [Lesson index](index.md) · [Previous](tutorial1.md) · [Next](tutorial3.md)

**Goal.** Start the game with one visible player.

From now on, the course's code files are snapshots of the same game. On GitHub, use **Raw** to download a checkpoint. Copy the contents of [tutorial2.py](../code/tutorial2.py) into your game's `grove/main.py`. Keep `doku2d.toml` and `assets/` from lesson 1.

`Game.from_project(PROJECT)` loads the settings next to the script. `game.add(...)` registers the player. `game.run()` opens the window and runs the game loop. A `CharacterBody` is a physics object we can move in lesson 3. This one is drawn as a simple rectangle.

From `grove/` run `doku2d run`.

**Check.** A turquoise rectangle appears. There is no movement in this checkpoint. The short output check is `doku2d run --frames 3`.
