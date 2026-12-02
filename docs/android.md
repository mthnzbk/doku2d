# Android builds

[TR](androidtr.md) · [Documentation](index.md)

The template lists the native libraries and notices shipped with a build.
[Third-party components](../doku2d/android/template/THIRD_PARTY.md)

**How do I try my game on a phone?** Start with a debug APK. Gradle creates and uses a debug key automatically. [Step-by-step Android lesson](tutorials/en/tutorial11.md)

`doku2d build android` builds an ARM64 test APK from the project folder. Use `doku2d build android --abi x86_64` for an x86-64 emulator. The default output is `dist/android/`. `--project` accepts a game directory or its `doku2d.toml` file. Change `[build].directory` to choose a different build directory.

## Build hosts

- **Windows** uses Ubuntu 24.04 in WSL2. The game can stay on the Windows drive. The script recognizes an existing `KoraAndroidBuild` distribution. Set `DOKU2D_ANDROID_WSL_DISTRO` to choose another.
- **Linux x86-64** and WSL Ubuntu require a C/C++ toolchain, Java 17 and the packages below.
- **macOS and ARM Linux** use Docker. Start Docker before building. The build runs in a Linux x86-64 environment and caches its toolchain in a volume.

```bash
sudo apt install build-essential ca-certificates cmake curl git libbz2-dev \
    libffi-dev liblzma-dev libreadline-dev libsqlite3-dev libssl-dev ninja-build \
    openjdk-17-jdk-headless pkg-config python3 python3-venv unzip xz-utils zlib1g-dev
```

The build script runs on Python 3.11 and newer. From a source checkout, you can also run `python doku2d/android/build_android.py --project PROJECT`. The first build fetches the SDK, NDK, Gradle and engine dependencies. Use an interactive terminal to accept the SDK license. The debug template targets API 35 and the APK can be installed for testing on Android 7.0 or newer.

## Project files

Android settings are optional. The builder stages the entry point, assets, configured translation catalogs and theme automatically. Add other project-relative files and directories with `include`.

```toml
[android]
application_id = "org.example.game"
orientation = "landscape"
version_code = 1
version_name = "0.1.0"
include = ["maps", "data/quests.json"]
```

The first build creates two editable project files. Later builds read the current files and keep your edits.

- `android/AndroidManifest.xml` holds Android permissions, app attributes and intent filters. Uncomment the included Internet permission if the game needs network access.
- `android/res/values/strings.xml` holds Android's strings. For a localized app label, enable the manifest's `app_name` example and add a file such as `android/res/values-tr/strings.xml`. The build includes other valid resources under `android/res/`. Place the launcher PNG at `android/res/mipmap-xxhdpi/ic_launcher.png` to override it.

Gradle merges the project manifest with the engine defaults. Use `tools:replace` if the merge requires permission to override an existing attribute. App identity and versions come from `doku2d.toml`.

## Release AAB

`doku2d build android release` uses the project manifest and resources and writes a signed ARM64 `.aab` under `dist/android/` by default. The release template targets Android 16 (API 36). Keep the same application ID and increase `version_code` for later store uploads.

```toml
[android]
application_id = "org.example.game"
version_code = 1
version_name = "1.0.0"

[android.signing]
keystore = "../keys/game-upload.p12"
key_alias = "game-upload"
```

Use an existing upload key or create the `../keys/` directory and generate the key once with the JDK's `keytool`.

```sh
keytool -genkeypair -keystore ../keys/game-upload.p12 -storetype PKCS12 -alias game-upload -keyalg RSA -keysize 2048 -validity 10000
doku2d build android release
```

The terminal prompts for the keystore password without echoing it. In automation set `DOKU2D_ANDROID_KEYSTORE_PASSWORD` and, if the key uses a separate password, `DOKU2D_ANDROID_KEY_PASSWORD`. Set `DOKU2D_ANDROID_KEYSTORE` and `DOKU2D_ANDROID_KEY_ALIAS` to supply the path and alias through the environment. Keep the upload key and a backup outside the project. [Android signing guide](https://developer.android.com/build/building-cmdline#sign_bundle)

## Install and run with ADB

`doku2d run android` detects the connected device's ABI, builds an APK, installs and opens it, and follows the game's logs. Ctrl+C stops following the logs and leaves the game open.

```sh
doku2d run android --project game
doku2d run android --project game --device emulator-5554
```

One authorized device is selected automatically. If several are connected, select one in the terminal or pass its serial with `--device`. Enable USB debugging and approve the computer on a physical phone. The command looks for ADB on PATH, in Android SDK paths and in supported local build caches. For a phone connected over USB to Windows, use Windows Android SDK Platform-Tools. On macOS, ADB runs on the host. [ADB setup](https://developer.android.com/tools/adb#Enabling)

Editable `LineEdit` and `TextEdit` open the Android keyboard when focused. Done emits `text_submitted` in `LineEdit`. Enter inserts a new line in `TextEdit`. A secret `LineEdit` requests the password keyboard. The view fits the remaining visible area while the keyboard is open. Anchored controls follow the system safe area by default. [GUI guide](gui.md) · [Protected assets](project.md#protected-assets)
