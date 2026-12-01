# 11. Build an Android APK and AAB

[TR](../tr/tutorialtr11.md) · [Lesson index](index.md) · [Previous](tutorial10.md)

**Goal.** Install a test APK, play with touch controls, then create a signed AAB.

## 1. Prepare the build host

- **Windows:** Install WSL2 and Ubuntu 24.04. From an administrator PowerShell run `wsl --install -d Ubuntu-24.04` if needed. Open Ubuntu, finish its first setup and run the Linux package commands below there. Check that Ubuntu shows version 2 in `wsl -l -v`. Run the Doku2D build itself in Windows PowerShell, in the game directory. If you have several WSL distributions, set `$env:DOKU2D_ANDROID_WSL_DISTRO = 'Ubuntu-24.04'` in that PowerShell session to select the one you prepared. [WSL setup](https://learn.microsoft.com/en-us/windows/wsl/install)
- **Linux x86-64:** Run the package commands in your Linux terminal. Use the Linux Python environment.
- **macOS or ARM Linux:** Start Docker and follow the [build host notes](../../android.md#build-hosts). Use the host's ADB to connect to devices.

On Ubuntu or the Ubuntu WSL distribution, run:

```sh
sudo apt update
sudo apt install build-essential ca-certificates cmake curl git libbz2-dev \
  libffi-dev liblzma-dev libreadline-dev libsqlite3-dev libssl-dev ninja-build \
  openjdk-17-jdk-headless pkg-config python3 python3-venv unzip xz-utils zlib1g-dev
```

## 2. Build and play the APK

From `grove/`, with Doku2D installed, run:

```sh
doku2d build android
```

This builds for ARM64 and writes a debug APK under `dist/android/`. The debug key is created automatically. The first build downloads the SDK, NDK and Gradle and may ask you to accept a license. For an x86-64 emulator use `doku2d build android --abi x86_64`.

Enable USB debugging on the phone, approve the computer, or open an emulator. Install Android SDK Platform-Tools on the machine that sees the device. On Windows this is normally Windows ADB for a USB phone. Check `adb devices`, then run `doku2d run android`. The command selects an ABI, installs the APK and opens the game. If you have more than one device, use `--device SERIAL`. Ctrl+C stops the log view. [ADB setup](https://developer.android.com/tools/adb#Enabling)

**Check.** The joystick moves the player. Collect one light and use the **Save** and **Load** buttons. If ADB says `unauthorized`, unlock the phone and approve the computer.

To install an APK you already built, use `adb install -r PATH_TO_APK` with the actual file from `dist/android/`, then open the game from the device's app list. Match the APK ABI to the device, usually ARM64 for a phone or x86-64 for an emulator on an x64 PC.

## 3. Prepare the release AAB

Pick your own Android application ID. Keep it for updates and increase the numeric `version_code` when you upload a new version. Create an upload key once, or use the one you already own.

```sh
python -c "from pathlib import Path; Path('../keys').mkdir(exist_ok=True)"
keytool -genkeypair -keystore ../keys/grove-upload.p12 -storetype PKCS12 -alias grove-upload -keyalg RSA -keysize 2048 -validity 10000
```

Run `keytool` from the game directory using a JDK. On Windows it can also be called with `wsl -d Ubuntu-24.04 -- keytool` followed by the same arguments from the project directory. Set a keystore password and follow the prompts for the certificate details. Keep the key and a backup outside the project. Enable or edit the existing sections in `doku2d.toml`:

```toml
[android]
application_id = "org.example.grove"
version_code = 1
version_name = "0.1.0"

[android.signing]
keystore = "../keys/grove-upload.p12"
key_alias = "grove-upload"
```

Replace the example ID with your own. Run `doku2d build android release` and enter the keystore password when prompted. The signed `.aab` goes to `dist/android/`. Use the AAB for store upload and the APK for direct device testing. For asset encryption, install the `protection` extra and pass `--protect-assets` or set `protect_assets = true` in `[build]`. [Android signing](https://developer.android.com/build/building-cmdline#sign_bundle) · [Doku2D Android guide](../../android.md)
