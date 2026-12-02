# Project configuration and tools

[TR](projecttr.md) · [Documentation](index.md)

Open `doku2d.toml` in your game directory to change its name or window
size. To create a project from PyPI:

```sh
python -m pip install "doku2d>=1.0.0rc6,<2"
doku2d create oyun
cd oyun
doku2d run
```

For engine development, install from the repository with
`python -m pip install -e .` or `python -m pip install -e ".[build]"`
for desktop build tooling. The repository launchers are
`./Scripts/doku2d --help` and `./Scripts/doku2d.cmd` on Windows.
From the Scripts directory use `./doku2d`. They use the repo `.venv`
when present. After installing the package, use `doku2d`.

`create` writes to a new or empty directory. The starter includes
`main.py`, an editable Tiled map and sprite in `assets/`,
`doku2d.toml`, `pyproject.toml` and a README. Move with WASD or the
arrows and collect lights to increase the score. F5 and F9, or the Save
and Load buttons, store and restore progress in `slot1`. The time
slider controls `DayNightCycle` and the opacity slider fades a
`CanvasGroup` HUD. The starter writes the current hour to `Settings`
on exit, independently of progress.

## Build a sprite atlas from PNGs

```sh
./Scripts/doku2d atlas examples/assets/portraits --output build/portraits.json
```

The command writes a JSON file and PNG with the same base name. Entry
names are relative file paths with their extensions removed.
`SpriteAtlas.from_file(path)["keeper"]` returns a region of the shared
texture. The gallery's input, audio and tools screen also builds an atlas.

## Settings

The generated TOML files include comments explaining their keys. Enable
optional sections by removing `#` from the header and desired keys.
`pyproject.toml` holds Python metadata and dependencies.

| Table | Typical changes |
| --- | --- |
| `game` | Display name, app ID and Python entry file |
| `window` | Logical and opening sizes, scaling, icon, FPS and focus suspension |
| `assets`, `build` | Asset and output folders, executable icon and protection |
| `storage`, `preferences` | Save directory and persistence of player settings |
| `ui`, `localization`, `localization.catalogs` | Theme, language and catalogs |
| `debug` | Enable the overlay and choose its key |
| `android`, `android.signing` | Package ID, versions, extras and upload key |

```toml
[game]
name = "Benim Oyunum"
app_id = "benim-oyunum"
entry = "main.py"

[window]
width = 960
height = 640
initial_width = 1200
initial_height = 800
icon = "assets/icon.png"
scale_mode = "fit"
fps_limit = 60
vsync = false
physics_fps = 60
physics_interpolation = false

[assets]
directory = "assets"

[ui]
theme = "assets/theme.toml"  # Optional

[build]
directory = "dist"
icon = "assets/icon.ico"
```

`doku2d create` includes the Doku2D icon in both formats. `window.icon`
selects the PNG for the window and default Android launcher.
`build.icon` selects the ICO embedded in the Windows executable.
Replace the files or change the paths to use your own icons. `Game()`
uses the Doku2D icon by default.

`Game.from_project(Path(__file__).with_name("doku2d.toml"))` loads the
same settings regardless of the working directory. `--project` accepts
a directory or a TOML file. Directory lookup can still read legacy
`project_settings.toml`. Newly generated projects use `doku2d.toml`.

`vsync = true` syncs presentation to the display and takes over from
the software `fps_limit`. Changing `game.vsync` to false restores the
configured cap. `physics_fps` separately controls the fixed physics rate.

Save data defaults to the OS user data directory. To store it locally:

```toml
[storage]
directory = ".user-data"
```

Entry, asset, build and storage paths in TOML must stay inside the
project. Asset and build directories cannot nest. `res://` refers to
the asset root. To select an absolute save location at runtime, pass
`save_dir` to `Game`.

## Run

`doku2d run` starts the entry file in a new process, with the same Python
and the project directory as its working directory. It retains the
engine import path and returns the game's exit code. The starter supports
`python -m doku2d run --frames 2`. To use `--frames` in your own game,
handle it in your entry script.

## Build

```sh
doku2d build
```

Use `python -m doku2d build` if running the engine from source without a
CLI entry point. Nuitka compiles the game for the host operating system
and includes settings, assets and engine data. On Windows the executable
is `dist/<app_id>.dist/<app_id>.exe`. Distribute the whole `.dist`
directory. A failed rebuild leaves the previous build in place. Nuitka
can ask to download tools on the first run. It needs a compatible C compiler.
[Desktop builds](build.md) · [Nuitka requirements](https://nuitka.net/user-documentation/user-manual.html)

Use `doku2d build android` for a test APK or `doku2d build android release`
for a signed AAB. [Android guide](android.md)

## Protected assets

`--protect-assets` packages the asset directory as `<app_id>.dpk`.
For example, Kavakyeli produces `kavakyeli.dpk`. The build compresses
each asset and encrypts it with an individual authenticated AES-GCM
key. Asset names are kept in an encrypted index and the game-specific
pack key is compiled into a native reader.

For every build, set `protect_assets = true` in `[build]`. This covers
desktop builds and Android build and run commands. The default is false.

```sh
python -m pip install -e ".[build,protection]"
doku2d build --protect-assets
doku2d build android --protect-assets
doku2d build android release --protect-assets
doku2d run android --protect-assets
```

Protected desktop builds are supported on Windows and Linux. Windows
uses the compiler installed with the `protection` extra. Linux needs
a C compiler, Python development headers and OpenSSL development files.
Android uses its installed NDK.

Keep using `res://`. Route custom reads through
`game.resources.read_bytes(path)` or `game.resources.get_text(path)`.
For direct `TiledParser.parse` calls, pass `resources=game.resources`.
Long protected music files load into memory when opened. Windows and
Android also store launcher icons separately in their own formats.
Someone who inspects the native reader or running offline game can
recover the key or decoded assets.
