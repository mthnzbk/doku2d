# Grafik, kamera ve efektler

[EN](graphics.md) · [Belge dizini](indextr.md)

**Bir resmi nasıl çizerim?** PNG'yi `assets/` içine koy ve `Sprite` oluştur.
Bu örneği başlangıç projesinin `main.py` dosyasında çalıştırabilirsin.
Sprite sheet için `hframes`, `vframes` ve `frame` kullanabilir veya bir
kırpma dikdörtgeni ya da atlas bölgesi seçebilirsin.
[Animasyon](animationtr.md) · [Atlas aracı](projecttr.md)

```python
from doku2d import Game, Sprite

game = Game.from_project()
player = game.add(Sprite('res://player.png'))
player.position = (120, 140)
game.run()
```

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

Canvas ekran koordinatlarını kullanabilir veya parallax uygulayabilir.
Birbirini örten nesneleri aynı Canvas'ta aynı `z_index` değeriyle çiz ve
`y_sort_offset` ile sıralama noktasını ayaklarına taşı. Motor uyumlu sprite
çizimlerini gruplayıp kamera dışındaki çizimleri eler. Karşılaştırmak için
`game.batching` ve `game.culling` ayarlarını kullan. Ekrana giriş ve çıkışı
`ScreenNotifier` ile izle. Piksel çizimlerini `game.world.pixel_snap = True`
ile hizala. [Çalışma zamanı ve F3](runtimetr.md#motorun-debug-katmanı)


## Particles

```python
from doku2d import Particles

smoke = game.add(Particles.smoke(position=(200, 400)))
sparks = game.add(Particles.sparks(position=(200, 400)))
sparks.burst()
rain = game.add(Particles.rain(position=(500, 0), amount=180))
```

Hazır ayarlar normal bir `Particles` döndürür; özellikleri sonradan değişebilir.
`Particles.sparks` bir defalık, başlangıçta kapalıdır; `burst()` veya `restart()` ile
başlatılır. Duman ve yağmur sürekli başlar. Constructor seçenekleri preset'in
varsayılan amount/lifetime/emitting değerlerini değiştirebilir.

```python
p = game.add(Particles(amount=80, lifetime=1.2, one_shot=True, emitting=False))
p.direction = (0, -1)
p.spread = 110
p.initial_velocity = (90, 220)
p.gravity = (0, 300)
p.scale_range = (1, 4)
p.color = (255, 210, 120)
p.end_color = (230, 70, 20, 0)
p.explosiveness = 1
p.restart()
```

| Özellik | Anlamı |
| --- | --- |
| `amount` | En fazla canlı parçacık sayısı (1–10000). |
| `amount_ratio` | 0–1 yoğunluk çarpanı. |
| `lifetime`, `randomness` | Saniye cinsinden ömür ve 0–1 arası ömür değişkenliği. |
| `one_shot`, `emitting` | Bir çevrim veya sürekli yayılım; yeni üretimi açıp kapama. |
| `explosiveness` | 0 eşit aralıklı, 1 anında toplu yayılım. |
| `direction`, `spread` | Yön ve toplam açı genişliği (derece). |
| `initial_velocity` | Piksel/saniye alt/üst hız aralığı. |
| `gravity`, `damping` | İvme ve üstel sönüm. |
| `scale_range`, `end_scale` | Başlangıç yarıçapı (piksel) ve ömür sonu boyut çarpanı. |
| `rotation_range`, `angular_velocity` | Derece ve derece/saniye aralıkları. |
| `color`, `end_color` | Ömür boyunca renk/alpha geçişi. |
| `texture`, `blend_mode` | İsteğe bağlı Texture/dosya ve alpha/add harmanlama. |
| `speed_scale`, `seed` | Simülasyon hızı ve rastgelelik tohumu. |

Dokulu parçacıkların en-boy oranı korunur; boyut, uzun kenarın yarısını belirtir.

`color_ramp=[(0, Color(...)), (.5, Color(...)), (1, Color(...))]` ara renkler sağlar.
`emission_shape`: `point`, `box`, `circle`; `emission_size` kutu boyutları,
`emission_radius` dolu daire yarıçapıdır. Yerel yayılım şekli nesnenin dönüşümüyle
başlar. `local_coords=False` varsayılandır: doğmuş parçacıklar kaynak hareket edince
onunla sürüklenmez. True olduğunda kaynakla birlikte dönüşürler; gravity de yereldir.
Canlı parçacık varken koordinat modu değiştirmek için önce `clear()` kullan.

`emitting=False` yeni üretimi keser, mevcut parçacıklar yaşamaya devam eder.
`clear()` mevcut parçacıkları temizler. `restart(clear=True)` çevrimi sıfırlar;
`burst(count=None)` kapasite kadar parçacığı anında ekler.
Son parçacık bittiğinde ve üretim durduğunda `finished()` bir kez yayılır.
`finished.connect(p.destroy)` tek kullanımlık efektin kaldırılmasını sağlayabilir.
`alive_count` canlı sayıdır. Sistem CPU tabanlıdır ve varsayılan olarak oyunla duraklar.

## Işıklandırma ve ortam rengi

```python
from doku2d import CanvasModulate, PointLight, DirectionalLight, LightOccluder

game.add(CanvasModulate(color=(45, 55, 75)))
lamp = game.add(PointLight(position=(250, 200), radius=260,
                           color=(255, 200, 135), energy=1.4, shadow=True))
game.add(DirectionalLight(direction=(.6, 1), energy=.15, shadow=True))
game.add(LightOccluder.from_body(wall))
```

Işık, ortam rengi ve engeller aynı Canvas içinde etkileşir. Varsayılan world Canvas
üzerindeki ışık HUD'ın ayrı Canvas'ını değiştirmez. `canvas.ambient=(r,g,b)` ortam
rengini doğrudan ayarlar; CanvasModulate bunu ayrıca çarpar. Alpha, Canvas'ın
saydamlığını da etkiler. `canvas.lighting=False` o Canvas'ın ışık/ortam geçişini kapatır.
Işık bulunmayan, beyaz ortamlı Canvas normal doğrudan çizim yolunu kullanır.
Aynı order'daki Canvas'lar kayıt sırasıyla ayrı yüzey olarak çizilir; kendi içlerinde
nesneler z_index ile sıralanır. HUD'ın order'ını dünyadan yüksek tut.

`PointLight`: `radius`, `falloff`, `color`, `energy`, `enabled`, `shadow`, `offset`,
`texture_scale`, `texture`. Varsayılan doku dairesel, yumuşak bir ışık düşüşüdür;
özel doku da verilebilir. Konum, dönüş ve ölçek ışığa uygulanır. `target=player`
verilirse dönüşümü hedefe göre hesaplanır; ek position/offset yereldir.
`DirectionalLight`: `direction`, `shadow_length` (`max_distance` aynı ayarın kısa
uyumluluk adıdır); konumdan bağımsızdır. Rotation yönünü döndürür.

```python
blocker = game.add(LightOccluder(
    points=[(-30, -40), (30, -40), (30, 40), (-30, 40)],
    position=(400, 250)))
```

`LightOccluder.points` yerel noktaları, `closed=False` açık çizgiyi tanımlar.
`target=wall` ile hedefin dönüşümünü izler. `from_body` Box, Circle, Polygon veya
Segment geometrisini alır; şekil sonradan değiştirilirse occluder'ı da güncelle.
`enabled=False` gölgeyi kapatır. Hedefi oyundan kaldırılmış engel/ışık çizime katılmaz.
Işığın kaynağı kapalı bir engelin içindeyse o noktasal ışık engellenir.

`canvas.light_mask`, `light.light_mask`, `occluder.light_mask` 32-bit maskelerdir.
Işık yalnızca eşleşen Canvas ve engelleri kullanır. Fizik maskelerinden bağımsızdır;
çarpışma gövdesi kendiliğinden ışık engellemez, occluder eklemek gerekir.

Bu sürüm keskin çokgen gölgeleri üretir: noktasal ışıkta görünürlük ışınları,
yönlü ışıkta uzatılmış gölge çokgenleri kullanılır. Normal map, SDF, yumuşak gölge,
HDR/bloom bu API'nin parçası değildir. Renkler standart 8-bit ışık yüzeyinde birleşir.
Aydınlatma SFML/OpenGL shader desteği gerektirir; yüzeyler pencere boyutuna göre
yenilenir ve yeniden kullanılır.

CanvasModulate uyumluluk adı korunur; AmbientLight, DayNightCycle ve gerçek CanvasGroup
kullanımı için [runtime rehberine](runtimetr.md) bakın.
## Kendi shader'ını kullanma

`assets/shaders/tint.frag`:

```glsl
uniform sampler2D u_texture;
uniform vec4 tint;

void main() {
    vec4 pixel = texture2D(u_texture, gl_TexCoord[0].xy);
    gl_FragColor = pixel * gl_Color * tint;
}
```

```python
from doku2d import Color, ShaderMaterial

material = ShaderMaterial('res://shaders/tint.frag')
sprite.material = material
material.set_shader_parameter('tint', Color(255, 140, 100))
```

Bir materyali `Sprite`, `AnimatedSprite`, `TileMap`, `CanvasGroup` veya başka
bir çizilebilir nesnenin `material` alanına verebilirsin. Özel çizim kodunda
`render(target, states)` ile gelen `states` değerini SFML çizim çağrısına aktar.
`material = None` normal çizime döner. Aynı materyali paylaşan nesneler aynı
parametreleri görür. Bağımsız parametreler için ayrı materyal oluştur.

`game.world.material = material` efekti aydınlatmadan sonra tüm dünya
katmanına uygular. Ayrı HUD katmanı normal kalır. `CanvasGroup.material`
grup tint ve saydamlığı birleştirildikten sonra çalışır. Bu iki kullanım ek
çizim yüzeyi gerektirir. UI açılır menüleri katman sonrası çizilir ve kendi
kontrollerinin materyalini kullanır.

Shader kodu SFML/OpenGL uyumlu GLSL kullanır. `u_texture` mevcut çizim
dokusuna otomatik bağlanır. Başka bir sampler adı için `texture_uniform`
verebilir, dokusuz shader için `texture_uniform=None` kullanabilirsin.
`vertex='res://shaders/move.vert'` isteğe bağlıdır. Dosya yerine GLSL metni
vermek için `ShaderMaterial.from_source(...)` kullan.

## Şekille maskeleme

Kırpmak istediğin sprite veya UI grubuna bir maske ata. Maskenin içi görünür
kalır. Örneğin 64 × 64 boyutundaki bir profil resmini daireyle kırpmak için
merkezi resmin kendi koordinatlarında belirt.

```python
from doku2d import CircleMask, PolygonMask, TextureMask

portrait.mask = CircleMask(center=(32, 32), radius=32)
```

Düzensiz bir kenar için poligon noktaları verebilirsin. Yumuşak kenar için
bir PNG'nin alfa kanalını kullanabilirsin. Tam saydam pikseller çizimi gizler,
kısmen saydam pikseller çizimin opaklığını azaltır.

```python
chest_contents.mask = PolygonMask([(4, 4), (44, 4), (40, 20), (8, 20)])
panel.mask = TextureMask('res://ui/panel-mask.png')
```

Maske hedefle birlikte hareket eder. Bir gruba atandığında maskeyi tüm grup
paylaşır. Kırpmayı kaldırmak için `mask = None` ata.

## 2D yüzey yansımaları

Yansımayı göstermek istediğin alanı dünya koordinatlarında belirt. `rect`
sırasıyla sol üst köşeyi ve genişlik ile yüksekliği alır. Dikdörtgenin üst
kenarı yansıma çizgisidir. `sources` yansıyacak çizim katmanlarını seçer.

```python
from doku2d import ReflectionSurface

pond = game.add(ReflectionSurface(
    rect=(320, 180, 240, 96),
    sources=[actors],
    opacity=0.35,
    wave_strength=2,
))
```

Örnekte `actors`, gölette görünmesi istenen karakterlerin çizildiği `Canvas`.
Yansıma yalnızca göletin dikdörtgeni içinde görünür. Durgun su veya ayna için
`wave_strength=0` kullan. `opacity` değeri 0 ile 1 arasında yansımanın
saydamlığını ayarlar. Dalga etkisi shader desteği gerektirir. Yansıma, seçili
dünya katmanlarının çizimini yeniden yapar. Yalnızca gerekli katmanları seç.

## Yüzey izleri

İz katmanını zeminin üstünde ve karakterlerin altında çizilecek şekilde
yerleştir. Bir ayak yere bastığında izin görselini, dünya konumunu ve dönüşünü
belirt. `lifetime` izin kaç saniye kalacağını, `fade` ise kaybolmadan önce
kaç saniye boyunca solacağını belirler.

```python
from doku2d import DecalLayer

footprints = game.add(DecalLayer(limit=200))
footprints.stamp('res://effects/footprint.png', position=foot_position,
                 rotation=foot_angle, lifetime=4, fade=0.5)
```

İzin konumu bırakıldığı yerde sabit kalır. Katman `limit` değerine ulaştığında
yeni iz için en eski iz kaldırılır. Süresiz bir iz için `lifetime=None` ver.
