# 1. Install and start a project

[TR](../tr/tutorialtr1.md) · [Lesson index](index.md) · [Next](tutorial2.md)

**Goal.** Open the starter and find the files you will edit.

1. Use Python 3.11 or newer. Open a terminal in the parent directory where you want the new game folder. Create and activate a virtual environment.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

On Linux, use `python3 -m venv .venv` and `source .venv/bin/activate`. If needed, install the libraries from the [Linux build lesson](tutorial10.md).
If you use Python 3.11 or 3.12 on Windows, replace `-3.13` with that version.

2. Install the engine from PyPI and open the starter.

```sh
python -m pip install "doku2d>=1.0.0rc4,<2"
doku2d create grove
cd grove
doku2d run
```

3. Move with WASD or the arrow keys. Close the window. Open `main.py` for code, `doku2d.toml` for project settings and `assets/` for graphics and maps. Keep the terminal in `grove/` for the rest of the series.

**Check.** The starter opened and you could move. Keep the generated asset files for lesson 4. If the terminal cannot find `doku2d`, use `python -m doku2d` in the active environment.
