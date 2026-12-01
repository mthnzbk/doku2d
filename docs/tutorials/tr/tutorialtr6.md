# 6. Ses ve kayıt ekle

[EN](../en/tutorial6.md) · [Ders dizini](index.md) · [Önceki](tutorialtr5.md) · [Sonraki](tutorialtr7.md)

**Hedef.** Işık toplanınca kısa bir ses çal ve ilerlemeyi geri yükle.

1. [make_chime.py](../code/make_chime.py) dosyasını `grove/` içine kaydet. Orada `python make_chime.py` çalıştır. Python'un standart kitaplığıyla `assets/chime.wav` üretilir.
2. [tutorial6.py](../code/tutorial6.py) içeriğini `grove/main.py` dosyasına kopyala. `AudioPlayer` ışık toplanınca sesi çalar. F5 ve F9, `grove` adlı JSON yuvasını kaydeder ve yükler. Yuvada puan, oyuncu konumu ve kalan ışıkların konumları bulunur.
3. `doku2d run` çalıştır. Bir ışık topla, F5'e bas, konumu veya puanı değiştir ve F9'a bas.

Kayıtlar varsayılan olarak işletim sisteminin kullanıcı veri alanına gider. Ders projesinde tutmak için `doku2d.toml` içindeki yorumlu `[storage]` başlığını ve `directory = ".user-data"` satırını aç.

**Kontrol.** Işık alırken bir ses duyulur. Yükleyince kaydedilen konum ve ışıklar geri gelir. [Ses rehberi](../../audiotr.md) · [Çalışma zamanı rehberi](../../runtimetr.md)
