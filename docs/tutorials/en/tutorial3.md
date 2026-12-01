# 3. Move with the keyboard

[TR](../tr/tutorialtr3.md) · [Lesson index](index.md) · [Previous](tutorial2.md) · [Next](tutorial4.md)

**Goal.** Use the built-in movement actions.

Replace `grove/main.py` with [tutorial3.py](../code/tutorial3.py). The new method is `Player.physics_update(dt)`. The engine calls it at fixed intervals. `self.input.get_vector()` gives a direction from WASD, the arrows or a controller. Multiply it by 180 for a speed of 180 world units per second. Then call `move_and_slide()` once per physics update.

Run `doku2d run` from `grove/`.

**Check.** Horizontal and diagonal motion feel consistent. Leave walls for the next lesson. [Input guide](../../input.md) · [Physics guide](../../physics.md)
