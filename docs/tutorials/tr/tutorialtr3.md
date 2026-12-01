# 3. Klavyeyle hareket et

[EN](../en/tutorial3.md) · [Ders dizini](index.md) · [Önceki](tutorialtr2.md) · [Sonraki](tutorialtr4.md)

**Hedef.** Hazır hareket eylemlerini kullan.

`grove/main.py` dosyasını [tutorial3.py](../code/tutorial3.py) içeriğiyle değiştir. Yeni metot `Player.physics_update(dt)`. Motor bu metodu sabit aralıklarla çağırır. `self.input.get_vector()`, WASD, oklar veya kumandadan yön alır. Yönü 180 ile çarpınca saniyede 180 dünya birimi hız elde edersin. Her fizik güncellemesinde bir kez `move_and_slide()` çağır.

`grove/` içinden `doku2d run` çalıştır.

**Kontrol.** Düz ve çapraz hareket aynı hızda hissedilir. Duvarları sonraki derste ekleyeceksin. [Girdi rehberi](../../inputtr.md) · [Fizik rehberi](../../physicstr.md)
