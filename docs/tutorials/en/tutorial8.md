# 8. Add controls for Android

[TR](../tr/tutorialtr8.md) · [Lesson index](index.md) · [Previous](tutorial7.md) · [Next](tutorial9.md)

**Goal.** Prepare the same game for a phone.

Copy [tutorial8.py](../code/tutorial8.py) to `grove/main.py`. On Android, the game adds a `VirtualJoystick` and two buttons. The joystick uses the same movement actions as the keyboard. The buttons call the save and load methods already written in lesson 6.

The joystick is anchored to the bottom-left and the buttons to the bottom-right. Anchored controls use the system safe area on Android. Keep the TOML and assets in the project before moving it to another build host.

**Check.** Desktop keyboard controls still work. You will test the touch controls on the device in the Android build lesson. For a short desktop launch run `doku2d run --frames 3`. [Touch input](../../input.md)
