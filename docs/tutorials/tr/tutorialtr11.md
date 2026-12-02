# 11. Android APK ve AAB üret

[EN](../en/tutorial11.md) · [Ders dizini](index.md) · [Önceki](tutorialtr10.md)

**Hedef.** Test APK'sı kur, dokunmatik kontrollerle oyna, ardından imzalı AAB üret.

## 1. Derleme makinesini hazırla

- **Windows:** WSL2 ve Ubuntu 24.04 kullan. Gerekirse yönetici PowerShell'de `wsl --install -d Ubuntu-24.04` çalıştır. Ubuntu'yu ilk kez açıp ayarla ve aşağıdaki Linux paketlerini orada kur. `wsl -l -v` çıktısında Ubuntu'nun WSL sürümünün 2 olduğunu kontrol et. Doku2D derleme komutlarını oyun klasöründeki Windows PowerShell'de çalıştır. Birden fazla WSL dağıtımı varsa aynı PowerShell oturumunda `$env:DOKU2D_ANDROID_WSL_DISTRO = 'Ubuntu-24.04'` ile hazırladığın dağıtımı seç. [WSL kurulumu](https://learn.microsoft.com/en-us/windows/wsl/install)
- **Linux x86-64:** Aşağıdaki paketleri Linux terminalinde kur. Linux Python ortamını kullan.
- **macOS veya ARM Linux:** Docker'ı başlat ve [derleme ortamı notlarına](../../androidtr.md#derleme-ortamı) bak. Cihaza bağlanmak için ana sistemin ADB'sini kullan.

Ubuntu'da veya WSL Ubuntu terminalinde çalıştır:

```sh
sudo apt update
sudo apt install build-essential ca-certificates cmake curl git libbz2-dev \
  libffi-dev liblzma-dev libreadline-dev libsqlite3-dev libssl-dev ninja-build \
  openjdk-17-jdk-headless pkg-config python3 python3-venv unzip xz-utils zlib1g-dev
```

## 2. APK'yı derle ve oyna

Doku2D'nin kurulu olduğu ortamda `grove/` içinden çalıştır:

```sh
doku2d build android
```

Komut ARM64 için derler ve `dist/android/` altına test APK'sı yazar. Debug anahtarı otomatik oluşturulur. İlk derlemede SDK, NDK ve Gradle indirilir. Lisansı terminalden onaylaman istenebilir. x86-64 emülatör için `doku2d build android --abi x86_64` kullan.

Telefonda USB hata ayıklamayı açıp bilgisayara izin ver veya emülatörü aç. Cihazı gören sisteme Android SDK Platform-Tools kur. Windows'ta USB telefon için genellikle Windows ADB kullanılır. `adb devices` ile bağlantıyı kontrol et ve `doku2d run android` çalıştır. Komut işlemci türünü seçip APK'yı kurar ve oyunu açar. Birden fazla cihaz varsa `--device SERİ_NO` ver. Ctrl+C günlükleri takip etmeyi bırakır. [ADB kurulumu](https://developer.android.com/tools/adb#Enabling)

**Kontrol.** Kumandayla hareket et. Bir ışık topla ve **Save** ile **Load** düğmelerini dene. ADB `unauthorized` yazarsa telefonun kilidini açıp bilgisayarı onayla.

Elindeki APK'yı yeniden derlemeden kurmak için `adb install -r APK_DOSYASI` komutuna `dist/android/` altındaki gerçek dosya yolunu ver. Ardından oyunu cihazın uygulama listesinden aç. APK'nın işlemci türü cihazla eşleşsin. Telefonların çoğu ARM64 kullanır. x64 bilgisayardaki emülatör genellikle x86-64 kullanır.

## 3. İmzalı AAB'yi hazırla

Kendi Android uygulama kimliğini seç. Sonraki sürümlerde kimliği koru ve mağazaya yeni sürüm yüklerken `version_code` sayısını artır. Yükleme anahtarını bir kez üret veya mevcut anahtarını kullan.

```sh
python -c "from pathlib import Path; Path('../keys').mkdir(exist_ok=True)"
keytool -genkeypair -keystore ../keys/grove-upload.p12 -storetype PKCS12 -alias grove-upload -keyalg RSA -keysize 2048 -validity 10000
```

JDK'daki `keytool` komutunu oyun klasöründen çalıştır. Windows'ta aynı argümanlarla `wsl -d Ubuntu-24.04 -- keytool` üzerinden de çalıştırabilirsin. Bir anahtar deposu parolası belirle ve sertifika bilgileri için ekrandaki soruları yanıtla. Anahtarı ve yedeğini proje dışında sakla. `doku2d.toml` içinde mevcut bölümlerin yorumunu kaldır veya düzenle:

```toml
[android]
application_id = "org.example.grove"
version_code = 1
version_name = "0.1.0"

[android.signing]
keystore = "../keys/grove-upload.p12"
key_alias = "grove-upload"
```

Örnek uygulama kimliğini kendi kimliğinle değiştir. `doku2d build android release` çalıştır ve sorulduğunda keystore parolasını gir. İmzalı `.aab` çıktısı `dist/android/` altındadır. Mağazaya AAB'yi yükle, cihazda doğrudan deneme için APK'yı kullan. Şifreli varlık için `protection` eklentisini kurup `--protect-assets` ver veya `[build]` altında `protect_assets = true` ayarla. [Android imzalama](https://developer.android.com/build/building-cmdline#sign_bundle) · [Doku2D Android rehberi](../../androidtr.md)
