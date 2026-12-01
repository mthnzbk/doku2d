# Desktop builds and platform support

[TR](buildtr.md) · [Documentation](index.md)

**How do I give someone a game they can open?** Build on the desktop operating system they use, then share the entire `dist/<app_id>.dist` folder. Follow the [Windows lesson](tutorials/en/tutorial9.md) or [Linux lesson](tutorials/en/tutorial10.md) for the exact steps.

| Target | Run and package | Verification |
|---|---|---|
| Windows x64 | PyPI package and a native Nuitka `.exe` | Clean installation and desktop outputs are covered by the release workflow. Windows CI covers Python 3.11–3.13. |
| Linux x86-64 | PyPI package and a native Nuitka `.bin` | Ubuntu 24.04 CI tests wheel installation and desktop output. The starter also ran under WSLg. |
| macOS | Check the supported SFML wheels before installing the desktop package. The Android builder can run through Docker. | Desktop package and game startup still need verification. |
| Android | Build a debug APK for ARM64 or x86-64. Build a signed release AAB for distribution. | An x86-64 emulator ran an APK. Test on your own target devices before distribution. |
| iOS and web | No export target in the 1.0 CLI. | — |

[SFML wheel list](https://pypi.org/project/SFML/3.0.2.0/#files) · [Android build guide](android.md)

## From PyPI

Install the build extra in the same environment where you installed the engine. Run the second command in the folder that contains `doku2d.toml`.

```sh
python -m pip install "doku2d[build]>=1.0.0rc6,<2"
doku2d build
```

The command prints the executable path. Closing the game before rebuilding lets the builder replace an existing output on Windows. A build failure leaves the previous output in place.

For an encrypted asset pack, install `doku2d[build,protection]`, then use `doku2d build --protect-assets` or set `build.protect_assets = true` in the project. Linux also needs Python and OpenSSL development packages. [Asset protection](project.md#protected-assets)

For a Windows game that opens directly in its window, set `windows_console = false` in the `[build]` table of `doku2d.toml`. This applies to the compiled executable.

A rebuild preserves existing saves stored at the project's configured `[storage].directory` within the standalone folder.

## From a repository checkout

```sh
python -m pip install -e ".[build]"
```

The checkout has the examples and maintainer tools. Windows and WSL use separate virtual environments. Place a Linux build on the Linux filesystem, such as under `~/projects`. When Mesa or the GPU supplies no shader support, the starter can draw the core scene, ambient tint and group opacity. Custom shaders and dynamic lighting require shader support.

## Maintainer release checks

`python tools/release_check.py` builds a wheel and verifies installation and the starter in a fresh environment. `--wheel PATH` checks a wheel you already have. `--native` adds an independent desktop build and launch. `--tests` runs the engine suite from the installed wheel. Use `xvfb-run -a` on a Linux runner with no graphical session. On Windows, `--download-tools` allows Nuitka to download build tools in a noninteractive check.

Publish from a Git tag `v<version>` matching the project version in `pyproject.toml`. The workflow checks the Windows and Linux packages before publishing to PyPI. [Release workflow](../.github/workflows/python-publish.yml)
