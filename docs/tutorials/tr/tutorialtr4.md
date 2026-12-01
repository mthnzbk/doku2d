# 4. Haritayı ve duvarları yükle

[EN](../en/tutorial4.md) · [Ders dizini](index.md) · [Önceki](tutorialtr3.md) · [Sonraki](tutorialtr5.md)

**Hedef.** Tiled haritasında yürü ve duvarda dur.

`grove/assets/level.tmj` ve `grove/assets/tiles.png` dosyalarının durduğunu kontrol et. İkisini de `doku2d create` oluşturdu. `main.py` dosyasını [tutorial4.py](../code/tutorial4.py) içeriğiyle değiştir. Yeni satır, `res://level.tmj` dosyasını `collisions=True` ile yükler ve oyuncudan önce ekler. `res://`, projenin varlık klasörünü gösterir. Duvar şekilleri Tiled haritasındaki çarpışma verisinden gelir.

`grove/` içinden `doku2d run` çalıştır. Yükleme hatası varsa varlık adlarını ve haritanın kaydettiği görsel yolunu kontrol et.

**Kontrol.** Harita görünür ve oyuncu kenardaki duvarlardan geçemez. [TileMap rehberi](../../tilemaptr.md)
