# 5. Collect lights and show the score

[TR](../tr/tutorialtr5.md) · [Lesson index](index.md) · [Previous](tutorial4.md) · [Next](tutorial6.md)

**Goal.** Collect a light and see the score change.

Copy [tutorial5.py](../code/tutorial5.py) to `grove/main.py`. Each light is an `Area`. An area detects overlap and leaves the player free to walk through. Its `body_entered` signal calls `collect()`. The `taken` flag prevents a second collection, then `destroy()` removes the light. `Grove` owns the score and updates a screen label.

Run `doku2d run`. Walk east from the opening position to the first light.

**Check.** The light disappears and the label changes to `Lights: 1 / 3`. [GUI guide](../../gui.md) · [Core guide](../../core.md)
