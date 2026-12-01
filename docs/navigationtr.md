# Yapay zekâ ve yol bulma

[EN](navigation.md) · [Belge dizini](indextr.md)

Bir NPC'yi hedefe götürmek için harita üzerinde rota bulabilir, sonra rotayı bir karaktere takip ettirebilirsin.

## TileMap üzerinde yol bulma

```python
# Hücre koordinatlarıyla
cells = tilemap.find_path((2, 3), (18, 11))

# NPC ve hedefin dünya koordinatlarıyla
waypoints = tilemap.find_world_path(npc.position, target.position, diagonal=True)
```

Yol başlangıç ve hedefi içerir. Ulaşılamayan hedef için `[]` döner.
`find_world_path` hücre merkezlerini dünya koordinatlarıyla verir. NPC bu
noktaları sırayla takip edebilir. Çapraz hareket kapalı köşeleri kesmez.

Varsayılan olarak `TileSet.set_solid` ile işaretlenen karolar, Tiled karo
çarpışmaları ve çarpışması etkin nesne katmanları hesaba katılır. Nesne
şekillerinin kapladığı dikdörtgen engel sayılır. Özel bir duvar katmanın varsa
`blocked_layers='Walls'` ile o katmandaki dolu hücreleri engel olarak kullan.
`blocked=[(8, 5)]` geçici bir engel ekler. Karo düzenlemeleri sonraki sorguya
yansır. Sonlu Tiled haritalarında arama harita sınırlarında kalır. Elle yapılmış
veya sonsuz haritada gerekirse `bounds=(x, y, genişlik, yükseklik)` ile hücre
cinsinden arama alanını belirt.

## NPC'nin yolu izlemesi

```python
from doku2d import CharacterBody

npc = game.add(CharacterBody(position=(40, 68), radius=5))
follower = npc.navigate_to(tilemap, hedef.position, speed=90)
follower.arrived.connect(on_arrival)
```

Gövde ve TileMap aynı oyuna eklenir. Hedefe bir dünya konumu veya doğrudan bir
`Entity` verebilirsin. Entity hedefi hareket ederse takipçi, varışa kadar rotayı
yeniler. Kendi hareket kodunu yazmak gerekmez. Takipçi fizik adımında gövdeyi
hareket ettirir ve hedefte durur.

Karo değişiklikleri sonraki rota kontrolüne yansır. Yol bulunamazsa takipçi
bekler ve tekrar dener. `path_failed` bu bekleme başladığında haber verir.
`follower.path` kalan noktaları, `follower.stop()` iptal işlemini, `follower.target`
ise yeni hedef atamayı sağlar. Varsayılan rota kontrol aralığı 0,25 saniyedir.

`navigate_to`, `find_path` ile aynı `diagonal`, `blocked_layers`, `bounds`
seçeneklerini alır. Takipçi üstten görünüşte kullanılan `floating` gövdeler
içindir. Gövdenin çarpışma şeklinden yarıçap çıkarır ve dar geçitleri eler.
Kutu ve çokgenlerde şekli çevreleyen çember kullanılır. İstersen
`navigate_to(tilemap, hedef, radius=6)` ile dünya birimi cinsinden açık bir
değer verebilirsin.

### Bölgeler arası yol bulma

```python
follower = npc.navigate_to(world_stream, hedef, speed=120, diagonal=True)
```

`TileMapStream` yüklenmiş ve henüz yüklenmemiş bölgelerin karo verisini
okuyarak ortak bir rota bulur. Eksik bölgeler geçilemez. NPC, hareket
ederken yalnızca bulunduğu ve bir sonraki rota bölgesinin yüklü kalmasını
ister. Bir karo düzenlenirse rota yeniden hesaplanır.

`world_stream.find_path((2, 3), (150, 30))` tüm stream’in karo
koordinatlarını kullanır. Dünya noktaları için `find_world_path()` kullan.
Hizalanmış bölgeler aynı karo boyutunu paylaşır. Karo ve harita nesnesi
engelleri uzak bölgelerde de hesaba katılır. Çalışma sırasında eklenmiş
bağımsız fizik gövdeleri bölge yüklendiğinde çarpışma sorgusuna katılır.
Arama oyun iş parçacığında çalışır ve varsayılan olarak 16.384 genişletme
ile sınırlıdır. Doğrudan `find_path(..., max_nodes=...)` çağrısında bütçeyi
değiştirebilirsin. Yol bulunamazsa veya bütçe biterse boş liste döner.

Takipçi aynı dünyadaki hareketli ve sabit gövdeleri çarpışma filtrelerine göre
hesaba katar. Sensörler engel değildir. Fizik gövdesi hedefse NPC yanına kadar
gider ve durur. `avoid_bodies=False` canlı fizik engellerini rota hesabından
çıkarır. Bir `blocked` işlevi vererek oyun kurallarına göre ek engel hücreleri
katabilirsin. Birden fazla NPC arasında geçiş önceliği ayrılmaz.

Doğrudan yol sorgusunda `tilemap.find_path(baslangic, hedef, agent=npc)` aynı
boyut ve çarpışma hesabını kullanır. Oyun dışında harita verisini sorgularken
`radius=6` ile geçit genişliğini kontrol edebilirsin.

### Köprü üstü ve altı için yol bulma

1. Tiled'da `zemin` ve `kopru` adında iki yürüyüş katmanı oluştur. Yürünebilir
   karoları ve engelleri ait oldukları katmanda işaretle. Aynı karo konumu iki
   katmanda da yürünebilir olabilir.
2. Katmanların bağlandığı her merdiven veya rampa için başlangıç ve bitiş
   karosunu, her iki ucun katmanını ve geçiş yönünü belirt. Köprünün üst ve alt
   yolları yalnızca bu geçişler üzerinden birbirine bağlanır.
3. Karakterin başlangıç katmanını belirle. Yol bulma hedefinde karo konumuyla
   birlikte katmanı da ver. Karakter rampayı tamamladığında yürüyüş ve
   çarpışma katmanı geçişin bitişindeki katmana geçer.

Örneğin köprünün ortasındaki bir NPC, kendi hizasında köprünün altında duran
hedefe ulaşmak için önce rampaya gider, ardından zeminde ilerler.

```python
from doku2d import LayeredNavigation

navigation = LayeredNavigation(tilemap)
navigation.add_layer('zemin', walkable='Ground', blocked='GroundWalls',
                     collision_layer=1, collision_mask=1)
navigation.add_layer('kopru', walkable='Bridge', blocked='BridgeWalls',
                     collision_layer=2, collision_mask=2)
navigation.connect(('zemin', 10, 4), ('kopru', 11, 4))
route = navigation.find_path(('zemin', 4, 4), ('kopru', 15, 4))
navigation.follow(npc, 'zemin', ('kopru', 15, 4), speed=90)
```

Tiled çarpışmalarında her düzeyin `collision_layer` maskesi, o düzeye ait
gövdelerin maskesiyle eşleşmelidir. Tek yönlü rampada `bidirectional=False`
ver. Rampanın iki ucu yürünebilir katmanlar üzerinde olmalıdır.

### Görüş alanı ve keşif sisi

Oyuncuyu veya bir konum işlevini `FogOfWar` nesnesine ver. `radius` karo
cinsindendir. `blocked_layers` görüşü kapatan karo katmanlarını seçer.

```python
from doku2d import FogOfWar

fog = game.add(FogOfWar(tilemap, player, radius=8, blocked_layers='Walls'))
```

`fog.visible_cells` şu anda görülen karoları, `fog.seen_cells` daha önce
keşfedilmiş karoları içerir. Mini harita aynı kümeleri okuyabilir.
