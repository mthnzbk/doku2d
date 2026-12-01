# Project configuration and tools

[TR](projecttr.md) · [Documentation](index.md)

**Where do I change my game's name or window size?** Open `doku2d.toml` in the game directory. The generated file includes a short comment next to each option. To enable a commented section, remove the `#` from its header and the settings you need. `pyproject.toml` holds Python package metadata and dependencies.

```sh
doku2d create grove
cd grove
doku2d run
```

The command creates a starter with `main.py` and an `assets/` directory. Use a new or empty target directory.

| Table | Typical changes |
|---|---|
| `game` | Display name, package identifier and Python entry file |
| `window` | Logical width and height, opening size, scale mode, icon, FPS and focus suspension |
| `assets`, `build` | Asset directory, output directory, Windows executable icon and asset encryption |
| `storage`, `preferences` | Save directory and optional persistence for user settings |
| `ui`, `localization`, `localization.catalogs` | Theme, language and translation catalogs |
| `debug` | Enable the debug overlay and choose its key |
| `android`, `android.signing` | Application identifier, versions, extras and upload key |

`Game.from_project(Path(__file__).with_name('doku2d.toml'))` loads the game next to its entry file. `--project` accepts a project directory or the TOML file. The asset and output folders must be separate project subdirectories. `res://` paths are relative to the asset folder. `window.icon` selects a PNG for the window and default Android launcher. `build.icon` selects an ICO for the Windows executable.

`vsync = true` synchronizes presentation to the display and takes over from the software FPS cap. `physics_fps` controls the fixed physics rate separately. The default save folder uses the operating system's user data location. Set `[storage]` and `directory = ".user-data"` to keep tutorial saves in the project.

## Run, build and atlas

- `doku2d run` starts the configured entry point with the project as its working directory. `--frames 3` is a short desktop smoke run when the entry script supports it.
- `doku2d build` prints the standalone desktop executable path. Share the entire `.dist` directory. [Desktop instructions](build.md)
- `doku2d build android` creates a test APK. Use `build android release` for a signed AAB. [Android instructions](android.md)
- `doku2d atlas portraits --output assets/portraits.json` builds an atlas image and JSON from PNG files. Look up an entry such as `SpriteAtlas.from_file(path)['keeper']`. Atlas names come from the relative file paths without extensions.

## Protected assets

Install the `protection` extra on the machine that builds the game. Use `--protect-assets` or enable this permanently in the project:

```toml
[build]
protect_assets = true
```

The name of the `.dpk` follows `game.app_id`. Each asset has its own authenticated encryption key and is opened in memory. The pack key is built into the native reader. The game keeps using `res://`. Route custom reads through `game.resources.read_bytes(path)` or `game.resources.get_text(path)`. For direct Tiled imports pass `resources=game.resources`. A protected file can still be recovered by someone inspecting the reader or running game. The operating system's launcher icon is also stored separately when needed.

Windows uses the compiler installed with the protection extra. Linux needs a C compiler, Python headers and OpenSSL development files. Android uses its NDK. Long protected music files are held in memory when opened. [Desktop builds](build.md) · [Android builds](android.md)
