# Ses

[EN](audio.md) · [Belge dizini](indextr.md)

Örnekleri WAV veya Ogg Vorbis ile deneyebilirsin. Ses dersinde Python ile
bir WAV dosyası üretiyoruz. [Ses dersi](tutorials/tr/tutorialtr6.md)

Önce bir kısa efekt çal. Bu sayfadaki örneklerde `game`, varlık klasörü ayarlanmış `Game` örneğidir.

## Ses çalma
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
