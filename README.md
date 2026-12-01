# Doku2D

Doku2D is a Python engine for 2D games. Register game objects with `Game`, manage level lifetime with `EntityScope` and group drawing with `Canvas`.

## Install

```sh
python -m pip install "doku2d>=1.0.0rc5,<2"
doku2d create my-game
cd my-game
doku2d run
```

Use Python 3.11 or later. Move with WASD or the arrow keys. F5 saves and F9 loads.

## Example projects

Download or clone the repository and run these commands from its root.

| Command | What it shows |
|---|---|
| `python -m examples.gallery` | The demo gallery and two UI themes |
| `doku2d run --project examples/starter_project` | A starter game with Tiled, day and night, and saved progress |
| `python -m examples.platform_demo` | Platform physics and animated autotiling |
| `python -m examples.world_demo` | Tiled maps, a camera and positional audio |

## Documentation

[EN](docs/index.md) · [TR](docs/indextr.md)
