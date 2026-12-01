# Android builds

[TR](androidtr.md) · [Documentation](index.md)

**How do I try my game on a phone?** Start with a debug APK. Doku2D and Gradle create and use a debug key automatically. [Step-by-step lesson](tutorials/en/tutorial11.md)

```sh
doku2d build android
doku2d build android --abi x86_64
```

Run from the project folder. The first command targets ARM64. The second targets an x86-64 emulator. Output goes to `dist/android/` unless you change `build.directory`. `--project` can also point to the game folder or its `doku2d.toml`.

## Build hosts

- **Windows:** WSL2 with Ubuntu 24.04. A custom distro can be selected with `DOKU2D_ANDROID_WSL_DISTRO`. The game may stay on the Windows drive.
- **Linux x86-64:** Native build with Java 17 and the Linux packages shown in the Android lesson.
- **macOS or ARM Linux:** Start Docker. The build uses a Linux x86-64 environment inside Docker and caches the toolchain in a volume.

The first build downloads the SDK, NDK, Gradle and engine sources. Accept the SDK license in an interactive terminal. The standalone Python entry point in a checkout is `python doku2d/android/build_android.py --project PROJECT`.

## Project files

Set `application_id`, `orientation`, `version_code`, `version_name` and `include` in `[android]`. `include` contains extra project-relative files or folders. The entry point, assets, translation catalogs and configured theme are staged automatically. Debug builds target API 35 and release builds target API 36 in this engine version. The engine's Android template supports Android 7.0 or later.

The first build creates `android/AndroidManifest.xml` and `android/res/values/strings.xml` in the game. Edit those files. Gradle merges them with the engine defaults on subsequent builds. For localized Android app text, add a directory such as `android/res/values-tr/`. For a launcher icon override, use `android/res/mipmap-xxhdpi/ic_launcher.png`. The manifest merge can require `tools:replace` to override an existing attribute.

## Release AAB

Use an existing upload key or create it once with the JDK's `keytool`. Keep the file and a backup outside the game folder.

```toml
[android.signing]
keystore = "../keys/grove-upload.p12"
key_alias = "grove-upload"
```

`doku2d build android release` signs the resulting AAB. The terminal prompts for the password. For automation, use `DOKU2D_ANDROID_KEYSTORE_PASSWORD` and optionally `DOKU2D_ANDROID_KEY_PASSWORD` when the key has a separate password. `DOKU2D_ANDROID_KEYSTORE` and `DOKU2D_ANDROID_KEY_ALIAS` can supply the path and alias. Increase `version_code` for a subsequent release. [Android signing](https://developer.android.com/build/building-cmdline#sign_bundle)

## Install and run with ADB

Enable USB debugging, authorize the computer on the phone, or start an emulator. Run `doku2d run android`. It detects the ABI, builds and installs the APK, then opens the game and follows its logs. Use `--device SERIAL` if needed. Ctrl+C stops the log view. For a USB phone connected to Windows, use Windows Android SDK Platform-Tools. [ADB setup](https://developer.android.com/tools/adb#Enabling)

Editable `LineEdit` and `TextEdit` use the Android keyboard. `LineEdit` emits `text_submitted` when the keyboard's Done button is pressed. In `TextEdit`, Enter adds a new line. The visible drawing area adjusts while the keyboard is open. Anchored controls use the safe area by default. [GUI guide](gui.md) · [Protected assets](project.md#protected-assets)
