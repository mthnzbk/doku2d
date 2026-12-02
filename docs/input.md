# Input

[TR](inputtr.md) · [Documentation](index.md)

Bind a key to a named action to get started. The examples below use an existing `Game` instance.

## Bindings and focus

The default `move_left/right/up/down` actions combine WASD, arrow keys and gamepad axes. Diagonal movement is normalized and analog strength is preserved. `jump` uses Space and gamepad button 0, `interact` uses E and button 0, and `pause` uses Escape, P and button 7. Button numbers can vary by controller.

```python
from doku2d import Key, JoyButton, JoyAxis, MouseButton

game.input.bind("attack", Key.F, JoyButton(2), MouseButton(0))
game.input.bind("move_right", Key.D, Key.RIGHT, JoyAxis("X", deadzone=0.2))

# update veya physics_update içinde:
if self.input.is_action_just_pressed("attack"):
    self.attack()

held = self.input.is_action_pressed("attack")
released = self.input.is_action_just_released("attack")
strength = self.input.get_action_strength("attack")
horizontal = self.input.get_axis("move_left", "move_right")
direction = self.input.get_vector()  # Or pass four custom action names.
```

`bind` replaces an action's previous mapping. `JoyButton(..., device=0)` and `JoyAxis(..., device=0)` target a particular controller. The default accepts any device. The press or release edge is available once in frame processing and once in physics processing. If a frame has no physics step, the edge is retained for the next one. Focus loss clears input.

Game actions are suppressed while a GUI control captures the keyboard. Keys consumed by the GUI stay out of gameplay until released. `global_action=True` exempts an action from general focus suppression. GUI consumption still takes precedence. Leave text-entry shortcuts scoped to gameplay if they should stay inactive while typing. Use `push_context(...)` and `pop_context(...)` for menus that allow only certain actions. [Player preferences and rebinding](runtime.md#rebinding-in-a-settings-menu)

## Touch controls

```python
from doku2d import TouchScreenButton, VirtualJoystick

button = TouchScreenButton()
button.action = "jump"
game.add(button)

stick = game.add(VirtualJoystick())  # Binds to the default move_* actions.
stick.bind_actions("left", "right", "up", "down")  # Optional custom action names.
```

Touch controls use the usual GUI size and position rules. To send virtual input yourself, call `action_press("jump", source=control)` and `action_release(...)`. Sources are independent, so releasing one leaves input held by another source active. Hiding, disabling or removing a touch control releases its input. [Touch tutorial](tutorials/en/tutorial8.md)

## Gestures, input hints and vibration

Bind a pinch, swipe or long press that the UI leaves unhandled. Android lets the system handle touches that start in the OS gesture area.

```python
from doku2d import InputHint

game.input.bind_gesture('map_zoom', 'pinch')
game.input.bind_gesture('next_page', 'swipe_left')
game.input.bind_gesture('inspect', 'long_press')
game.add(InputHint('interact', caption='Interact',
                   icons={'Gamepad 1': 'res://ui/gamepad-a.png'}))
```

`game.input.gesture_value('map_zoom')` gives the signed pinch change for that frame. Use `swipe_left`, `swipe_right`, `swipe_up` or `swipe_down` for swipes. `InputHint` updates when the binding or device changes and uses a text label if there's no matching icon.

`game.input.vibrate(duration=0.12, strength=0.55)` returns `True` if the Android device or supported desktop controller accepts the effect. Windows uses XInput. Other desktop hosts can use SDL2 when it is available. Let players turn it off with `game.input.vibration_enabled = False`.
