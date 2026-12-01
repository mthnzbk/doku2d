# 2. Ekrana oyuncu koy

[EN](../en/tutorial2.md) · [Ders dizini](index.md) · [Önceki](tutorialtr1.md) · [Sonraki](tutorialtr3.md)

**Hedef.** Oyunu ekranda görünen tek bir oyuncuyla başlat.

Bu dersten sonra her kod dosyası aynı oyunun bir aşamasını içerir. GitHub'da dosyayı indirmek için **Raw** düğmesini kullan. [tutorial2.py](../code/tutorial2.py) içeriğini `grove/main.py` dosyasına kopyala. İlk dersteki `doku2d.toml` ve `assets/` klasörünü koru.

`Game.from_project(PROJECT)`, giriş dosyasının yanındaki ayarları okur. `game.add(...)` oyuncuyu oyuna kaydeder. `game.run()` pencereyi açar ve oyun döngüsünü çalıştırır. `CharacterBody` sonraki derste hareket ettireceğimiz fizik nesnesidir. Bu örnekte dikdörtgen görünür.

`grove/` içinden `doku2d run` çalıştır.

**Kontrol.** Turkuaz bir dikdörtgen görünür. Hareketi sonraki derste ekleyeceksin. Hızlı açılış kontrolü için `doku2d run --frames 3` kullan.
