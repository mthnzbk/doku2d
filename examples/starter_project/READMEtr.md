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
Masaüstünde derlemek için motorun `build` eklentisini kur ve
`doku2d build --project examples/starter_project` çalıştır.
[Platformlara göre derleme](../../docs/buildtr.md)
