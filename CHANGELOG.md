# Changelog

[TR](CHANGELOGtr.md)

## 1.0.0

- Matched the English and Turkish engine guides, including dialogue flow, runtime diagnostics, streaming maps, and module examples.
- Aligned starter instructions, the documentation checklist and API descriptions across both languages.
- Published the first stable Doku2D release.

## 1.0.0rc6

- Added `build.windows_console` for Windows GUI executables. Reduced debug overlay work for off-screen shapes and updated only animated cells when a packed tile atlas advances.
- Preserved project-local save directories when rebuilding a standalone application.
- Aligned unrotated pixel-snapped canvases and integer-scaled output to the pixel grid while keeping compatible sprites batched. Synchronized animated tiles across streamed map regions and limited area-overlap searches to selected collision layers.
- Fixed level transition cancellation and released preloaded assets with the incoming scope. Cancelling a transition during its builder leaves the old scope and camera active.
- Started with default preferences when `settings.json` is invalid and backed up the original file before saving new preferences. A save slot removed during loading now returns the supplied default.
- Kept Android device discovery usable when another ADB installation or optional WSL lookup fails.
- Fixed same-frame cancellation of entity and service additions, discarded queued objects after a failed replacement and deferred reconnected signal listeners to the next emission.
- Documented the generated `doku2d.toml` and `pyproject.toml` settings with inline comments. Optional settings are available as commented examples.
- Added a clickable class index, inherited-member links and Android build and run functions to the API reference.
- Split the root README and module guides into English and Turkish. Moved public documentation to `docs/`.
- Replaced the old tutorial series with 11 paired lessons using one game and shared Python checkpoints. The final lessons cover Windows, Linux, Android APKs and signed AABs.
- Generate both API references from the same inventory and check their freshness and local documentation links in CI.
- Removed stale prototype guidance and documented `EntityScope`, `Path2D` and `ShaderMaterial` as current APIs.
- Added a Turkish starter README. Removed redundant `.gitkeep` files and copy exceptions for obsolete template files.
- Verified the course with a clean RC4 installation, standalone Windows and Linux executables, an Android emulator APK and a signed Android AAB.

## 1.0.0rc4

- Froze the 1.0 feature set and limited changes before stable to fixes, compatibility, verification and documentation.
- Added signed Android AAB builds and optional per-asset encryption in desktop and Android `.dpk` packages. CI checks for loose assets and temporary key files.
- Added F3 frame history, game tasks, scoped resource caching and independent world time. Cleared held input during desktop and Android suspend and resume.
- Added touch gestures, Android gesture-safe edges, binding icons and vibration on supporting hardware.
- Added regional TileMap collision updates, isometric maps, Tiled object factories, layered navigation, line of sight, fog, physics materials and constraints.
- Added curved paths, drawing masks, reflections, decals, pixel alignment and patterned edges in nine-slice frames.
- Added sound variants, reverb zones, occlusion, voice priority, loop ranges and crossfades.

## 1.0.0rc3

- Added ARM64 and x86-64 debug APK builds. Build hosts use WSL2 on Windows, native tools on x86-64 Linux or Docker on macOS.
- Generated editable Android manifest and resource overrides. Later builds reuse project changes.
- Added `doku2d run android` to select a device, install the APK, launch the game and follow logs.
- Connected `LineEdit` and `TextEdit` to the Android keyboard and resized game content around it.
- Added default Doku2D project icons and support for project window and Windows executable icons.

## 1.0.0rc2

- Added dialogue files with conditional and timed choices, player input, shared conversations, checkpoints and history. Dialogue supports translation, portraits, voices, text effects and speech bubbles.
- Added a dialogue preview with a clickable branch map, automatic refresh and source-linked flow, asset and translation warnings.
- Added Tree, GUI drag and drop, input contexts, binding capture, controller hints, audio ducking and the developer console.
- Added background loading, level transitions, Canvas Y-sorting, physics interpolation, directional animation and frame markers.
- Added streamed maps, navigation across regions, shape casts, jump assists and gallery screens.
- Added the `Scripts/doku2d` launcher and `doku2d atlas` to pack PNGs into atlases.
- Enabled basic starter drawing, ambient tint and CanvasGroup opacity on Windows graphics environments without shader support.

## 1.0.0rc1

- Added the game loop, `Entity`, `Canvas`, scopes, signals, action bindings, save slots and settings.
- Added Tiled imports, TileMap layers, animated autotiling, grid routes and NPC path following.
- Added Pymunk-based physics, character motion, one-way platforms, areas and ray queries.
- Added sprite and atlas animation, batching, culling, visibility signals, lights, particles, materials, groups and ambient tints.
- Added resizable GUI, themes, localization, text and list controls, camera, positional sound and F3 debugging.
- Added `doku2d create`, `run` and desktop `build`, and fixed the starter's scope cleanup on load.
- Added a ten-step tutorial, an API reference and release verification for wheel installation and desktop executables.

[Platform support](docs/build.md) · [1.x compatibility](docs/api.md)
