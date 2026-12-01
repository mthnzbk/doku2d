# Input

[TR](inputtr.md) · [Documentation](index.md)

**How do I make a keyboard key and a controller button do the same thing?** Bind both to one action.

```python
from doku2d import Game, JoyButton, Key

game = Game()
game.input.bind('interact', Key.E, JoyButton(0))
```

Check `self.input.is_action_just_pressed('interact')` inside an entity's update method. Use `is_action_pressed` for held input, `is_action_just_released` for release and `get_action_strength` for an analog value. `get_axis(negative, positive)` gives a signed axis. `get_vector()` uses `move_left`, `move_right`, `move_up` and `move_down` with normalized diagonals by default.

## Bindings and focus

- Use `MouseButton(0)` for the primary mouse button. `JoyAxis('X', direction=1, deadzone=.2)` reads an axis. Set `device=0` for a particular controller. Default movement binds WASD, arrows and controller axes.
- `bind` replaces an action's bindings. Use `capture_binding` for a settings menu, `cancel_binding_capture` to stop and `binding_hint` or `InputHint` to show the active binding. `InputHint(..., icons={'Gamepad 1': 'res://ui/a.png'})` supplies a per-binding icon.
- Use `push_context(...)` and `pop_context(token)` for a menu's input context. A focused editor can consume input. `global_action=True` bypasses general GUI suppression while leaving consumed events with the GUI.
- Use `action_press(action, strength, source=...)` and `action_release(action, source=...)` for programmatic input. Different sources are tracked independently.

## Touch and vibration

```python
from doku2d import Anchor, VirtualJoystick

stick = game.add(VirtualJoystick())
stick.anchor = Anchor.BOTTOM_LEFT
stick.offset = (24, -24)
game.input.bind_gesture('zoom', 'pinch')
```

`VirtualJoystick` drives ordinary movement actions. `TouchScreenButton.action` binds a touch button to an action. The gesture recognizer works with touches the UI did not capture and leaves Android's system edge gestures to the OS. Gesture names include `pinch`, `swipe_left`, `swipe_right`, `swipe_up`, `swipe_down` and `long_press`. `gesture_value('zoom')` gives the signed pinch change for the frame.

`game.input.vibrate(duration=.12, strength=.55)` returns whether supported hardware accepted the effect. Windows uses XInput, Android uses the phone vibrator, and other desktop hosts can use a system-provided SDL2 library. Set `game.input.vibration_enabled = False` to turn it off. [Touch tutorial](tutorials/en/tutorial8.md)
