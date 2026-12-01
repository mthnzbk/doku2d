# 6. Add sound and a save slot

[TR](../tr/tutorialtr6.md) · [Lesson index](index.md) · [Previous](tutorial5.md) · [Next](tutorial7.md)

**Goal.** Hear a sound when you collect a light, then restore your progress.

1. Save [make_chime.py](../code/make_chime.py) in `grove/`. Run `python make_chime.py` there. It creates `assets/chime.wav` using Python's standard library.
2. Copy [tutorial6.py](../code/tutorial6.py) to `grove/main.py`. `AudioPlayer` plays the chime after a pickup. The F5 and F9 actions save and load the named JSON slot `grove`. The slot contains the score, player position and remaining light positions.
3. Run `doku2d run`. Collect one light, press F5, change your position or score, then press F9.

By default, saves go to your operating system's user data area. To keep them in the tutorial folder, enable the commented `[storage]` section and `directory = ".user-data"` in `doku2d.toml`.

**Check.** The pickup plays a short chime. Loading restores the saved position and lights. [Audio guide](../../audio.md) · [Runtime guide](../../runtime.md)
