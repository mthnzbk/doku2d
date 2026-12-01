# 10. Build a Linux application

[TR](../tr/tutorialtr10.md) · [Lesson index](index.md) · [Previous](tutorial9.md) · [Next](tutorial11.md)

**Goal.** Produce a Linux x86-64 executable from an Ubuntu 24.04 desktop or WSLg.

1. Copy the game's `main.py`, `doku2d.toml` and `assets/` to a location such as `~/projects/grove`. If you use WSLg, work in the Linux filesystem. Create a Linux virtual environment for the build.
2. In Ubuntu, install the build and graphics libraries.

```sh
sudo apt update
sudo apt install python3-venv python3-dev build-essential patchelf \
  libxrender1 libxrandr2 libxcursor1 libxi6 libudev1 libgl1-mesa-dri libglx-mesa0 libopengl0
```

3. Run from the copied Linux project.

```sh
cd ~/projects/grove
python3 -m venv .venv
source .venv/bin/activate
python -m pip install "doku2d[build]>=1.0.0rc5,<2"
doku2d run --frames 3
doku2d build
./dist/grove.dist/grove.bin --frames 3
```

4. Share the whole `dist/grove.dist` folder. Open `grove.bin` from a copy outside the source directory. Test on the Linux distribution and architecture you intend to support. The target system supplies its graphics libraries.

**Check.** The `.bin` opens and can read the map. A display error usually means there is no graphical session. Use a Linux desktop or WSLg to play. On a headless test machine with `xvfb` and `xauth`, run `xvfb-run -a ./dist/grove.dist/grove.bin --frames 3`. For an encrypted build, install `libssl-dev`, include the `protection` extra and pass `--protect-assets`. [Desktop documentation](../../build.md)

If WSLg returns `BadMatch` when opening the window, check that the Ubuntu Mesa packages are up to date together. To test software rendering in the active graphical session, run `LIBGL_ALWAYS_SOFTWARE=1 ./dist/grove.dist/grove.bin --frames 3`.
