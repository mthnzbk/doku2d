# TileMap, Tiled, kamera ve ses

Birlikte çalışan örnek: `python -m examples.world_demo`.
WASD/oklar veya gamepad ile yürü; Space kamerayı sarsar, P/ESC duraklatır.
Alttaki kontroller ön planı, sesi ve yakınlaştırmayı değiştirir.
Işıklara yaklaşıp uzaklaşınca ses düzeyi, sağından/solundan geçince stereo dengesi değişir.
Örnek dosyalar `examples/assets/world/` içindedir. `forest.tmj` Tiled'da açılıp düzenlenebilir.
`--frames 120` otomatik kapanan kontrol çalıştırması sağlar.

## Tiled haritasını yükleme

```python
from doku2d import Game, TileMap

game = Game()
world = game.add(TileMap.from_tiled("assets/level.tmx"))
world.layers["Ground"].visible = True
world.layers["Canopy"].z_index = 20

game.run()
```

Katmanlar adlarıyla erişilir. Gruplar `World/Ground` gibi yollarla düzleştirilir;
Tiled'daki görünürlük, opacity, tint, offset ve parallax birleşimleri korunur.
Döşeme, resim ve nesne katmanları desteklenir. Resim katmanları tekrar edebilir;
nesne katmanlarında tile object görselleri çizilir, diğer nesneler oyun verisi olarak kalır.

`TileMap` katmanlarını oyuna otomatik kaydeder ve kaldırırken temizler. Katmanları
ayrıca `game.add` ile ekleme. Bunlar düz oyun kayıtlarıdır; yeni bir sahne ağacı yoktur.
`tilemap` konum/dönme/ölçeği katman çizimlerine uygulanır. Katmanların kendi
`position`, `rotation`, `scale`, `visible`, `opacity`, `tint`, `parallax`, `canvas`
ve `z_index` ayarları da vardır. `z_index`, haritanın `z_index` değerine eklenir.

Zemin `z_index=0`, karakter `z_index=10`, ön plan `z_index=20` olursa karakter
zeminin üstünde, ağaç yapraklarının altında çizilir. `Canvas` sırası da her zamanki
çizim sıralamasına katılır. `layer.parallax=(.5,.5)` daha yavaş hareket eden katmandır.

### Parser ayrı kullanılabilir

```python
from doku2d import TiledParser, TileMap

data = TiledParser.parse("assets/level.tmj")  # yalnızca dosya/veri işlemleri
world = TileMap(data)                        # dokular bu aşamada yüklenir
```

Parser pencere açmaz ve GPU dokusu oluşturmaz. Sonuç `MapData` nesnesidir:
`tile_size`, `size`, `layers`, `tilesets`, `properties`, `infinite`,
`render_order`, `parallax_origin`, `background_color`.
`TileCell`, global GID yerine tileset sıra numarasını ve yerel tile id'yi tutar;
çevirme bayrakları ayrı alanlardadır.

Desteklenenler:

- Orthogonal ve isometric haritalar: TMX ve JSON (`.tmj`, `.json`).
- Gömülü veya harici TSX/TSJ tileset'ler; bir haritada birden fazla tileset.
- Atlas ve ayrı resimlerden oluşan tileset'ler; margin, spacing ve tile offset.
- Dizi, TMX XML tile listesi, CSV ve Base64; sıkıştırmasız, zlib ve gzip verisi.
- Sabit boyutlu ve infinite/chunk haritalar; negatif hücre koordinatları.
- Yatay, dikey ve diagonal çevirme; dört orthogonal çizim sırası.
- Gruplar, animasyonlu döşemeler, layer tint/opacity/parallax ve tekrar eden resimler.
- Nesne kimliği, adı, sınıfı/türü, konumu, boyutu, dönüşü, noktaları ve custom property'leri.
- Dosya property'leri ile görsel yollarının ilgili TMX/TSX/JSON dosyasına göre çözülmesi.

Staggered ve hexagonal haritalar, zstd ve harici object template'leri için
parser açık hata verir. Orthogonal karo nesneleri bottom-left hizalaması kullanır.
Edge Wang setleri autotile kurallarına çevrilir. Otomatik Tiled çarpışmaları ve
animasyonlu autotile için [platform rehberine](platform.md) bakın.
Metin/polygon gibi nesneler metadata'dır; otomatik GUI veya şekil çizimine dönüşmez.

### İzometrik TileMap

Tiled'da haritanın yönelimini **Isometric** seçip `.tmj` veya `.tmx` olarak
kaydet. Yürünebilir karoları ve engelleri harita üzerinde işaretle. Yol bulma
satır ve sütun koordinatlarıyla çalışırken motor bu karoları ekranda elmas
biçiminde yerleştirir.

Normal `load_map` çağrısı haritanın yönelimini dosyadan
okur. Bir dünya noktasının hangi karoya düştüğünü `world_to_map` ile bulur,
rotayı `find_path` ile hesaplar ve karo konumlarını `map_to_world` ile tekrar
dünya koordinatlarına çevirirsin.

```python
tilemap = game.add(game.resources.load_map('res://maps/town.tmj'))
start = tilemap.world_to_map(player.position)
goal = tilemap.world_to_map(clicked_world_position)
route = [tilemap.map_to_world(cell) for cell in tilemap.find_path(start, goal)]
```

Örtüşen karakterleri ve bağımsız nesneleri aynı `Canvas(y_sort=True)` üzerinde
ve aynı `z_index` değerinde çiz. `y_sort_offset` ile sıralama noktasını ayak
hizasına taşıyabilirsin.

### Nesneler ve custom property'ler

```python
spawn = next(obj for obj in world.objects if obj.name == "PlayerSpawn")
player.position = world.transform.transform_point(spawn.position)
speed = spawn.properties.get("speed", 220)
```

`world.objects` tüm nesne katmanlarını birleştirir. `MapObject` üzerinde `id`,
`name`, `type`, `position`, `size`, `rotation`, `shape`, `points`, `tile`,
`properties`, `layer`, `visible`, `text` bulunur. Konumlar haritanın yerel piksel
koordinatlarıdır; grup/katman offset'leri zaten eklenmiştir. Property türü `object`
olan değerler nesne kimliği olarak korunur. Dünya içindeki `visible`, nesnenin
kendi görünürlüğüdür; katmanın görünürlüğü ayrıca uygulanır.

### Tiled nesnelerinden oyun nesnesi oluşturma

Tiled'da bir nesne katmanına nokta ekle. Noktanın sınıfını `Chest` yap ve
`loot` adında bir metin özelliği ekleyip örneğin `iron_key` değerini ver.
Oyunda haritayı yükle ve sahneye eklemeden önce bu sınıfın hangi nesneyi
oluşturacağını tanımla.

```python
world = game.resources.load_map('res://maps/village.tmj')
world.register_object('Chest', lambda marker: Chest(loot=marker.properties['loot']))
game.add(world)
```

`Chest` oyunun kendi sınıfıdır. Motor her eşleşen işaretçiyi bir kez işleyip
oluşturulan sandığı işaretçinin dünya konumuna yerleştirir. Özel özellikleri
nasıl okuyacağını geliştirici belirler. Harita kaldırılınca motor, haritaya
ait oluşturulmuş nesneleri de kaldırır. Kayıtlı bir sınıfı olmayan işaretçiler
`world.objects` üzerinden okunabilir.

## Elle harita oluşturma ve hücre düzenleme

```python
from doku2d import TileMap, TileSet

world = TileMap(tile_set=TileSet("tiles.png", tile_size=(32, 32)))
ground = world.add_layer("Ground", z_index=0)
ground.fill((0, 0, 30, 20), 0)
ground.set_cell((4, 6), 3)
ground.set_cell((5, 6), 3, flip_h=True)
ground.erase_cell((7, 6))
game.add(world)
```

Yerel tile id `0` ilk döşemedir; boş hücre `None`'dır. `set_cell(..., None)` veya
`set_cell(..., -1)` de hücreyi siler. `tileset=1` ya da `tileset="Forest"` ile
başka tileset seçilebilir. `world.add_tileset(...)` eklenen tileset'in sıra numarasını döndürür.
`get_cell((x,y))` bir `TileCell` veya `None` döndürür; `layer.cells` salt okunur
hücre görünümüdür. `clear`, `fill`, `remove_layer` ve `changed` sinyalleri vardır.
`tile_size` harita ızgarasıdır; tileset görsel boyutu farklı olabilir.

`world.map_to_local((x,y))` hücrenin merkezini, `local_to_map(point)` hücre
koordinatını döndürür. `map_to_world` / `world_to_map` haritanın dönüşümünü de
uygular. `bounds` yerel piksel sınırları, `world_bounds` dönüşmüş sınır kutusudur;
kamerada `camera.bounds = world.world_bounds` kullanılabilir.

Çizim geometrisi `chunk=(16,16)` hücrelik parçalarda önbelleklenir. Yalnızca
görünen parçalar hazırlanır/çizilir; hücre değişince ilgili parça yenilenir.
Animasyon kareleri değişince geometrisi yenilenir. Infinite haritalarda bu
parçalar Tiled'ın kaydettiği chunk boyutundan bağımsızdır.

## Büyük haritalarda bölge yükleme

`TileMapStream` oyuncuyu veya bir konum işlevini izler. Yakındaki `TileMap`
bölgelerini oyuna ekler, uzaklaşınca onların katmanlarını, fizik gövdelerini ve
bölgeye eklenen nesneleri kaldırır. Her `TileMap` kendi çizim chunk'larını
önbelleğe almaya devam eder.

```python
from doku2d import TileMapStream

world = game.add(TileMapStream.from_directory(
    'res://regions', size=(10_000, 10_000), tile_size=(16, 16),
  chunk_size=(32, 32), target=player, radius=1, loads_per_step=1, lookahead=8,
))
```

Tiled bölgelerini `0_0.tmj`, `1_0.tmj`, `0_1.tmj` biçiminde adlandır.
Her dosya kendi bölgesinin yerel `(0, 0)` koordinatında başlar. Yükleyici
`.tmx` dosyalarını da tanır. Tiled verileri hedefin gittiği yönde arka planda
ayrıştırılır. `lookahead` ileri bakma mesafesini karo cinsinden ayarlar. Sıfır
değeri yön tahminini kapatır. Bölgenin TileMap'i ve nesneleri oyun iş parçacığında
oluşturulur. Aniden gereken bölge, örneğin ışınlanınca, hazırlığın bitmesini
bekleyerek veya doğrudan hazırlanarak yüklenir. Bölgeler aynı karo dokusunu
kullanıyorsa bu doku paylaşılır.

`cover_view=True` ile kamera, hedefin yükleme yarıçapı dışındaki bölgeleri de
gösterdiği sürece bellekte tutar. Kameraya yeni giren bölgeler çizimden önce
yüklenir. Bu seçenek, görünür alanı kapatmak için `loads_per_step` bütçesini
ve hedefin normal bölge sayısını aşabilir.

Prosedürel bir dünya için kurucuya `loader(origin, size)` işlevini ver.
`prepare=prepare_region` verirsen motor `prepare_region(origin, size)` işlevini
arka planda çalıştırır ve `loader(origin, size, prepared)` işlevine sonucunu
aktarır. Hazırlıkta saf veri üret. TileMap, doku ve fizik gövdesi oluşturmayı
yükleyiciye bırak.
`origin` ve `size` karo birimindedir. Son bölge harita sınırına geliyorsa
`size` daha küçük olabilir. İşlev yerel bir `TileMap`, ek ağaç ve gövdelerle
birlikte `TileMapChunk(tilemap, entities)` veya boş bölge için `None` döndürür.
Her yüklemede yeni nesneler üret. Oyuncunun bir bölgeye yaptığı kalıcı
değişiklikleri oyun verisinde saklayıp yükleyicide uygulayabilirsin.

`radius=1` merkezle birlikte en fazla 3 × 3 bölge tutar. Motor yeni bölgeleri
en yakından başlayarak fizik adımlarına böler. Açılış veya hızlı seyahatte
çevrenin hemen hazır olması için `world.refresh(full=True)` çağır.
`world.loaded_chunks` o anda etkin haritaları, `world.world_bounds` tüm
dünyanın piksel sınırını verir. Bölge verisi ve çarpışmalar dünya dışındaki
noktalara taşmaz. Dünya başlangıcını kurucunun `position` parametresiyle
seçebilirsin.

## Kamera

```python
from doku2d import Camera

camera = game.add(Camera())
camera.follow(player, smoothing=8, dead_zone=(160, 100))
camera.bounds = world.world_bounds
camera.zoom = (1.25, 1.25)

camera.shake(10, .3)
```

Takip nesnesi normal bir `Entity` veya konum döndüren callable olabilir.
Takip, nesnelerin güncellemesinden sonra çözülür; kayıt sırası gecikme oluşturmaz.
`dead_zone` dünya pikseli cinsinden genişlik/yüksekliktir; sıfır kesintisiz takip eder.
`position_smoothing` ve `smoothing_speed` yumuşatmayı, `rotation_smoothing`
açı yumuşatmasını yönetir. `follow(..., smoothing=0)` doğrudan takip eder.
`reset_smoothing()` hedefe anında gider; ışınlanma sonrası kullanılabilir.
`offset` takip merkezine eklenir. `target=None` ile kamera elle hareket ettirilir.

`bounds=(x,y,width,height)` veya `limit=(left,top,right,bottom)` kullanılabilir.
Yakınlaştırma ve dönmeyle görünen alan sınır içinde tutulur. Harita ekrandan
küçükse o eksende ortalanır. `limit_enable=False` sınırları kapatır.
`screen_center` son görünüm merkezidir; `position` sarsıntıdan etkilenmez.
Sarsıntı süre sonunda sıfırlanır; `stop_shake()` erken keser. Sınırlarda sarsıntı
kırpılarak harita dışına taşması engellenir. Ekran uzayındaki Canvas etkilenmez.

## Ses

```python
from doku2d import AudioPlayer, PositionalAudio, AudioListener

music = game.add(AudioPlayer("music.ogg", bus="Music", stream=True, loop=True,
                            autoplay=True, volume=40))
click = game.add(AudioPlayer("click.wav", max_polyphony=4))
click.play()

listener = game.add(AudioListener(target=player))
water = game.add(PositionalAudio("water.wav", position=(500, 300),
                                 max_distance=700, autoplay=True, loop=True))
```

`AudioPlayer` konumdan bağımsız ses; `PositionalAudio` iki boyutlu konuma göre
ses düzeyi ve stereo dengesi hesaplar. `AudioListener` dinleme merkezidir;
`target` verilirse takip eder, `offset` eklenebilir. İlk dinleyici otomatik seçilir;
`make_current()` ile değiştirilebilir. Dinleyici yoksa etkin kamera, kamera da
yoksa ekranın merkezi kullanılır. Dinleyicinin dönüşü sağ/sol eksenini döndürür.

`volume`: 0–100, `volume_db`: en çok 0 dB, `pitch_scale`: pozitif oynatma hızı/perde,
`loop`, `autoplay`, `max_polyphony` özellikleri vardır. Ses girdisi dosya yolu
veya SFML `SoundBuffer` olabilir. Normal sesler `game.resources.get_sound` ile
önbelleklenir. `stream=True`, dosyayı SFML Music üzerinden akıtarak çalar;
uzun müziklerde tamamını belleğe almak gerekmez.

`play(from_position=0)`, `stop()`, `pause()`, `resume()`, `seek(seconds)` ve
`get_playback_position()` kullanılabilir. `stream_paused` elle duraklatmadır;
`playing` duraklatılmış ama bitmemiş sesleri de kapsar. Doğal olarak son ses
bittiğinde parametresiz `finished` yayılır; `stop()` bu sinyali yaymaz. Polyphony
sınırı aşılırsa en eski ses durdurulur. Nesne kaldırılınca sesleri de durur.

Oyun durakladığında sesler mevcut konumunda duraklar ve devam eder;
`process_mode="always"` olan sesler duraklama sırasında da çalar.
Elle duraklatılmış ses, oyun devam ettirildi diye yeniden başlamaz.

Konumsal seste `max_distance` dışında ses sıfırdır. Ses eğrisi
`volume * max(0, 1-distance/max_distance) ** attenuation` biçimindedir.
`panning_distance` tam sağ/sol dengeye ulaşılacak yatay uzaklık,
`panning_strength` etki çarpanıdır; `0` merkezden çalar.
`effective_volume` ve `pan` hesaplanan değerleri okumak içindir.
Hesaplama oyun örneğine özeldir; SFML'ın global listener konumu değiştirilmez.
Ses çıkışı işletim sisteminin seçili aygıtını kullanır; hesaplanan pan/gain
ayarlanan hoparlör düzenine göre duyulur.

## Format kaynakları

[Tiled JSON](https://doc.mapeditor.org/en/stable/reference/json-map-format/),
[TMX](https://doc.mapeditor.org/en/stable/reference/tmx-map-format/) ve
[GID/çevirme bayrakları](https://doc.mapeditor.org/en/stable/reference/global-tile-ids/).

Proje kaynak kökü ve paylaşılan önbellek için `game.resources.load_map(path)` veya
`TileMap.from_tiled(path, resources=game.resources)` kullanılabilir.
## Ses grupları

```python
game.audio['Master'].volume = 80
game.audio['Music'].volume = 55
game.audio['SFX'].muted = True

game.audio.add_bus('Ambience', volume=70)
water.bus = 'Ambience'
```

Her oyun kendi `Master`, `Music` ve `SFX` gruplarını oluşturur. Oyuncular
varsayılan olarak `SFX` grubuna bağlıdır. Kendi ses seviyeleri master ve grup
seviyeleriyle çarpılır. `PositionalAudio` buna uzaklık etkisini de uygular.
Grup seviyeleri ve mute, çalmakta olan seslere yansır. Mute oynatmayı durdurmaz.

## Ses varyasyonları, yankı bölgeleri ve öncelik

### Ses varyasyonları

Bir efektin kayıtlarını `SoundCue` içinde topla. Her `play()` çağrısında
motor kayıtlardan birini ve belirtilen aralıkta bir perde değeri seçer.
Örnekte karakter her adım attığında `steps.play()` çağırır.

```python
from doku2d import SoundCue

grass_step = SoundCue(
    ['res://audio/grass-1.wav', 'res://audio/grass-2.wav'],
    pitch_range=(0.95, 1.05),
)
steps = game.add(AudioPlayer(grass_step, bus='SFX'))
steps.play()
```

### Yankı bölgeleri

Yankının duyulacağı bölgenin merkezini ve boyutunu dünya koordinatlarında
belirt. Dinleyici bölgeye girip çıktıkça efekt `fade` süresinde değişir.
`wet` yankının karışımdaki payıdır. Bu örnekte efekt `SFX` grubuna uygulanır.
Yankı kısa, belleğe yüklenmiş sesler için üretilir.

```python
from doku2d import AudioReverbZone

game.add(AudioReverbZone(position=(640, 320), size=(300, 180),
                         bus='SFX', wet=0.35, fade=0.25))
```

### Ses önceliği

Bir ses grubunda aynı anda kaç ses çalabileceğini belirle. Yüksek `priority`
değeri gerektikçe daha düşük öncelikli bir sese ayrılan yeri alır. Örneğin
uyarı sesi, grup dolduğunda ortam efektinin önüne geçebilir.

```python
game.audio['SFX'].voice_limit = 24
leaves = game.add(AudioPlayer('res://audio/leaves.wav', bus='SFX', priority=0))
warning = game.add(AudioPlayer('res://audio/warning.wav', bus='SFX', priority=10))
```

### Ses engelleme ve müzik geçişi

`occlusion_mask` sesi kesebilen çarpışma katmanlarını seçer. Dinleyiciyle
kaynak arasında bu katmandan bir gövde varsa kazanç `occluded_gain` oranıyla
çarpılır. Tamponlu sesin tizleri de azalır. Akışlı ses yalnızca kısılır.

```python
water = game.add(PositionalAudio('res://audio/water.wav', position=(500, 300),
                                 occlusion_mask=2, occluded_gain=0.35))
exploration = game.add(AudioPlayer('res://audio/explore.ogg', bus='Music',
                                    stream=True, loop=True, loop_region=(4, 28)))
combat = game.add(AudioPlayer('res://audio/combat.ogg', bus='Music', stream=True, loop=True))
exploration.play()
game.audio.crossfade_music(exploration, combat, duration=0.8)
```

`loop_region` başlangıç ve bitiş saniyelerini alır. Parça ilk kez baştan çalar,
sonraki tekrarlar belirlenen aralıkta kalır.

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
