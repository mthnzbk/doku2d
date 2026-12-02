# 9. Build a Windows application

[TR](../tr/tutorialtr9.md) · [Lesson index](index.md) · [Previous](tutorial8.md) · [Next](tutorial10.md)

**Goal.** Create a Windows x64 executable and open it outside your source folder.

1. Use Windows PowerShell and the same Windows virtual environment as the starter. Enter `grove/`, where `doku2d.toml` is. Confirm the game's opening run.

```powershell
python -m pip install "doku2d[build]>=1.0.0rc6,<2"
doku2d run --frames 3
doku2d build
```

2. The first build can ask to download a compiler or helper tool. Reply in the terminal. If it stops with a compiler error, follow the reported Nuitka error before retrying. `build.icon` uses the game's `assets/icon.ico` for the executable.

3. The command prints the path. With `app_id = "grove"`, try the build in PowerShell:

```powershell
& .\dist\grove.dist\grove.exe --frames 3
```

4. Copy or zip the entire `dist/grove.dist` folder. Extract it somewhere away from the source and open `grove.exe`. Confirm the map, the collect sound and a save and load.

To open the compiled game without a console window, put `windows_console = false`
in the existing `[build]` table of `doku2d.toml`, then rebuild.

**Check.** The executable opens without your Python virtual environment. If you see a missing file after copying it, check that the DLLs and asset folders traveled with the executable. For encryption, install the `protection` extra and use `--protect-assets`. [Desktop documentation](../../build.md) · [Nuitka compiler requirements](https://nuitka.net/user-documentation/user-manual.html)
