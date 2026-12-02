# TileMap ve Tiled

[EN](tilemap.md) · [Belge dizini](indextr.md)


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
Edge Wang setleri autotile kurallarına çevrilir. [Tiled çarpışmaları](physicstr.md#tiled-çarpışmaları)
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
Bir işaretçinin dünya konumu için
`world.transform.transform_point(marker.position)` kullan.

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


## Dosya biçimleri

[Tiled JSON](https://doc.mapeditor.org/en/stable/reference/json-map-format/),
[TMX](https://doc.mapeditor.org/en/stable/reference/tmx-map-format/) ve
[GID/çevirme bayrakları](https://doc.mapeditor.org/en/stable/reference/global-tile-ids/).

Proje kaynak kökü ve paylaşılan önbellek için `game.resources.load_map(path)` veya
`TileMap.from_tiled(path, resources=game.resources)` kullanılabilir.

## Autotile

```python
from doku2d import TileSet, TileMap

tiles = TileSet("terrain.png", tile_size=(32, 32))
tiles.add_autotile("grass", range(16))
world = TileMap(tile_set=tiles)
ground = world.add_layer("Ground")
ground.paint_terrain([(0, 0), (1, 0), (2, 0)], "grass")
ground.set_terrain((1, 1), "grass")
ground.erase_cell((1, 0))
```

`range(16)` atlasın ilk 16 tile'ının aşağıdaki maskeler sırasıyla hazırlandığını
varsayar. Farklı atlas dizilimi için `{mask: tile_id}` sözlüğü verilir.
Her boyama/silmede hücre ve çevresindeki bağlantılar otomatik yenilenir.
Boş hücre `None`'dır; tile id `0` geçerli ilk döşemedir.

| Komşu | Bit |
| --- | --- |
| Kuzey | 1 |
| Doğu | 2 |
| Güney | 4 |
| Batı | 8 |
| Kuzeydoğu | 16 |
| Güneydoğu | 32 |
| Güneybatı | 64 |
| Kuzeybatı | 128 |

Varsayılan `mode="sides"` ilk dört biti kullanır; 16 bağlantı deseni vardır.
Örneğin doğu+batı bağlı tile maskesi `2+8=10`'dur.
`mode="blob"` köşeleri de kullanır. Köşe ancak ona bitişik iki kenar bağlıysa
sayılır; klasik 47 desenli blob autotile bu normalizasyonla tanımlanabilir.

```python
tiles.add_autotile("stone", {0: 20, 3: 21, 19: 22}, mode="blob", fallback=20)
```

Tanımlanmamış bir maskede `fallback` kullanılır; verilmemişse maske 0'ın tile'ı,
o da yoksa ilk tanımlanan tile kullanılır. Kurallar hazır yönlendirilmiş tile id'leri
seçer. Ayrı terrain adları birbirine bağlanmaz. Aynı tile id'lerini birden çok
terrain'e vermek otomatik çıkarımı belirsizleştirebilir; ayrı varyantlar kullan.
`tileset=...` ile başka tileset'in terrain'i seçilebilir.

Tiled edge Wang setleri `Set/Color` adlarıyla yüklenir. Tek renkli sette `Set`
kısa adı da vardır; örnekte `"Ground"` ve `"Water"` bunlardır. Bu, ikili
komşuluk eşlemesidir; bütün çok renkli corner/mixed Wang geçiş çözücüsü değildir.
Corner/mixed setler parser verisinde korunur; runtime blob kuralları elle verilebilir.
Başlangıçtaki Tiled hücreleri kuralın tile id'lerine uyuyorsa boyanan alanın
komşuları olarak tanınır. `layer.update_terrain("Water")` mevcut hücrelerin
tamamını o kurala bağlayıp yeniler. Kuralı değiştirince `update_terrain()` ile
önceden bağlanmış hücreler yeniden seçilebilir.

## Animasyonlu autotile

Autotile'ın seçtiği tile id'ye normal bir tile animasyonu tanımlanır:

```python
tiles.add_autotile("water", range(16))
for mask in range(16):
    tiles.add_animation(mask, [mask, mask + 16, mask + 32], fps=5)

water = world.add_layer("Water")
water.paint_terrain([(4, 2), (5, 2), (5, 3)], "water")
```

Bu atlas üç satırdan, her satırda aynı 16 bağlantı varyantından oluşur.
Önce komşuluğa göre tile id seçilir, sonra onun animasyon karesi çizilir.
`durations=[.1,.2,.1]` ile karelere ayrı saniye süreleri de verilebilir.
Tiled'ın animasyon tanımları aynı sisteme çevrilir.

Animasyon haritanın ortak zamanını kullanır: komşu eklemek, silmek veya yeni
hücre boyamak animasyonu başa döndürmez. Oyun durakladığında harita animasyonu
da durur. Animasyonlu autotile da normal tile gibi çarpışma metadata'sı taşıyabilir;
çarpışma bağlantı varyantı değişince yenilenir, görsel kare değişiminde yeniden kurulmaz.
Aynı `TileMapStream` içindeki parçalar zamanı paylaşır. Yeni parça yüklendiğinde
animasyon mevcut kareden devam eder.
