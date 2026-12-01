# 5. Işıkları topla ve puanı göster

[EN](../en/tutorial5.md) · [Ders dizini](index.md) · [Önceki](tutorialtr4.md) · [Sonraki](tutorialtr6.md)

**Hedef.** Bir ışığı topla ve puanın arttığını gör.

[tutorial5.py](../code/tutorial5.py) içeriğini `grove/main.py` dosyasına kopyala. Her ışık bir `Area`. Alan, oyuncunun içine girdiğini algılar ve geçişe izin verir. `body_entered` sinyali `collect()` metodunu çağırır. `taken` aynı ışığın iki kez toplanmasını önler. `destroy()` ışığı oyundan kaldırır. `Grove` puanı saklar ve ekrandaki etiketi günceller.

`doku2d run` çalıştır. Başlangıç noktasından sağa yürüyerek ilk ışığa git.

**Kontrol.** Işık kaybolur ve etiket `Lights: 1 / 3` olur. [GUI rehberi](../../guitr.md) · [Çekirdek rehberi](../../coretr.md)
