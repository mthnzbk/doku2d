# Masaüstü derleme ve platform desteği

[EN](build.md) · [Belge dizini](indextr.md)

**Oyunu başka birinin açabileceği hâle nasıl getiririm?** Oyunu hedef masaüstü işletim sisteminde derle ve `dist/<app_id>.dist` klasörünün tamamını paylaş. Adım adım komutlar [Windows dersinde](tutorials/tr/tutorialtr9.md) ve [Linux dersinde](tutorials/tr/tutorialtr10.md).

| Hedef | Çalıştırma ve paketleme | Doğrulama |
|---|---|---|
| Windows x64 | PyPI kurulumu ve Nuitka ile `.exe` | Sürüm iş akışı temiz kurulumu ve masaüstü çıktısını doğrular. Windows CI, Python 3.11–3.13'ü kapsar. |
| Linux x86-64 | PyPI kurulumu ve Nuitka ile `.bin` | Ubuntu 24.04 CI, wheel kurulumunu ve masaüstü çıktısını doğrular. Başlangıç oyunu WSLg'de de çalıştırıldı. |
| macOS | Masaüstü kurulumu için önce SFML wheel kapsamına bak. Android derleyici Docker üzerinden çalışabilir. | Masaüstü paketinin ve oyun açılışının doğrulanması gerekiyor. |
| Android | ARM64 ya da x86-64 test APK'sı ve dağıtım için imzalı AAB | APK, x86-64 emülatörde açıldı. Dağıtmadan önce kendi hedef cihazlarında dene. |
| iOS ve web | 1.0 CLI'da çıktı hedefi yok. | — |

[SFML wheel listesi](https://pypi.org/project/SFML/3.0.2.0/#files) · [Android rehberi](androidtr.md)

## PyPI kurulumundan derleme

Motorun kurulu olduğu Python ortamında derleme eklentisini kur. İkinci komutu `doku2d.toml` dosyasının bulunduğu oyun klasöründe çalıştır.

```sh
python -m pip install "doku2d[build]>=1.0.0rc6,<2"
doku2d build
```

Komut çalıştırılabilir dosyanın yolunu yazar. Windows'ta yeniden derlemeden önce oyunu kapat. Derleme başarısız olursa önceki çıktı yerinde kalır.

Şifreli varlık paketi için `doku2d[build,protection]` kur. Ardından `doku2d build --protect-assets` kullan veya proje dosyasında `build.protect_assets = true` ayarla. Linux'ta Python ve OpenSSL geliştirme paketleri de gerekir. [Varlık koruması](projecttr.md#şifreli-varlık-paketi)

Windows'ta derlenen oyun doğrudan kendi penceresinde açılsın istiyorsan
`doku2d.toml` içindeki `[build]` tablosuna `windows_console = false` ekle.
Yeniden derleme, bağımsız uygulama klasöründe `[storage].directory` altında
tutulan mevcut oyun kayıtlarını korur.

## Motor deposundan derleme

```sh
python -m pip install -e ".[build]"
```

Depoda örnekler ve motorun doğrulama araçları bulunur. Windows ve WSL ayrı sanal ortamlar kullanır. Linux derlemesini `~/projects` gibi Linux dosya sistemindeki bir klasörde yap. Grafik ortamında shader desteği yoksa başlangıç oyunu temel çizim, ortam rengi ve CanvasGroup saydamlığıyla çalışır. Özel shader ve dinamik ışıklar shader desteği ister.

## Motor sürümünü doğrulama

`python tools/release_check.py` wheel üretir ve temiz ortamda kurulumu ve başlangıç oyununu denetler. Hazır wheel için `--wheel DOSYA`, bağımsız uygulamayı da derleyip açmak için `--native`, kurulu wheel ile motor testlerini çalıştırmak için `--tests` kullan. Grafik oturumu olmayan Linux çalıştırıcısında komutu `xvfb-run -a` ile başlat. Windows'ta `--download-tools` Nuitka'nın etkileşimsiz doğrulamada araç indirmesine izin verir.

PyPI yayını `pyproject.toml` sürümüyle eşleşen `v<sürüm>` Git etiketiyle başlar. İş akışı paketi göndermeden önce Windows ve Linux doğrulamasını çalıştırır. [Yayım iş akışı](../.github/workflows/python-publish.yml)
