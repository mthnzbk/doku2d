# starter-project

[TR](READMEtr.md)

From the repository root, run with the Python environment that has Doku2D installed.

```sh
doku2d run --project examples/starter_project
```

A/D/W/S or arrow keys move. Collect the lights. F5 saves, F9 loads.
The buttons do the same. The hour slider changes the day/night cycle.
The group opacity slider fades the entire HUD as one surface.

Project settings are in `doku2d.toml`. Assets are in `assets/`.
Progress uses `game.saves`; user settings use `game.settings`.
This checked-in example keeps saves in `.user-data` through its
`[storage]` setting. New projects default to the OS user data directory.

Install the `doku2d[build]` extra and a compatible C compiler, then run
`doku2d build --project examples/starter_project`. Nuitka prints the executable
path. Share the whole `dist/<app_id>.dist` folder.
[Build guide](../../docs/build.md)
