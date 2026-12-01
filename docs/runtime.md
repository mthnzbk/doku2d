# Runtime, levels and resources

[TR](runtimetr.md) · [Documentation](index.md)

**How do I remove a whole level at once?** Add its objects to a scope. Keep objects used by the whole game outside that scope.

```python
from doku2d import Entity, Game

game = Game()
level = game.create_scope()
actor = level.add(Entity('Actor'))
level.close()
assert actor.game is None
```

## Assets and background loading

`game.resources` resolves `res://` paths inside the asset directory. It caches textures, fonts, sound buffers, text, JSON, maps and atlases. `get_map()` returns editable map data. `load_map()` creates a `TileMap`. `read_bytes()` and `is_file()` work with folders and protected packs. Load a texture with `get_texture('res://player.png')`.

Use `preload(...)` for synchronous loading and `preload_async(...)` to prepare assets in the background. Poll the request's `progress`, `done` and `errors` as the game updates. `preloads_per_frame` limits results installed in one update. Scope-owned objects register asset use. Use `scope.preload(...)` or `scope.preload_async(...)` to register preload ownership explicitly. An asset used by an open scope or the whole game stays cached. `unload(path)` removes a single cache entry and `clear()` resets it.

## Save slots and preferences

```python
game.saves.save('slot1', {'score': 3})
data = game.saves.load('slot1', default={'score': 0})
print(data['score'])
```

Saves use named JSON slots. The engine writes them atomically. Use `game.settings` for settings, `game.settings.save()` to write immediately and `game.saves.list_slots()` to inspect progress slots. Choose a different data location with `[storage].directory` in the project. With `[preferences].persist = true`, the game remembers user language, input overrides and audio levels. The game owns any migration between its save formats.

If the preference file is invalid, the game starts with default settings and logs a warning. Before saving new settings, it copies the original file to `settings-invalid-*.json.bak` in the save directory.

## Layers, scaling and transitions

`CanvasGroup` composites its members onto one surface so tint and opacity affect the group together. `AmbientLight` changes a canvas's ambient color and `DayNightCycle` animates it. Assign an effect with `Canvas.material`. [Graphics guide](graphics.md)

The logical `size` is separate from the physical `window_size`. `fit` preserves the aspect ratio, `integer` uses whole-number scales when possible and `stretch` fills the window. Use `window_to_screen` for input in a HUD or `window_to_world` to pick a world point. Points in the bars can return `None`. The inverse conversions are `screen_to_window` and `world_to_window`.

For pixel art, combine `game.world.pixel_snap = True` with integer scaling. This aligns an unrotated view and draw origins to the logical pixel grid and keeps compatible sprites batched. Physics and camera tracking retain fractional coordinates.

`game.transition(build, old_scope=scope, preload=[...])` fades the scene, loads assets, builds a replacement scope and fades in. The callback receives the new scope. Assets in `preload` follow that scope's lifetime. `prepare=` runs additional data preparation in the background and passes its result to the builder. Inspect `progress`, `finished` and `failed`. A failed setup leaves the old scope open. Call `transition.destroy()` before the replacement to cancel.

## Tasks, time and focus

```python
async def intro():
    await game.wait(0.5)
    await game.wait_signal(start_button.pressed)
    print('Start')

level.spawn(intro())
```

`game.spawn(...)` runs a task for the game. `scope.spawn(...)` cancels it when the level closes. Use `wait(..., unscaled=True)` for real time. `game.time_scale = 0.5` slows the world while the HUD remains responsive. Use `suspending` to save when the game leaves the foreground and `resumed` on return. Android suspends by default. On desktop set `[window].suspend_on_focus_loss = true`.

## Debugging and performance

Enable `[debug].enabled = true` and press F3. The overlay displays frame time, draw calls, tile chunks, collisions, camera bounds and timing for render, update, navigation, events, physics and presentation. Change the shortcut with `[debug].key`. F4 opens the console while the overlay is visible. Register commands with `game.debug.console.register(name, callback)`.

Shift+F3 saves up to 600 completed frames to `game.saves.root / 'profiles'`. `game.debug.save_profile()` returns that file's path. Start with `slowest_frame`. Draw calls include game-managed render targets and exclude the overlay itself. Use `create_render_texture()` to measure your own targets. Sprite batching reduces compatible draw calls. `ScreenNotifier` emits enter and exit signals and can control processing while an object is off-screen. [API reference](api-reference.md#debugoverlay)
