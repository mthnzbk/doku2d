# Runtime, levels and resources

[TR](runtimetr.md) · [Documentation](index.md)

Put a level's objects in a scope so they leave together. Keep game-wide
objects outside the level scope.

```python
from doku2d import Entity, Game

game = Game()
level = game.create_scope()
actor = level.add(Entity('Actor'))
level.close()
assert actor.game is None
```

Run `python -m doku2d run --project examples/starter_project`. The time
slider controls the day/night tint and the other slider controls HUD
opacity. F5 or Save stores progress, and F9 or Load restores it.

## CanvasGroup

```python
from doku2d import CanvasGroup, Panel, Label

group = game.add(CanvasGroup(canvas=game.ui.canvas))
group.position = (24, 18)
panel = group.add(Panel())
panel.size = (400, 90)
label = group.add(Label(text="Merhaba"))
label.position = (16, 16)
group.opacity = .5
```

The engine composites the members on one transparent surface and applies
`opacity` and `color` once. Overlapping parts retain the opacity of a single
group. Members are ordinary game entities. The group registers them and
applies its position, rotation and scale to their local transforms. They
share a canvas, sort by their own `z_index` inside the group, and draw at
the group's `z_index` within the canvas.

`group.members` is a read-only tuple. `remove(member)` detaches a member
and retains local coordinates. `remove(member, free=True)` also removes
it from the game. The group removes its registered members on exit.
`visible=False` hides members and removes their GUI hit targets.
`opacity=0` still accepts input. `member_added(member)` and
`member_removed(member)` report membership changes.

Use a group for independent visuals. Adding a nested group, body, map,
light or audio entity raises an error. Popups use a separate UI pass.
The engine reuses the group surface until the window changes size.
Assign `group.material` for an effect on the composite.
[Graphics guide](graphics.md)

## AmbientLight and DayNightCycle

`AmbientLight` and the compatibility name `CanvasModulate` refer to the
same class. It tints the chosen canvas. An ambient tint on the default
world canvas leaves the screen canvas unchanged.

```python
from doku2d import AmbientLight, DayNightCycle

ambient = game.add(AmbientLight(color=(45, 55, 80)))
# A simple fade:
t = ambient.create_tween()
t.tween_property(ambient, "color", (255, 255, 255), 3)
```

`DayNightCycle` applies its own tint.

```python
cycle = game.add(DayNightCycle(day_length=180, time=8))
cycle.time = 23       # Hour, wrapped to 0–24.
cycle.day_length = 90 # Real seconds per in-game day.
cycle.pause()
cycle.resume()
```

The defaults cover night, dawn, day and dusk. Supply `colors` for custom
keyframes.

```python
cycle.colors = [(0, (25, 35, 65)), (6, (220, 160, 130)),
                (12, (255, 255, 255)), (18, (220, 145, 110)),
                (24, (25, 35, 65))]
```

Use unique hours, with identical colors at hours 0 and 24. The engine
interpolates linearly. `day` is the number of elapsed days, `speed_scale`
is a speed multiplier and `playing` reports whether time is advancing.
`phase` returns `night`, `dawn`, `day` or `dusk`. Signals are
`time_changed(hour)`, `day_changed(day)` and `phase_changed(phase)`.
`enabled=False` disables the tint. Pause the cycle to stop its clock.
Cycles pause with the game unless `process_mode="always"`.

Multiple ambient effects on a canvas multiply their colors. One
`DayNightCycle` supplies a complete day and night tint.

## Assets and background loading

Each game owns a `Resources` instance. `Resource` is a compatibility alias.

```python
game = Game(project_root=project_dir, asset_root="assets")
texture = game.resources.get_texture("res://hero.png")
font = game.resources.get_font("fonts/ui.ttf")
sound = game.resources.get_sound("click.wav")
world = game.add(game.resources.load_map("level.tmj", collisions=True))
```

Relative paths and `res://` resolve from `asset_root`. Absolute paths
also work. `resolve(path)` gives the resolved path. Textures, fonts and
sound buffers share their cache entries. Playback state and tile
cells belong to each instance. `get_map()` returns a copy of the
cached parser data. `load_map()` creates a fresh `TileMap`. Maps can
share atlas textures. Tiled resolves images relative to their map
or tileset. `read_bytes()` and `is_file()` work with folders and
protected packs.

Sprites attach their path-based textures to the cache on registration.

```python
sprite = Sprite("res://hero.png")
game.add(sprite)
```

Before registration a sprite's texture may be `None`. This also applies
to sprites assigned to physics bodies. Pass `resources=game.resources`
or a loaded `Texture` if you need frame or size checks earlier.
`TileSet` and `TileMap` accept resources as well. Use
`resources.load_map` or `TileMap.from_tiled(path, resources=game.resources)`
to resolve the map from the asset directory.

Particles and point lights share the cache for custom textures and also
accept native textures. The default Noto Sans UI font ships with the engine
under the OFL and loads through the same cache.

Use `get_text`, `get_json`, `preload(*paths)`, `unload(path)`, `clear()`
and `cache_info` to inspect or manage the cache. JSON and map results
are independent copies. Unloading a texture leaves existing references
usable and creates a fresh texture on the next load. The game clears
the cache at exit. Streamed music uses separate playback instances.

Prepare the next level's assets without blocking the frame loop.

```python
game.resources.preloads_per_frame = 2
loading = game.resources.preload_async("res://tiles.png", "res://level.tmj")
# In update(), use loading.progress to update your progress indicator.
# Assets are ready when loading.done is true and loading.errors is empty.
```

As `Game.update()` runs, inspect the request's `progress`, `done` and
`errors`. `preloads_per_frame` controls how many results are installed
per update. Texture decoding happens in the background and GPU upload
runs on the game thread. Concurrent requests share preparation.
`errors` maps absolute paths to failures or cancellation. When using
`Resources` by itself, call `update_preloads()` from the game thread.

## Save slots and settings

```python
game.saves.save("slot1", {"version": 1, "score": 12,
                          "position": list(player.position),
                          "hour": cycle.time, "day": cycle.day})
data = game.saves.load("slot1", default={"score": 0})
```

`SaveStore` stores JSON slots. It writes and flushes a temporary file,
calls fsync, then atomically replaces the destination in the same
directory. Invalid data leaves the previous save intact. Invalid JSON
raises `SaveError`. A missing file returns the supplied default. Use
`exists`, `list_slots` and `delete` to manage slots. Slot names allow
letters, numbers, underscores and hyphens. Save JSON data and handle
version migrations in the game.

```python
game.settings["music_volume"] = 65
game.settings["controls"] = {"jump": "space"}
game.settings.save()  # Game also saves on exit.
```

`Settings` is a mutable mapping and detects nested dictionary edits on
exit. Reading alone creates no file. Store settings in `settings.json`
and keep game progress in save slots. With `[preferences].persist = true`,
the game starts with defaults and logs a warning if settings are invalid.
Before saving new settings it copies the old file to
`settings-invalid-*.json.bak` in the save directory.

The default data directory uses the app ID. The base is LocalAppData
on Windows, Application Support on macOS, and XDG_DATA_HOME or
`~/.local/share` on Linux. Read the full path at `game.saves.root`.
Set `Game(save_dir=...)` or `[storage].directory` to choose a directory.
Relative paths resolve from the project root. The repo starter example
uses `.user-data` and newly generated projects use the OS directory.
Save files are excluded from distribution ZIPs.

## Level lifetime and logical resolution

`EntityScope` owns a level's entities and connections. Several scopes
can be open at once.

```python
level = game.create_scope()
level.add(tile_map)
level.add(player)
level.connect(player.defeated, on_defeat)
level.defer(start_wave)
# When leaving the level:
level.close()
```

When a scoped entity calls `game.add` during registration, update or event
handling, the new entity joins the scope. From outside, use `level.add`.
Closing cancels pending entities and scheduled work, disconnects
`level.connect` connections and removes registered members. Add shared
objects outside the scope or use `persistent=True`. A successful
`game.replace` closes outgoing scopes as well.

```python
game = Game(size=(320, 180), window_size=(960, 540), scale_mode="fit")
world_point = game.window_to_world(mouse_pixel)
if world_point is not None:
    tile = tile_map.world_to_map(world_point)
```

`size` is the logical draw size and `window_size` the physical window size.
`fit` preserves the aspect ratio with bars. `integer` uses whole multiples
when there is room and scales down proportionally in smaller windows.
`stretch` fills the window. Use `window_to_screen` for logical screen
coordinates and `window_to_world` for world coordinates with the camera
transform. Both return `None` over the bars. Inverse conversions are
`screen_to_window` and `world_to_window`. World conversions take an
optional canvas.

Tile maps cache visible geometry and update affected chunks when animation
frames change. An ambient-only canvas skips the light accumulation surface.

### Pixel snapping

```python
game.world.pixel_snap = True
game.scale_mode = 'integer'
```

Integer scaling enlarges logical pixels by whole multiples when there
is enough room. Pixel snapping aligns an unrotated camera and draw origins
to the logical pixel grid. Physics, collision and camera tracking keep
fractional positions. Compatible sprites can still batch. The HUD has its
own canvas setting.

### Scoped assets and tasks

Resources loaded by scoped entities belong to that scope. Register
ownership explicitly with `scope.preload(...)` or `scope.preload_async(...)`.
Cached entries are evicted when the last owner closes. Resources still used
by another scope or the whole game stay cached.

```python
scope.preload('res://ui/door.png')

async def open_door():
    await game.wait(0.5)
    args, kwargs = await game.wait_signal(button.pressed)
    door.open()

scope.spawn(open_door())
```

`game.spawn(...)` ties a task to the game and `scope.spawn(...)` to the
level. Closing a scope cancels its pending tasks. Tasks advance on the main
game loop. Asset preparation can run in `preload_async` workers.
`game.time_scale = 0.5` slows world physics, animation and `game.wait` while
screen-space UI continues at normal speed. Pass `unscaled=True` to wait in
real time. `game.wait_signal` lets a task resume after a signal fires.

### Suspending and resuming

Android suspends simulation and audio in the background. Enable this
on desktop with `Game(suspend_on_focus_loss=True)` or the project setting.

```toml
[window]
suspend_on_focus_loss = true
```

Use `game.suspending.connect(save_checkpoint)` for a checkpoint and
`game.resumed` for return. Held inputs are cleared and time spent in
the background is excluded from physics.

### Transitions with a loading screen

```python
def build_next(scope):
    scope.add(Player())

transition = game.transition(build_next, old_scope=current_scope,
                             preload=["res://next_level.tmj", "res://terrain.png"],
                             loading_text="Loading")
transition.finished.connect(on_level_ready)  # on_level_ready(new_scope)
transition.failed.connect(on_level_error)     # on_level_error(error)
```

The game fades out, preloads assets, builds a new scope and fades in.
Preloaded assets follow the new scope. `prepare=` can prepare extra data
in the background and pass it to `build_next(scope, prepared)`.
Read `progress` from 0 to 1 and connect to `finished` or `failed`.
If setup fails, the old scope remains open. Call `transition.destroy()`
before replacement to cancel.

## Debugging and performance

```python
from doku2d import Game, Key

game = Game(debug=True)                 # Toggle with F3.
game.debug.key = Key.F8                 # F3 is free for game input.
game.debug.show_collisions = False      # Optional view settings.
```

Debug mode is off by default. Once enabled, F3 displays FPS, frame
interval, entity count and drawn chunks, plus collision shapes, camera
bounds and chunk boundaries. Configure `show_stats`, `show_collisions`,
`show_camera` and `show_chunks`. F4 opens the console while the overlay
is visible. Register a command with `game.debug.console.register(name, callback)`.

Timings are in milliseconds for the last completed frame. The overlay
shows events, physics, update, region loading, drawing, A* and presentation.
`Present` includes time waiting for refresh or the FPS limiter. Region
loading and A* are subtracted from the timing of their calling section.
The number beside A* is the frame's route query count.

`Peak` is the longest interval among the last 120 measurements. Read
`game.debug.peak_frame_ms`, `game.debug.profile_ms` and
`game.debug.path_queries` from code. Set `game.debug.show_profile = False`
to stop collecting timings.

Shift+F3 saves up to 600 completed frames as JSON, roughly ten seconds
at 60 FPS. Hold Shift with your chosen debug key if you changed it.
Debug mode collects frames with the overlay hidden. The terminal prints
the file path. `game.debug.save_profile()` also returns it.

Find the file in `game.saves.root / 'profiles'` and start with
`slowest_frame`. Each frame contains the overall time, section timings,
draw calls and A* count. Total time runs from event processing to the end
of presentation in the same frame.

`Draw calls` includes commands to the window and engine-managed surfaces
and excludes the overlay's own drawing. Read `game.debug.draw_calls` or
use `game.create_render_texture()` for measured custom targets.
The renderer batches consecutive compatible `Sprite` and `AnimatedSprite`
draws with the same texture in one canvas or group. It updates vertices
when a frame, region or position changes. Each particle emitter also
draws its particles with one call. Custom shaders draw separately.
Disable batching with `sprite.batchable = False` or `game.batching = False`
for comparison. [Debug overlay reference](api-reference.md#debugoverlay)

## Sprite atlases and off-screen culling

```python
from doku2d import AnimatedSprite, Sprite, SpriteAtlas

atlas = game.resources.load_atlas('res://art/world.json')
coin = game.add(Sprite(atlas['coin']))
hero = game.add(AnimatedSprite())
hero.add_animation('idle', [atlas['idle_0'], atlas['idle_1']], fps=6)
hero.play('idle')
play_button.icon = atlas['play_icon']
```

A simple atlas JSON file uses this structure.

```json
{"image":"world.png", "frames":{"coin":[0,0,16,16], "play_icon":[16,0,24,24]}}
```

The image path resolves from the JSON file. Aseprite and TexturePacker
exports can use untrimmed, unrotated frames. To assemble textures directly
use `SpriteAtlas.pack({'coin': 'res://coin.png', 'icon': 'res://icon.png'}, resources=game.resources)`.
Animation frames accept atlas regions or sheet indices. UI icons can
share textures while controls retain their draw order and clipping.

The engine culls off-screen sprite and particle draws by default. It
accounts for partial visibility, camera rotation and group transforms.
Particle simulation continues off-screen. A material that moves a draw
with a custom shader opts out of culling. For comparison use
`game.culling = False` or `sprite.cullable = False`.

## Screen entry and exit

```python
from doku2d import ScreenNotifier

watcher = game.add(ScreenNotifier(enemy, rect=(-16, -24, 32, 48), margin=64,
                                   auto_process=True))
watcher.screen_entered.connect(wake_up)
watcher.screen_exited.connect(sleep)
```

The rectangle is in the target's local space. `margin` expands each edge
so a target can wake up before it crosses the screen boundary. Without
a target, the notifier uses its own position, transform and canvas.
With a target, it inherits the target's canvas unless you supply one.

`on_screen` reflects the latest game step. Signals fire when it changes.
`auto_process` is off by default. When enabled, the target's update,
animation and NPC route following pause off-screen. Its collision body
stays in the physics world. The target keeps its own `process_mode`.
Removing the notifier lifts the restriction. When several automatic
notifiers target the same entity, each must report visibility for it
to process.

### Override the built-in debug key

Set `game.debug.key = None` to disable the built-in binding, then call
`game.debug.toggle()` from your own event handler. Toggling requires debug
mode to be enabled. You can configure it in the project file.

```toml
[debug]
enabled = true
key = "F8"  # Defaults to F3. Set to false to disable the built-in shortcut.
```

## Player preferences

```python
from doku2d import Game, JoyButton, Key

game = Game(persist_preferences=True)
game.input.bind('interact', Key.E)                       # Game default.
game.input.set_bindings('interact', Key.F, JoyButton(2)) # Player override.
game.input.joy_deadzone = 0.25
game.audio['Music'].volume = 60
game.audio['SFX'].muted = True
```

`get_bindings(action)` returns the active bindings for display. Use
`set_bindings(action)` to clear them. Player overrides survive restarts
even if the game registers defaults with `bind`. A `JoyAxis` with its own
`deadzone` takes that value over the global setting. Custom audio bus
levels apply when `add_bus` is called with the same name again.

Preferences save on normal exit with other `game.settings` values.
Call `game.settings.save()` from an Apply button to save immediately.
Projects loaded with `Game.from_project()` can opt in through TOML.

```toml
[preferences]
persist = true
```

### Rebinding in a settings menu

```python
def change_jump():
    status.text = 'Press a new key or gamepad button'
    game.input.capture_binding('jump', update_jump_label)

def update_jump_label(binding):
    status.text = 'Cancelled' if binding is None else 'Jump binding changed'

change_button.pressed.connect(change_jump)
```

`capture_binding()` listens for the next keyboard key, gamepad button
or axis crossing a threshold for an existing action. The default
axis threshold is `0.65`. Capturing replaces bindings unless you pass
`append=True`. A gamepad binding can be used from another controller.

Escape, `cancel_binding_capture()` or loss of focus cancels the request.
The callback receives the binding on success or `None` on cancellation.
Pass `cancel_key=None` to bind Escape itself. Only one action can be
captured at a time. Read it with `binding_capture_action`.

A captured press is consumed before the game, text entry or F3 handles it.
Release it and press again to use the new binding. With
`persist_preferences=True` the binding joins the other saved preferences.
