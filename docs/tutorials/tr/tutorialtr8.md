# 8. Android için dokunmatik kontrol ekle

[EN](../en/tutorial8.md) · [Ders dizini](index.md) · [Önceki](tutorialtr7.md) · [Sonraki](tutorialtr9.md)

**Hedef.** Aynı oyunu telefonda oynanabilir hâle getir.

[tutorial8.py](../code/tutorial8.py) içeriğini `grove/main.py` dosyasına kopyala. Android'de oyun bir `VirtualJoystick` ve iki düğme ekler. Sanal kumanda klavyeyle aynı hareket eylemlerini kullanır. Düğmeler altıncı derste yazdığın kayıt ve yükleme metotlarını çağırır.

Kumanda sol alta, düğmeler sağ alta bağlanır. Android'de bağlanmış kontroller sistemin güvenli alanını kullanır. Projeyi başka derleme makinesine götürürken TOML ve varlıkları yanında taşı.

**Kontrol.** Masaüstünde klavye çalışmaya devam eder. Dokunmatik kontrolü Android paketleme dersinde cihazda deneyeceksin. Masaüstünde kısa açılış için `doku2d run --frames 3` çalıştır. [Dokunmatik girdi](../../inputtr.md)
