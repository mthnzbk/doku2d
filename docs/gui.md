# GUI

[TR](guitr.md) · [Documentation](index.md)

Add a `Button` and connect its `pressed` signal to respond to a click. Controls
are independent entities. `game.add(control)` puts a control on the default
screen canvas. Use `canvas=game.world` for a label that belongs in the world.
Pointer positions are converted through the camera, rotation and scale.

```python
from doku2d import Game
from doku2d.gui import Button, LineEdit, Slider, ProgressBar, VBox

game = Game()
column = VBox()
column.position = (32, 32)
column.size = (320, 220)
button = column.add(Button(text="Start"))
entry = column.add(LineEdit())
entry.placeholder = "Player name"
slider = column.add(Slider(value=60, step=1))
progress = column.add(ProgressBar(value=60))
slider.value_changed.connect(lambda value: setattr(progress, "value", value))
button.pressed.connect(lambda: print(entry.text))
game.add(column)
game.run()
```

## Shared behavior

Set `position`, `size`, `min_size`, `max_size`, `rotation`, `scale`,
`visible`, `disabled`, `font`, `font_size`, `theme` and `anchor` on a
control. An anchor such as `Anchor.BOTTOM_RIGHT` with an `offset` keeps
the control in place when the logical screen size changes.

Signals report pointer hover, focus, resizing and raw GUI input. Use
`grab_focus()` and `release_focus()` to change focus. Tab and Shift+Tab
traverse controls in registration order. Enter and Space activate buttons.
`mouse_filter` accepts `stop`, `pass` and `ignore`. A stopped event never
reaches game objects. If your game polls keyboard input, check
`game.ui.keyboard_captured` while a text control has focus.

Controls clip to their bounds by default. Set `clip_contents=False` to allow
overflow. Popups draw over the screen outside the owning control's bounds.

## Controls

- `Panel` draws a background. `Label` draws plain text. `RichLabel` supports
  `[b]`, `[i]`, `[color=#RRGGBB]` and `[url=value]`. Clicking a link emits
  `meta_clicked(value)` so your code can decide what to do.
- `Button`, `CheckBox`, `CheckButton` and `TextureButton` expose toggle state
  through `button_pressed` and emit `pressed`, `button_down`, `button_up`
  and `toggled`. `TextureButton` accepts normal, hover, pressed and disabled
  textures.
- `LineEdit` and `TextEdit` support Unicode, selection with Shift, Ctrl+A,
  Ctrl+C/X/V, Ctrl+Z/Y, arrows and Home/End. Set `placeholder` for a hint,
  `editable=False` for read-only text and `max_length` for an input limit.
  `LineEdit` emits `text_submitted(text)` and has a `secret` password mode.
  Multiline `TextEdit` shows `h_scrollbar` and `v_scrollbar` when needed.
  Use the wheel to scroll vertically or Shift+wheel to scroll horizontally.
  Enable the right-click and emoji menus with `context_menu_enabled` and
  `emoji_menu_enabled`. Call `add_gutter(line_numbers=True)` for line numbers.
- `ProgressBar`, `TextureProgressBar`, `Slider`, `SpinBox` and `ScrollBar`
  share the `Range` behavior. Adjust a slider by dragging or using arrow
  keys. Enter a number in a spin box and press Enter, or use +/−. A
  scrollbar's `page` sets the visible span and `vertical` sets the axis.
  `TextureProgressBar` supports horizontal and vertical texture fills and
  clipping.
- `ItemList` accepts `add_item()` or `items=[Item(...)]`. Choose `select_mode`,
  call `select(index)` and read `selected_indices`. Ctrl selects multiple
  items. Double-click and Enter activate an item.
- `TabBar` exposes `tabs`, `current_tab` and `add_tab()`. Handle
  `tab_close_pressed(index)` to remove a tab and update its associated view.
- `OptionButton` opens a choice list. `ColorPickerButton` opens an 8-bit
  RGBA picker. `InputHint` follows the most recently used input device.

`TextureProgressBar` provides linear fill modes. `RichLabel` renders its
own tags. `TextEdit` leaves the operating system in charge of the IME
candidate window.

### Nine-slice frame

`NinePatchRect` splits a texture into nine pieces. `patch_margin` gives the
left, top, right and bottom slice widths in source pixels. The edges grow
with the target rectangle while the corners retain their size. Small targets
shrink the borders proportionally. Use `region_rect` to choose a source
region and `draw_center=False` to draw only the frame.

```python
from doku2d import NinePatchRect

frame = game.add(NinePatchRect())
frame.texture = game.resources.get_texture('res://ui/inventory-frame.png')
frame.patch_margin = (8, 8, 8, 8)
frame.size = (320, 180)
frame.draw_center = False  # Draw only the frame.
```

Use `frame.edge_mode = 'tile'` to repeat patterned edges. The final repeat
is clipped to fit. The default `'stretch'` mode extends each edge.

## Tree

```python
from doku2d import Tree

tree = game.add(Tree())
missions = tree.add_item("Quests", expanded=False)
quest = tree.add_item("Mektubu teslim et", parent=missions, data="letter")
tree.item_activated.connect(lambda item: print(item.data))
tree.select(quest)
```

Left and Right close and open branches. Up and Down navigate visible rows
and Enter activates the selection. Click the branch marker to expand an
item or use the mouse wheel to scroll. Call `set_expanded(item, value)` to
change a branch from code or `remove_item(item)` to delete its subtree.
[Tree reference](api-reference.md#tree)

## Drag and drop

```python
from doku2d import DragData

inventory_slot.drag_source = lambda position: DragData(item, preview=item.name)
equipment_slot.drop_filter = lambda position, data: data.kind == "tool"
equipment_slot.dropped.connect(equip_item)  # equip_item(data, position)
```

`drag_source` receives the starting position in local coordinates. Return
`None` for an empty slot. A `DragData` preview can be text, a `Texture`
or an `AtlasRegion`. `drop_filter` receives the destination's local pointer
position and the payload.

The engine handles the drag threshold, preview, target highlighting and
cancellation. The source emits `drag_started(data)` and
`drag_finished(data, accepted)`. An accepted drop emits
`dropped(data, position)` on the target. Subclasses can implement
`get_drag_data`, `can_drop_data` and `drop_data`.

Use `Tree.item_at(position)` to find a target row and
`tree.move_item(item, parent=branch)` to move an item with its subtree.
Update your inventory or reorder items in the drop handler.
[Control reference](api-reference.md#control)

## Layout and themes

`HBox`, `VBox`, `Grid` and `Center` arrange controls. Use
`add(control, expand=True)` to share extra space. Configure `spacing`,
`set_margins()` and `Grid.columns`. Layouts can nest, and each control
belongs to one layout at a time. Removing a layout removes the controls
it registered. Your game controls the lifetime of entities that were
already registered with `Game`. Hiding a layout hides its members and
stops input from reaching them.

Set `game.ui.theme` to change the default colors, font, sizes, corners and
spacing. A layout passes its theme to its children. `control.theme` takes
priority. Use `control.font_size = None` to inherit the theme font size.

```python
game.ui.theme = "res://theme.toml"
menu.theme = game.ui.theme.variant(radius=4)
```

```toml
[theme]
font_size = 18
font = "fonts/menu.ttf"
accent = [103, 221, 190]
radius = 10
```

Use `Theme.load(...)` to load a TOML theme and `theme.variant(...)` to make
a variation. Relative font paths resolve from the theme file. `res://`
paths start at the asset directory. The default is the engine's Noto Sans
font. Set `show_focus=True` to draw the additional focus outline.

## Touch controls

On Android, anchored controls use the safe area inside cutouts, system bars
and edge gesture regions. `game.safe_area` returns `(x, y, width, height)`
in logical screen coordinates for manual HUD placement and custom drawing.
The visible keyboard can change the usable area. Set
`control.use_safe_area = False` for a decoration that fills the screen.

`TouchScreenButton` tracks multiple touches. If it has an `action`, read
its state with `game.ui.is_action_pressed(action)`. `VirtualJoystick.value`
is a normalized direction. Its signals are `moved(value)`, `pressed`,
`released`, `tapped` and `flicked`. Set `joystick_mode` to `fixed`,
`dynamic` or `following`. You can try the controls with a mouse.

## GUI demo

Run `python -m examples.gui_demo` from the repository. The demo covers
controls, text editing, lists, textures, nine-slice frames and the virtual
joystick. Use `python -m examples.gui_demo --frames 120` to close it
automatically. [GUI demo source](../examples/gui_demo.py)

## RichLabel animations

With `bbcode_enabled=True`, use these five built-in effects.

```python
label = RichLabel(text="[wave amp=4 freq=2]Merhaba[/wave]")
label.bbcode_enabled = True
```

| Effect | Example |
| --- | --- |
| Wave | `[wave amp=4 freq=2]Text[/wave]` |
| Circular motion | `[tornado radius=3 freq=1]Text[/tornado]` |
| Shake | `[shake rate=20 level=2]Text[/shake]` |
| Rainbow | `[rainbow speed=0.2 sat=0.65 val=1]Text[/rainbow]` |
| Pulse | `[pulse freq=1]Text[/pulse]` |

Tags can nest. Numeric parameters are optional. The default motion
distances suit small interface text. `restart_effects()` resets the
animation clock. Entity pause rules apply. `effect_padding` leaves space
for characters moving beyond the text rectangle.

Use `install_effect("custom", callback)` to register an effect. The
callback receives a `CharacterEffect` and a parameter dictionary. It can
change `offset`, `color`, `scale` and `visible`. `index` is the position
in the string and `elapsed` is animation time in seconds. Effects work
on Python characters. Complex shaping and combined Unicode sequences
can span several of those characters. The demo's **Text effects** tab
shows all five effects and combinations.
[RichLabel reference](api-reference.md#richlabel)

## Localized interfaces

Create `locale/tr.json` and `locale/en.json` under the asset directory.
Each catalog maps keys to strings. The following is a Turkish catalog.

```json
{"menu.play": "Oyna", "menu.coins": "{count} altın"}
```

```python
from doku2d import Button, Label, tr

game.localization.load_catalog('tr', 'res://locale/tr.json')
game.localization.load_catalog('en', 'res://locale/en.json')
play = game.add(Button(text=tr('menu.play'), fit_text=True))
coins = game.add(Label(text=tr('menu.coins', count=3)))
game.locale = 'tr'
```

Buttons, labels, list items, tabs and text placeholders marked with
`tr(...)` update when the language changes. Plain strings and player
input retain their values. Set `fit_text=True` on `Label` or `Button` to
let text width determine the control's width. An `HBox` then lays out
neighboring controls accordingly.

A missing key falls back from a regional locale such as `tr-TR` to its
base locale `tr`, then to the fallback locale. If it is still missing,
the engine uses `tr(..., default='Play')` or the key itself.
`game.localization.locale_changed` lets your game respond to the change.

For `Game.from_project()`, you can declare catalogs in the project file.

```toml
[localization]
locale = "tr"
fallback = "en"

[localization.catalogs]
tr = "locale/tr.json"
en = "locale/en.json"
```

Paths are relative to the asset directory and are included in normal
builds. With `persist_preferences=True` the selected language is saved
along with other preferences.

### Reload a catalog during development

Change `game.locale` to switch among catalogs you have already loaded.
After editing a JSON file, bind these calls to your game's debug key or
menu to refresh strings in the same locale.

```python
path = 'res://locale/tr.json'
game.resources.unload(path)
game.localization.load_catalog('tr', path)
```

`unload` evicts the cached file. `load_catalog` reads it again and merges
new or changed keys. Deleted keys remain in memory until you restart.
Rebuild an encrypted `.dpk` to include catalog updates.
