# Genel API ve 1.x uyumluluğu

[EN](api.md) · [Belge dizini](indextr.md) · [API başvurusu](api-referencetr.md)

Burada belgelenen türleri `doku2d` paketinden içe aktar. Genel API, belgelenen paket dışa aktarımlarını, yaşam döngüsü kancalarını, sinyal argümanlarını ve `doku2d.toml` anahtarlarını kapsar. İç modüller ve alt çizgiyle başlayan adlar değişebilir.

| Kullanılacak ad | Ne yapar? |
|---|---|
| `Entity`, `Game`, `EntityScope` | Oyun nesnelerini kaydeder, çalıştırır ve bölümüyle birlikte kaldırır. |
| `Canvas` | Çizimleri katmana ve koordinat sistemine göre gruplar. |
| `Resources` | Projeden doku, harita, font, ses ve veri yükler. |
| `AmbientLight` ve `DayNightCycle` | Canvas katmanının ortam rengini değiştirir. |
| `ShaderMaterial` | Çizilebilir nesnenin veya Canvas'ın `material` alanına shader verir. |
| `Path2D` ve `PathMotion` | Eğri rota oluşturur ve rotayı takip ettirir. |
| `RayCast` ve `game.physics.raycast` | Bir doğru boyunca engel sorgular. |

`Resource` ve `CanvasModulate` eş adları 1.x boyunca desteklenir. Uyumsuz kaldırmalar sonraki ana sürüme bırakılır. Motorun özellik kapsamı `1.0.0rc4` ile donduruldu. Kararlı 1.0 öncesinde değişiklikler hata düzeltmeleri, uyumluluk, doğrulama ve belgelere odaklanır.

Konum ve boyut okumaları bir kopya döndürebilir. Nesneyi taşımak için `entity.position = (x, y)` ata. Kayıt biçimini oyun belirler. `game.saves` JSON kayıt yuvalarını okur ve yazar. Eski yuva biçiminin nasıl işlendiğine oyun karar verir. [Çalışma zamanı rehberi](runtimetr.md)
