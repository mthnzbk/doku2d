# Proje akışı ve paketleme

[EN](project.md) · [Belge dizini](indextr.md)

**Oyun adını veya pencere boyutunu nereden değiştiririm?** Oyun klasöründeki
`doku2d.toml` dosyasını aç. Yeni bir proje oluşturmak için PyPI'den başla.

```sh
python -m pip install "doku2d>=1.0.0rc6,<2"
doku2d create oyun
cd oyun
doku2d run
```

Motorun kendisini geliştirmek için depoda `python -m pip install -e .`
kullanabilirsin. Depodan masaüstü derlemesi için `python -m pip install -e ".[build]"`
komutunu çalıştır.

Motor deposunun kök dizininden `./Scripts/doku2d --help` çalıştırabilirsin.
`Scripts` dizinindeysen komut `./doku2d` olur. Windows başlatıcısını
`./Scripts/doku2d.cmd` ile de doğrudan çağırabilirsin. Başlatıcı varsa
deponun `.venv` ortamını kullanır. Kurulu paketin komutu `doku2d` olur.

## PNG klasöründen sprite atlası

```sh
./Scripts/doku2d atlas examples/assets/portraits --output build/portraits.json
```

Komut bir JSON ve aynı adlı PNG üretir. Sprite adları, uzantısı çıkarılmış
göreli dosya yollarıdır. Örneğin `portraits.json` ile
`SpriteAtlas.from_file(path)["keeper"]` aynı dokudaki bir bölgeyi verir.
Atlası galeri içindeki **Girdi, ses ve araçlar** ekranında da üretebilirsin.

Create yalnızca boş/yeni klasöre yazar. Hazır dosyaları ezmez. Şablonun main.py'si,
assets/ içindeki düzenlenebilir Tiled haritası ve sprite'ı, doku2d.toml ayarları,
pyproject.toml ve README'si birlikte oluşturulur.

Şablonda WASD/oklar hareket, F5 kaydet, F9 yüklemedir. Işıkları toplayınca skor
artar. Saat sürgüsü DayNightCycle'ı, saydamlık sürgüsü CanvasGroup HUD'ı yönetir.
Kaydet/Yükle düğmeleri de vardır. Kullanıcı saati Settings üzerinden kapanışta
saklanır; oyun ilerlemesi ayrı slot1 kaydıdır.

## Ayarlar

`doku2d create` tarafından üretilen `doku2d.toml`, desteklenen ayarları satır
sonu açıklamalarıyla gösterir. İsteğe bağlı bir bölümü kullanmak için bölüm
başlığındaki ve kullanacağın ayarlardaki `#` işaretini kaldır. Üretilen
`pyproject.toml` da Python proje bilgilerinin satır sonu açıklamalarını içerir.

| Tablo | Ne ayarlanır? |
| --- | --- |
| `game` | Görünen ad, uygulama kimliği ve Python giriş dosyası |
| `window` | Mantıksal boyut, açılış boyutu, ölçekleme, simge, FPS ve odak kaybında duraklatma |
| `assets`, `build` | Varlık ve çıktı klasörleri, yürütülebilir dosya simgesi ve varlık koruması |
| `storage`, `preferences` | Kayıt klasörü ve oyuncu tercihlerinin saklanması |
| `ui`, `localization`, `localization.catalogs` | Tema, dil ve kataloglar |
| `debug` | Debug katmanını açma ve kısayolunu seçme |
| `android`, `android.signing` | Paket kimliği, sürümler, ek dosyalar ve yükleme anahtarı |

```toml
[game]
name = "Benim Oyunum"
app_id = "benim-oyunum"
entry = "main.py"

[window]
width = 960
height = 640
initial_width = 1200
initial_height = 800
icon = "assets/icon.png"
scale_mode = "fit"
fps_limit = 60
vsync = false
physics_fps = 60
physics_interpolation = false

[assets]
directory = "assets"

[ui]
theme = "assets/theme.toml"  # isteğe bağlı

[build]
directory = "dist"
icon = "assets/icon.ico"
```

`doku2d create` yeni projelere Doku2D simgesini iki biçimde ekler.
`window.icon` pencere simgesini, `build.icon` Windows yürütülebilir
dosyasına gömülen ICO'yu seçer. Kendi simgen için dosyaları değiştirebilir
veya proje içindeki başka yolları kullanabilirsin. `Game()` de varsayılan
olarak Doku2D simgesini kullanır.

`Game.from_project(Path(__file__).with_name("doku2d.toml"))` aynı ayarları ve yolları
yükler. Çalışma dizininin değişmesine bağlı değildir. CLI, `--project <klasör veya
toml>` kabul eder. Eski project_settings.toml dosyaları klasör üzerinden verildiğinde
okunabilir; yeni şablon yalnızca doku2d.toml üretir.

`vsync = true` kare sunumunu ekranın yenilemesine eşler. Bu moddayken yazılımsal
`fps_limit` devreden çıkar. Çalışma sırasında `game.vsync` ile kapatırsan
ayarlı FPS sınırı yeniden uygulanır. `physics_fps` fizik adım hızını yönetir.

Varsayılan kayıt klasörü OS kullanıcı dizinidir. Açık bir yerel klasör için:

```toml
[storage]
directory = ".user-data"
```

Ayar dosyasındaki entry/assets/build/storage yolları proje içinde kalır. Assets ve
build dizinleri iç içe olamaz. Runtime'da Game constructor ile save_dir farklı bir
mutlak kullanıcı klasörüne ayrıca yönlendirilebilir.

## Çalıştırma

`run`, aynı Python ortamında yeni bir işlemde entry dosyasını proje klasöründen
çalıştırır ve çıkış kodunu aktarır. Geliştirme ortamındaki motor yolu korunur;
proje modülleri kendi kökünden bulunur.
`python -m doku2d run --frames 2` şablonu sınırlı kare sayısıyla çalıştırır.
Kendi entry dosyan da --frames argümanını desteklemelidir.

## Derleme

```sh
doku2d build
```

Motoru bulunduğu Python ortamına kurmadan çalışıyorsan `python -m doku2d build`
kullanabilirsin. Komut, Nuitka ile oyunu hedef işletim sistemi için derler. Ayar,
varlıklar ve motor verileri pakete katılır. Windows'ta çıktı
`dist/<app_id>.dist/<app_id>.exe` olur. Dağıtırken `.dist` klasörünün tamamını paylaş.

Yeni derleme başarısız olursa önceki uygulama yerinde kalır. İlk derlemede Nuitka
gerekli araçları indirmek için terminalde onay isteyebilir. Nuitka ve uyumlu bir C
derleyicisi gerekir. [Nuitka gereksinimleri](https://nuitka.net/user-documentation/user-manual.html)

Temiz wheel kurulumu, başlangıç oyununun kontrolü ve derlenen uygulamayı denemek
için [platform ve sürüm doğrulama rehberine](buildtr.md) bak.
Test APK'sı veya imzalı AAB için [Android rehberini](androidtr.md) aç.

## Şifreli varlık paketi

`--protect-assets` oyunun varlık dizinini proje kimliğiyle adlandırılmış bir
`.dpk` dosyasına dönüştürür. Örneğin Kavakyeli için `kavakyeli.dpk` üretilir.
Her varlık önce sıkıştırılır ve ayrı bir AES-GCM anahtarıyla şifrelenir.
Varlık adları şifreli dizinde tutulur. Paketin anahtarı, o oyun derlemesine
özel yerel okuyucuya gömülür.

Her derlemede koruma kullanmak için `doku2d.toml` dosyasındaki `[build]`
bölümüne `protect_assets = true` ekle. Ayar masaüstü derlemelerinde ve Android
derleme ve çalıştırma komutlarında geçerlidir. Varsayılan değer `false`.

```sh
python -m pip install -e ".[build,protection]"
doku2d build --protect-assets
doku2d build android --protect-assets
doku2d build android release --protect-assets
doku2d run android --protect-assets
```

Masaüstü desteği Windows ve Linux içindir. Windows derleyicisi `protection`
eklentisiyle kurulur. Linux derleme makinesinde C derleyicisi, Python geliştirme
başlıkları ve OpenSSL geliştirme paketi gerekir. Android’de okuyucu mevcut NDK
ile derlenir.

Varlık yolları `res://` ile kullanılmaya devam eder. Kendi dosya okuyucun
varsa `game.resources.read_bytes(path)` veya `get_text(path)` kullan.
Doğrudan çağrılan `TiledParser.parse` için `resources=game.resources`
verilebilir. Uzun müzik dosyaları gerektiğinde belleğe bütünüyle alınır.
Windows ve Android, uygulama simgesinin bir kopyasını kendi paket biçimlerinde
tutar ve oyun açılmadan önce gösterebilir.
Çevrimdışı oyunda derlenmiş okuyucuyu veya çalışan oyunu inceleyen biri
anahtarı veya çözülmüş varlıkları elde edebilir.
