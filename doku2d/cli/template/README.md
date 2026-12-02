# __APP_ID__

[TR](READMEtr.md)

From the project directory, run with the Python environment that has Doku2D installed.

```sh
doku2d run
```

A/D/W/S or arrow keys move. Collect the lights. F5 saves, F9 loads.
The buttons do the same. The hour slider changes the day/night cycle.
The group opacity slider fades the entire HUD as one surface.

`main.py` starts the game. Project settings are in `doku2d.toml` and the
map and artwork are in `assets/`.
The project starts with the Doku2D icon. Replace `assets/icon.png` for the game
window and `assets/icon.ico` for the Windows executable, or change the
`[window]` and `[build]` icon paths in the project settings.
Progress uses `game.saves`; user settings use `game.settings`.
Save files live in your OS user-data directory, separately from the game files.
Set `directory = ".user-data"` in `[storage]` to keep saves in the project.

For a desktop build, install the `doku2d[build]` extra and a compatible C
compiler. `doku2d build` compiles with Nuitka and prints the executable path.
Distribute the whole `dist/<app_id>.dist` folder. On Android,
`doku2d build android` creates a test APK and `doku2d build android release`
creates an AAB signed with the developer's upload key.
