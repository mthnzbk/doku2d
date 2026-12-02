# Başlangıç projesi

[EN](README.md)

Depo kökünde, Doku2D'nin kurulu olduğu Python ortamından çalıştır:

```sh
doku2d run --project examples/starter_project
```

WASD veya oklarla yürü ve ışıkları topla. F5 ile kaydet, F9 ile yükle.
Ekrandaki düğmeler de kayıt ve yükleme yapar. Saat sürgüsü gündüz-geceyi,
saydamlık sürgüsü HUD görünüşünü değiştirir.

`doku2d.toml` proje ayarlarını, `assets/` haritayı ve görselleri içerir.
Oyun ilerlemesi `game.saves`, kullanıcı ayarları `game.settings` ile saklanır.
Bu örnek `[storage]` ayarıyla kayıtları `.user-data` içinde tutar.
Yeni projeler varsayılan olarak işletim sisteminin kullanıcı veri alanını kullanır.

Masaüstünde derlemek için `doku2d[build]` eklentisini ve uyumlu bir C
derleyicisini kur, ardından `doku2d build --project examples/starter_project`
çalıştır. Nuitka yürütülebilir dosyanın yolunu yazar. `dist/<app_id>.dist`
klasörünün tamamını paylaş.
[Platformlara göre derleme](../../docs/buildtr.md)
