# Doku2D

Doku2D, Python ile 2D oyun geliştirmek için bir motordur. Oyun nesnelerini `Game` içinde çalıştırır, bölümleri `EntityScope` ile yönetir ve `Canvas` ile çizim katmanlarına ayırırsın.

## Kurulum

```sh
python -m pip install "doku2d>=1.0.0rc6,<2"
doku2d create benim-oyunum
cd benim-oyunum
doku2d run
```

Python 3.11 veya üzeri gerekir. Başlangıç oyununda WASD veya ok tuşlarıyla hareket et, F5 ile kaydet, F9 ile yükle.

## Örnek projeler

Aşağıdaki komutları depoyu indirdikten sonra depo kökünde çalıştır.

| Komut | Ne gösterir? |
|---|---|
| `python -m examples.gallery` | Örnek galerisini ve iki UI temasını açar. |
| `doku2d run --project examples/starter_project` | Tiled haritası, gece-gündüz ve kayıt içeren başlangıç oyunu. |
| `python -m examples.platform_demo` | Platform fiziği ve animasyonlu autotile. |
| `python -m examples.world_demo` | Tiled, kamera ve konumsal ses. |

## Belgeler

[EN](docs/index.md) · [TR](docs/indextr.md)
