# Animasyon ve hareket

[EN](animation.md) · [Belge dizini](indextr.md)

**Sprite karelerini nasıl oynatırım?** Karelerin boyutunu belirt, bir klip tanımla ve `play()` ile başlat.

## Sprite animasyonu

```python
from doku2d import AnimatedSprite

sprite = AnimatedSprite("hero.png", frame_size=(32, 32))
sprite.add_animation("idle", [0, 1], fps=4)
sprite.add_animation("walk", [2, 3, 4, 5], fps=10)
sprite.add_animation("hit", [6, 7], fps=12, loop=False)
sprite.play("idle")

# Bir fizik gövdesinin görseli olarak:
player.sprite = sprite
# Bağımsız görselse: game.add(sprite)
```

Kare numaraları sprite sheet üzerinde soldan sağa, yukarıdan aşağıya sayılır.
`sprite.frame` seçili animasyon içindeki sıra numarasıdır.
Aynı animasyonu tekrar `play("walk")` ile seçmek kareyi sıfırlamaz; bu yüzden
hareket kodunda her adımda çağrılabilir. `pause()` konumu korur, `stop()` ilk
kareye döner. `speed_scale`, `play(..., speed=-1, from_end=True)`, `flip_h`,
`flip_v`, `offset`, `scale` desteklenir.
`play("walk_east", preserve_phase=True)` iki döngülü klip arasında
geçerken döngüdeki ilerlemeyi korur.
`animation_changed`, `frame_changed`, `animation_looped`, `animation_finished`
parametresiz sinyallerdir. Döngüsüz animasyon bitiş sinyalini bir kez yayar.

Bir kareye ayak sesi, toz veya benzeri bir olay bağlayabilirsin:

```python
sprite.add_animation("run_south", [0, 1, 2, 3], fps=10,
                     markers={1: "footstep", 3: ("footstep", "dust")})
sprite.marker_reached.connect(on_marker)  # on_marker(marker, animation, frame)
```

İşaret numarası klip içindeki sıfır tabanlı kare sırasıdır. Oynatma bir
güncellemede birkaç kareyi geçse bile bütün işaretler geçiş sırasıyla yayılır.
Döngü konumunu koruyarak başka klibe geçmek, o konumdaki işareti tekrar yaymaz.

Alternatif tanım: `sprite.sprite_frames = {"walk": Animation((0, 1, 2), 10, True)}`.
`Animation` aynı paketten içe aktarılır; `sprite_frames` salt okunur görünüm döndürür.
Bir gövdeye verilen sprite ayrıca `game.add` ile kaydedilmez; konumu gövdeye göredir.
Gövde animasyonu ve çizimi otomatik ilerletir. Duraklatınca animasyon da durur.

### Üstten görünümlü karakterler

Yönlü klipleri ekledikten sonra mevcut gövdeye bağla:

```python
player.sprite = sprite
motion = sprite.follow_motion(player, directions=8)
```

Klip adları `idle_south`, `run_east` ve `run_north_east` biçimindedir.
`directions=4` ana yönleri, `directions=8` çaprazları da seçer. Bir yönün
klibi eksikse `idle` veya `run` gibi yönsüz klip kullanılabilir. Özel adlar
için `idle="stand"` ve `run="walk"` ver.

Karakter ilk olarak güneye bakar. Durunca `motion.facing` son hareket yönünü
korur. Koşarken yön değişince yeni klip aynı döngü konumundan oynar. Bu
seçim, klipleri otomatik aynalamaz. `navigate_to()` ile hareket eden NPC’ler
aynı şekilde bağlanır.


## Tween

```python
tween = self.create_tween()
tween.tween_property(self, "position", (500, 200), 1, ease="out_cubic")
tween.parallel().tween_property(self, "scale", (1.5, 1.5), 1)
tween.tween_interval(.2)
tween.tween_callback(self.arrived)
```

`Entity.create_tween()` nesnenin oyununa kaydeder ve ona bağlar.
`game.create_tween()` bağımsız tween oluşturur. Nesne kaldırılınca bağlı tween
kesilir; normal tamamlanmada tween otomatik kaldırılır. Yeniden kullanmak için
kaldırılmadan önce `tween.auto_remove=False` ayarla.
Otomatik kaldırılmış veya öldürülmüş tween yerine yeni bir tween oluştur.

Adımlar varsayılan sıralıdır. `parallel()` sonraki adımı mevcut adımla birlikte
başlatır. `set_parallel(True)` varsayılanı paralel yapar; `chain()` yeni bir grup açar.
Paralel grup en uzun adımı tamamlanınca biter.

```python
tween = game.create_tween().set_loops()  # sonsuz; set_loops(3) toplam üç tur
tween.tween_property(lamp, "energy", 1.8, .8, ease="in_out_sine")
tween.tween_property(lamp, "energy", .7, .8, ease="in_out_sine")
```

`tween_property` bir `PropertyTweener` döndürür:
`set_delay(seconds)`, `set_ease(name)`, `from_(value)`, `from_current()` ve
`as_relative()` ile ayarlanabilir. Başlangıç değeri adım gerçekten başlayınca
okunur; döngüler aynı yakalanmış başlangıç değerlerini kullanır, kendiliğinden
birikmez. `as_relative()` hedefi başlangıç değerine ekler.

Sayı, Vector2, eşit uzunluklu sayısal tuple/list ve Color geçişleri desteklenir.
`"position:x"` / `"position.x"` gibi alt özellikler de yazılabilir; kopya döndüren
Vector2 property'leri kök nesneye geri atanır. Bool gibi diğer değerler adım
sonunda değiştirilir. Easing overshoot yaparsa sayısal setter'ın sınırları da geçerlidir.

Easing adları: `linear`, `in_sine`, `out_sine`, `in_out_sine`; aynı in/out/in_out
önekleriyle `quad`, `cubic`, `quart`, `quint`, `expo`, `back`, `bounce`, `elastic`.
Özel callable da verilebilir. `tween.set_ease(...)` sonraki adımların varsayılanıdır.

`pause()`, `play()`, `stop()`, `restart()`, `kill()` ve `speed_scale` vardır.
`stop()` başa döner ama hedef özelliklerini anında geri yazmaz; `play()` yeniden
ilerletir. `kill()` iptal eder ve kaldırır; `finished` yaymaz.
`finished()`, `step_finished(index)` ve `loop_finished(completed_loops)` sinyalleri
vardır. Sonsuz döngü sıfır süreli olamaz.
Tween kare güncellemesinde ilerler; varsayılan olarak oyunla duraklar. Bağlı tween,
sahibinin `process_mode` ve işlenebilirlik durumunu kullanır; bağımsız tween'in
`process_mode="always"` olması duraklatılmış menü geçişleri için kullanılabilir.

## AnimationPlayer ve Timeline

Sprite'ın kare animasyonları `AnimatedSprite` üzerindedir. Birden fazla nesnenin
özelliğini ortak zaman çizelgesinde yönetmek için `Timeline` kullanılır:

```python
from doku2d import AnimationPlayer, Timeline

clip = Timeline(3, loop=True)
clip.property(crate, "position", [(0, (100, 200)), (1.5, (400, 200)), (3, (100, 200))],
              ease="in_out_sine")
clip.property(crate, "rotation", [(0, 0), (3, 360)])
clip.call(1.5, sparks.burst)
clip.signal(2, my_signal, "cue")

player = game.add(AnimationPlayer())
player.add_animation("crate", clip)
player.play("crate")
```

Hedefler doğrudan Python nesnesidir; sahne yolu veya root gerekmez.
`Timeline(length=None)` son anahtardan süreyi hesaplar. Anahtar zamanları saniye,
benzersiz ve negatif olmayan değerlerdir. `interpolation="step"`, görünürlük gibi
kesikli özellikler için kullanılabilir. İlk anahtardan önce ilk değer, son anahtardan
sonra son değer tutulur. Boş, döngüsüz bir çizelge sıfır sürede tamamlanabilir.

`play(name)` baştan başlatır; `play_backwards(name)` sondan ters oynatır.
`pause()` / `resume()` mevcut konumu korur; `stop(reset=True)` ilk kareyi uygular.
`seek(seconds)` özellikleri günceller ama çağrı/sinyal anahtarlarını tetiklemez.
İstenirse `seek(..., events=True)` geçilen olayları yayar; `update=False` yalnızca
oynatma konumunu değiştirir. `speed_scale` hız çarpanıdır, negatif de olabilir.

`playback_position` saniye cinsinden oynatma konumudur; `position` normal Entity
konumudur. `animation`, `playing`, `animations` okunabilir. Sinyaller:
`animation_started(name)`, `animation_finished(name)`, `animation_looped(name)`.
Döngülü klipte finished yerine looped yayılır. Bir karede birden fazla anahtar veya
döngü geçilirse olaylar atlanmaz. Varsayılan olarak oyunla duraklar.
Aynı özelliği aynı anda hem Tween hem Timeline ile yönetmekten kaçın.


## Eğri rota

`Path2D` kontrol noktalarını yumuşak bir eğriye dönüştürür. `PathMotion`
hedefi rotanın uzunluğu boyunca dünya birimi/saniye cinsinden verilen hızda
ilerletir.

```python
from doku2d import Path2D, PathMotion

route = Path2D([(32, 64), (160, 48), (240, 96)])
game.add(PathMotion(camera, route, speed=80, mode='ping_pong'))
```

Bir kez gitmek için `mode='once'`, rotayı baştan almak için `mode='loop'`
kullan. Kesintisiz döngü için rotayı `closed=True` ile oluştur. Hareket eden
nesneyi rotanın yönüne çevirmek için `face_motion=True` ver. `sample(distance)`
ile rotayı bir nesneye bağlamadan da bir dünya konumu alabilirsin.
