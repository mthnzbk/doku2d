# __APP_ID__

[EN](README.md)

Doku2D'nin kurulu olduğu Python ortamında proje klasöründen çalıştır:

```sh
doku2d run
```

WASD veya oklarla hareket et ve ışıkları topla. F5 ile kaydet, F9 ile yükle.
Aynı işlemleri ekrandaki düğmelerle yapabilirsin. Saat sürgüsü gündüz-geceyi,
saydamlık sürgüsü HUD'ın görünüşünü değiştirir.

`main.py` oyunu başlatır. `doku2d.toml` proje ayarlarını, `assets/` görselleri
ve haritayı içerir. Pencere simgesi için `assets/icon.png`, Windows uygulama
simgesi için `assets/icon.ico` kullanılır. Kayıt klasörünü değiştirmek için
`doku2d.toml` içindeki `[storage]` bölümünü aç.

Masaüstü derlemesi için `doku2d[build]` eklentisini kurup `doku2d build`
çalıştır. `dist/<app_id>.dist` klasörünün tamamını paylaş. Android'de
`doku2d build android` test APK'sı, `doku2d build android release` ise
geliştiricinin yükleme anahtarıyla imzalanan AAB üretir.
