# GUI

[TR](guitr.md) · [Documentation](index.md)

**How do I make a button?** Add a `Button` and connect a function to its `pressed` signal.

```python
from doku2d import Button, Game

game = Game()
button = game.add(Button(text='Start'))
button.position = (24, 24)
button.pressed.connect(lambda: print('Start'))
game.run()
```

Controls use screen coordinates. Set `size`, use an `Anchor` with an offset or put several controls in a `VBox`, `HBox`, `Grid` or `Center` layout. A layout keeps controls arranged when the window changes. Anchored controls use the Android safe area unless you set `use_safe_area = False`.

## Pick a control

| Need | Types |
|---|---|
| Background or text | `Panel`, `Label`, `RichLabel` |
| Click and toggle | `Button`, `TextureButton`, `CheckBox`, `CheckButton` |
| Text entry | `LineEdit`, `TextEdit` |
| Numbers and progress | `Slider`, `SpinBox`, `ScrollBar`, `ProgressBar`, `TextureProgressBar` |
| Choose items or organize views | `ItemList`, `OptionButton`, `TabBar`, `Tree`, `ColorPickerButton` |
| Image frame and controls | `NinePatchRect`, `TouchScreenButton`, `VirtualJoystick`, `InputHint` |

`Control` supplies focus, pointer behavior, clipping, minimum size and theme lookup. Use `grab_focus()` or `release_focus()` when a keyboard interaction requires it. `LineEdit.secret=True` masks a password. `TextEdit` supports horizontal and vertical scrolling, selection and optional line numbers. Use `Tree` for expandable items and attach drag data or a drop handler when items can be rearranged. [GUI demo](../examples/gui_demo.py)

## Themes and textured panels

Set a `Theme` for the game, a layout or one control. Use `Theme.load(...)` with a TOML file and `theme.variant(...)` for a small change. The theme sets colors, font, size, corners and spacing. For a textured panel, set a `NinePatchRect` texture and `patch_margin=(left, top, right, bottom)`. `edge_mode='tile'` repeats the pattern and `draw_center=False` draws just the frame.

`RichLabel` supports common formatting tags, links and character effects such as wave, shake and rainbow. Use its effect hooks for custom effects. Check the [RichLabel reference](api-reference.md#richlabel) before adding more tags.

## Text and selection

Set `placeholder` to guide text entry, `editable=False` to make a field read-only, or `max_length` to limit input. `TextEdit` exposes both scrollbars as `h_scrollbar` and `v_scrollbar`. When `game.ui.keyboard_captured` is true, a text control is holding keyboard focus. On Android, the software keyboard changes the usable screen area. Use anchors and `game.safe_area` when placing controls.

Use `add_item()` for list options and `add_tab()` for tab labels. Select a list entry with `select(index)` and read its current selection with `selected_indices`. `TabBar.current_tab` gives the active tab. `InputHint` follows the most recently used input device.

## Drag and drop

Set `drag_source` on the source to provide a payload. Set `drop_filter` on a destination to decide which payloads it accepts. For a custom control implement `get_drag_data`, `can_drop_data` and `drop_data`. Wrap the payload in `DragData(value, preview='Label')` to supply a preview as it moves. When an item is dropped, update the game state in the target's `dropped` handler. In a `Tree`, use `item_at(position)` to find the target row and `move_item(item, parent=branch)` to move a branch. [Control reference](api-reference.md#control) · [Tree reference](api-reference.md#tree)

## Localized interfaces

```python
from doku2d import Label, tr

game.localization.add_catalog('en', {'menu.play': 'Play'})
game.localization.add_catalog('tr', {'menu.play': 'Oyna'})
game.add(Label(text=tr('menu.play')))
game.locale = 'tr'
```

Use JSON catalogs with `load_catalog(locale, path)` or `[localization.catalogs]`. The displayed language updates for `tr(...)` text. Missing keys can fall back to a base language, a fallback locale or the default text. To reload changed values during development, call `game.resources.unload(path)` and load the catalog again. New and edited keys merge into the active catalog. Restart to drop removed keys. Build a new encrypted pack for changes in an exported game.
