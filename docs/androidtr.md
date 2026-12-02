# Android dağıtımı

[EN](android.md) · [Belge dizini](indextr.md)

Şablonda derlemeyle dağıtılan yerel kitaplıklar ve bildirimler listelenir.
[Üçüncü taraf bileşenler](../doku2d/android/template/THIRD_PARTYtr.md)

**Oyunu telefonda nasıl açarım?** Önce test APK'sı üret. Gradle ilk test
derlemesinde debug anahtarını otomatik oluşturur. Adımları oyun üzerinde
izlemek için [Android dersine](tutorials/tr/tutorialtr11.md) bak.


Proje dizininde `doku2d build android` komutu ARM64 telefonlar için
`dist/android/` altında bir debug APK üretir. x86‑64 emülatörü için
`doku2d build android --abi x86_64` kullanın. `--project` proje dizinini
veya doğrudan `doku2d.toml` dosyasını seçer. Çıktı klasörünü
`[build].directory` ile değiştirebilirsin.

## Derleme ortamı

Android betiği Python 3.11 veya üzeriyle doğrudan çalışır.
Motor kaynaklarını veya kurulu paketi içeren dizinden
`python doku2d/android/build_android.py --project PROJE` komutunu verin.

- Windows’ta WSL2 üzerinde Ubuntu 24.04 gerekir. Mevcut `KoraAndroidBuild`
  dağıtımı varsa betik onu kullanır. `DOKU2D_ANDROID_WSL_DISTRO` ile başka
  bir dağıtım seçilebilir. Oyun klasörü Windows sürücüsünde kalabilir.
- x86‑64 Linux ve WSL Ubuntu’da C/C++ derleyicileri, Java 17 ve aşağıdaki
  paketler gerekir.
- macOS ve ARM Linux’ta Docker çalışır durumda olmalıdır. Betik Linux
  x86‑64 derleme ortamını oluşturur ve araçları Docker biriminde saklar.

```bash
sudo apt install build-essential ca-certificates cmake curl git libbz2-dev \
    libffi-dev liblzma-dev libreadline-dev libsqlite3-dev libssl-dev ninja-build \
    openjdk-17-jdk-headless pkg-config python3 python3-venv unzip xz-utils zlib1g-dev
```

İlk derleme SDK, NDK, Gradle ve motor bağımlılıklarını indirir. SDK
lisansını kabul etmek için ilk derlemeyi etkileşimli terminalde çalıştırın.
Test paketi API 35'i hedefler ve debug anahtarıyla imzalanır. Android 7.0
veya üzeri cihazlara test amaçlı kurulabilir.

Android ayarları isteğe bağlıdır. Motorun giriş dosyası, varlık klasörü,
çeviri dosyaları ve tema otomatik paketlenir. Bunların dışındaki veri
dosyalarını `include` ile ekleyin.

```toml
[android]
application_id = "org.ornek.oyun"
orientation = "landscape"
version_code = 1
version_name = "0.1.0"
include = ["maps", "data/quests.json"]
```

## Projeye özel Android dosyaları

İlk `doku2d build android` çağrısında proje kökünde iki düzenlenebilir dosya
oluşur. Komut var olan dosyaları korur ve her derlemede güncel hâllerini okur.

- `android/AndroidManifest.xml` Android izinleri, uygulama nitelikleri ve
  bağlantı filtreleri içindir. Yorum satırındaki internet izni örneğini
  açarak oyuna internet erişimi ekleyebilirsin.
- `android/res/values/strings.xml` Android’in kullandığı metinler içindir.
  Örneğin manifestteki `app_name` örneğini etkinleştirip
  `android/res/values-tr/strings.xml` ekleyerek uygulama adını
  yerelleştirebilirsin. `android/res/` altındaki diğer geçerli Android
  kaynakları da derlemeye girer. `android/res/mipmap-xxhdpi/ic_launcher.png`
  eklersen Android başlatıcı ikonu olarak o dosya kullanılır.

Gradle proje manifestini motorun manifestiyle birleştirir. Mevcut bir
niteliği değiştirmek için gerektiğinde `tools:replace` kullan.
Uygulama kimliği ve sürüm ayarları `doku2d.toml` üzerinden yönetilir.

## İmzalı Android yayın paketi

`doku2d build android release` varsayılan olarak ARM64 için
`dist/android/` altında imzalı bir `.aab` oluşturur. Yayın derlemesi
Android 16’yı (API 36) hedefler ve projeye özel manifest ile kaynakları kullanır.

```toml
[android]
application_id = "org.ornek.oyun"
version_code = 1
version_name = "1.0.0"

[android.signing]
keystore = "../anahtarlar/oyun-upload.p12"
key_alias = "oyun-upload"
```

Yükleme anahtarın yoksa `../anahtarlar/` dizinini oluşturup JDK’daki
`keytool` ile bir anahtar üret.

```sh
keytool -genkeypair -keystore ../anahtarlar/oyun-upload.p12 -storetype PKCS12 -alias oyun-upload -keyalg RSA -keysize 2048 -validity 10000
doku2d build android release
```

Terminalde keystore parolası gizli olarak sorulur. Otomatik derlemede
`DOKU2D_ANDROID_KEYSTORE_PASSWORD` ortam değişkenini kullan. Anahtarın ayrı
bir parolası varsa `DOKU2D_ANDROID_KEY_PASSWORD` ile ver. İmzalama dosyasının
yolunu ve anahtar adını otomatik derlemede `DOKU2D_ANDROID_KEYSTORE` ve
`DOKU2D_ANDROID_KEY_ALIAS` ile de ayarlayabilirsin. Yükleme anahtarını
projenin dışında sakla. [Android imzalama kılavuzu](https://developer.android.com/build/building-cmdline#sign_bundle)

## Telefonda veya emülatörde çalıştırma

`doku2d run android` bağlı cihazın işlemci türünü algılar, APK’yı derler,
uygulamayı kurup açar ve oyunun Android günlüklerini terminale getirir.
Oyunu açık bırakıp günlük takibini sonlandırmak için Ctrl+C kullan.

```sh
doku2d run android --project oyun
doku2d run android --project oyun --device emulator-5554
```

Tek cihaz bağlıysa otomatik seçilir. Birden fazla seçenek varsa terminalde
cihazı seçebilir veya `--device` ile seri numarasını verebilirsin.
Fiziksel telefonda USB hata ayıklamayı aç ve bağlantıyı telefondan onayla.
Komut ADB’yi PATH, Android SDK ve desteklenen yerel derleme önbelleklerinde
arar. Windows’ta USB ile bağlanan telefon için Windows Android SDK
Platform-Tools kullanılabilir. macOS’ta ADB ana sistemde çalışır.

Android’de düzenlenebilir `LineEdit` ve `TextEdit` alanları odağı aldığında
sistem klavyesi açılır. `LineEdit` klavyedeki Bitti tuşuyla
`text_submitted` sinyali gönderir. `TextEdit` Enter ile yeni satır ekler.
Şifre görünümü etkin `LineEdit` alanlarında şifre klavyesi açılır.
Klavye açıldığında oyun görünümü ekranda kalan alana sığar.


[ADB kurulumu](https://developer.android.com/tools/adb#Enabling) · [GUI rehberi](guitr.md#dokunmatik-kontroller) · [Şifreli varlıklar](projecttr.md#şifreli-varlık-paketi)
