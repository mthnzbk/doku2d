# Canvas, ortam rengi, kaynaklar ve kayıt

[EN](runtime.md) · [Belge dizini](indextr.md)

**Bir bölümü nasıl tek seferde kapatırım?** Bölüm nesnelerini bir kapsamda
topla. Kapsam kapanınca motor içindekileri kaldırır.

```python
from doku2d import Entity, Game

game = Game()
level = game.create_scope()
actor = level.add(Entity('Actor'))
level.close()
assert actor.game is None
```

Çalışan örnek: `python -m doku2d run --project examples/starter_project`.
Saat sürgüsü gece-gündüz rengini, diğer sürgü HUD grubunun saydamlığını değiştirir.
F5/Kaydet ilerlemeyi kaydeder; F9/Yükle geri getirir.

## CanvasGroup

```python
from doku2d import CanvasGroup, Panel, Label

group = game.add(CanvasGroup(canvas=game.ui.canvas))
group.position = (24, 18)
panel = group.add(Panel())
panel.size = (400, 90)
label = group.add(Label(text="Merhaba"))
label.position = (16, 16)
group.opacity = .5
```

Görseller önce tek saydam yüzeyde birleşir; `opacity` ve `color` o sonuca bir kez
uygulanır. Üst üste binen parçalar tek tek yarı saydam çizilmiş gibi koyulaşmaz.
Üyeler normal Game nesneleridir; yeni bir SceneTree/Node/parent API'si yoktur.
Üyeleri ayrıca game.add ile eklemek gerekmez. Grubun konum/dönüş/ölçeği üyelerin
yerel dönüşümüne uygulanır. Üyeler aynı Canvas'ı paylaşır ve kendi içlerinde
z_index ile sıralanır; grubun z_index değeri bütün yüzeyin dış sırasıdır.

`group.members` salt okunur tuple, `remove(member)` gruptan ayırma,
`remove(member, free=True)` ayrıca oyundan kaldırmadır. Ayırma yerel koordinatları
korur. Grup kaldırılınca kaydettiği üyeler de kaldırılır. `visible=False` üyeleri
çizimden ve GUI hedeflemesinden çıkarır; yalnızca opacity=0 yapmak girdi kapatmaz.
`member_added(member)` / `member_removed(member)` sinyalleri vardır.

Gruplar bağımsız görseller içindir. İç içe grup, fizik gövdesi, harita, ışık veya
ses nesnesi gruba eklenmez. Fizik yerleşimini grup dönüşümüyle görselden ayırıp
bozmamak için bu durumlar açık hata verir. Popuplar ayrı UI katmanında çizilir.
Yüzey pencere boyutunda önbelleklenir ve yeniden boyutlandırmada yenilenir;
eski etkisiz fit_margin/clear_margin/use_mipmaps ayarları kaldırıldı.

## AmbientLight ve DayNightCycle

`AmbientLight`, eski `CanvasModulate` adının açıklayıcı karşılığıdır; iki ad da aynı
sınıfı gösterir. Ortam rengini aynı Canvas içindeki görsellere uygular. Varsayılan
world üzerindeki ortam, ekran Canvas'ındaki HUD'ı etkilemez.

```python
from doku2d import AmbientLight, DayNightCycle

ambient = game.add(AmbientLight(color=(45, 55, 80)))
# Basit bir geçiş:
t = ambient.create_tween()
t.tween_property(ambient, "color", (255, 255, 255), 3)
```

Doğrudan gece-gündüz döngüsü için ayrı AmbientLight eklemek gerekmez:

```python
cycle = game.add(DayNightCycle(day_length=180, time=8))
cycle.time = 23       # saat, 0–24 aralığına sarılır
cycle.day_length = 90 # gerçek saniye / oyun günü
cycle.pause()
cycle.resume()
```

Gece, şafak, gündüz ve gün batımı renkleri hazırdır. `colors` ile değiştirilebilir:

```python
cycle.colors = [(0, (25, 35, 65)), (6, (220, 160, 130)),
                (12, (255, 255, 255)), (18, (220, 145, 110)),
                (24, (25, 35, 65))]
```

Saatler benzersiz olmalı, 0 ve 24 bulunmalı ve bu iki renk eşit olmalıdır.
Geçişler lineerdir. `day` tamamlanan gün sayısı, `speed_scale` hız çarpanı,
`playing` oynatma durumudur. `phase`: night/dawn/day/dusk.
`time_changed(hour)`, `day_changed(day)`, `phase_changed(phase)` sinyalleri vardır.
`enabled=False` renk etkisini kapatır; saati durdurmak için pause kullanılır.
Varsayılan olarak oyun duraklayınca döngü de durur. `process_mode="always"`
olduğunda duraklamada da devam eder.

Aynı Canvas'a birden fazla ortam rengi eklenirse renkler çarpılır. Gündüz-gece
ışığını tekrar çarpmak istemiyorsan tek DayNightCycle kullan.

## Kaynak yönetimi

Her Game kendi `Resources` nesnesini taşır; `Resource` eski uyumluluk adıdır.

```python
game = Game(project_root=project_dir, asset_root="assets")
texture = game.resources.get_texture("res://hero.png")
font = game.resources.get_font("fonts/ui.ttf")
sound = game.resources.get_sound("click.wav")
world = game.add(game.resources.load_map("level.tmj", collisions=True))
```

Normal göreli yollar ve res://, asset_root'a göre çözülür. Mutlak yollar da kabul
edilir. `resolve(path)` çözülen yolu verir. Aynı dosya için Texture/Font/SoundBuffer
önbellekte paylaşılır; oyuncunun çalma durumu veya TileMap hücreleri paylaşılmaz.
`get_map` önbellekteki parser verisinin kopyasını, `load_map` yeni bir TileMap'i
verir. Haritalar aynı atlas dokusunu kullanır. Tiled görsel yolları ilgili TMX/TSX
konumuna göre çözülmeye devam eder.

Sprite/AnimatedSprite yol girdileri Game'e eklenince bu cache'e bağlanır:

```python
sprite = Sprite("res://hero.png")
game.add(sprite)
```

Kaydı yapılmadan önce doku None olabilir. Bir fizik gövdesinin sprite'ı da otomatik
bağlanır. Kayıttan önce boyut/kare doğrulaması gerekiyorsa `resources=game.resources`
constructor parametresi veya önceden yüklenmiş Texture verilebilir.
TileSet/TileMap da resources parametresi kabul eder. Harita dosyasının yolunu Game
asset kökünden çözmek için `resources.load_map` veya
`TileMap.from_tiled(path, resources=game.resources)` kullan.

Partikül ve PointLight özel dokuları da kayıtta cache'e bağlanır. Native Texture
vermek her zaman mümkündür. GUI'nin varsayılan Noto Sans fontu motorla ve OFL
lisansıyla gelir; sistem fontuna bağımlı değildir ve aynı cache üzerinden yüklenir.

`read_bytes()` ve `is_file()` hem varlık klasörleriyle hem şifreli paketlerle
çalışır. `get_text`, `get_json`, `preload(*paths)`, `unload(path)`, `clear()` ve `cache_info`
vardır. JSON/map sonuçları bağımsız kopyalardır. Unload, halen kullanılan Texture
örneklerini bozmaz; sonraki yüklemede yeni örnek oluşturur. Game kapanınca cache
temizlenir. Uzun müziklerin stream oynatımı ayrı ses örnekleri kullanır.

Kare döngüsünü bekletmeden bir sonraki bölümün kaynaklarını hazırla:

```python
game.resources.preloads_per_frame = 2
loading = game.resources.preload_async("res://tiles.png", "res://level.tmj")
# update() içinde loading.progress ile yükleme göstergesini güncelle.
# loading.done olduğunda loading.errors boşsa kaynaklar kullanıma hazırdır.
```

`Game.update()` hazırlanan kaynakları kare bütçesiyle önbelleğe alır. Dokular
arka planda çözülür ve oyun iş parçacığında ekran kartına aktarılır. Aynı kaynağı
isteyen eşzamanlı ön yüklemeler hazırlığı paylaşır. `errors`, başarısız veya
iptal edilen kaynakların mutlak yollarını hatalarıyla eşler. Tek başına
`Resources` kullanırken oyun iş parçacığından `update_preloads()` çağır.

## Kayıt ve ayarlar

```python
game.saves.save("slot1", {"version": 1, "score": 12,
                          "position": list(player.position),
                          "hour": cycle.time, "day": cycle.day})
data = game.saves.load("slot1", default={"score": 0})
```

SaveStore JSON slotları kullanır. Önce geçici dosya yazılıp flush/fsync yapılır,
sonra aynı dizinde atomik replace uygulanır. Geçersiz veri eski kaydı değiştirmez.
Bozuk JSON `SaveError` verir; eksik dosya default değerini döndürür.
`exists`, `list_slots`, `delete` de vardır. Slot adı harf/rakam/alt çizgi/tire olabilir;
dizin geçişi kabul edilmez. Native motor nesneleri yerine JSON verisi kaydet.
Sürüm/migration şeması oyunun sorumluluğudur; örnek version alanını kontrol eder.

```python
game.settings["music_volume"] = 65
game.settings["controls"] = {"jump": "space"}
game.settings.save()  # veya Game kapanırken otomatik flush
```

Settings bir MutableMapping'dir; iç içe sözlük değişiklikleri de kapanışta fark edilir.
Sadece okumak yeni dosya oluşturmaz. Geçerli ayar verileri settings.json'a yazılır.
İlerleme slotlarını settings'ten ayrı tut.

`[preferences].persist = true` iken ayar dosyası bozuksa oyun varsayılan ayarlarla
açılır ve günlüğe uyarı yazar. Yeni ayarlar kaydedilmeden önce eski dosya,
kayıt dizinindeki `settings-invalid-*.json.bak` dosyasına kopyalanır.

Varsayılan klasör uygulama app_id'sine göre kullanıcı veri dizinindedir:
Windows LocalAppData, macOS Application Support, Linux XDG_DATA_HOME veya
~/.local/share altında doku2d/app_id. `game.saves.root` gerçek klasörü verir.
`Game(save_dir=...)` ile açık klasör seçilebilir. Yol göreliyse project_root'a göredir.
Örneğin yerel .user-data klasörü kullanır; oluşturulan yeni şablon varsayılan OS
kullanıcı dizinini kullanır. Kayıt dosyaları dağıtım ZIP'ine alınmaz.


## Bölüm ömrü ve mantıksal çözünürlük

`EntityScope` bir bölümün nesnelerini ve bağlantılarını birlikte toplar. Aynı anda
birden fazla kapsam açık olabilir.

```python
level = game.create_scope()
level.add(tile_map)
level.add(player)
level.connect(player.defeated, on_defeat)
level.defer(start_wave)
# Bölümden çıkarken:
level.close()
```

Kapsamdaki bir nesnenin ekleme, güncelleme veya olay işleme kodu `game.add`
çağırırsa yeni nesne aynı kapsama girer. Dışarıdan eklerken `level.add` kullan.
Kapanış bekleyen nesneleri ve gecikmeli işleri iptal eder, `level.connect` ile
kurulan bağlantıları koparır ve kayıtlı üyeleri kaldırır. Oyun boyunca kalacak
nesneleri kapsam dışına ekle veya `persistent=True` kullan. `game.replace`
başarılı olduğunda giden kapsamlar da kapanır.

```python
game = Game(size=(320, 180), window_size=(960, 540), scale_mode="fit")
world_point = game.window_to_world(mouse_pixel)
if world_point is not None:
    tile = tile_map.world_to_map(world_point)
```

`size` oyun ve arayüzün çizim çözünürlüğüdür. `window_size` fiziksel pencere
boyutudur. `fit` en-boy oranını korur ve boş kenar bırakır. `integer` yeterli
alan varsa tam sayı katıyla büyütür, küçük pencerelerde orantılı küçültür.
`stretch` pencereyi doldurur. `window_to_screen` mantıksal ekran noktasını,
`window_to_world` kamera dönüşümü uygulanmış dünya noktasını verir. Boş kenarda
ikisi de `None` döndürür. Ters yönde `screen_to_window` ve `world_to_window`
kullanılır. Dünya dönüşümlerine isteğe bağlı `canvas` verilebilir.

TileMap görünür parçaların çizim verisini saklar. Animasyon karesi değiştiğinde
ilgili görünür parçalar yenilenir. Yalnızca ortam rengi kullanılan Canvas, ışık
biriktirme yüzeyine ihtiyaç duymaz.

### Piksel ızgarasına hizalama

Piksel çizimleri bulunan katmanda hizalamayı aç. `integer` ölçekleme, pencere
yeterince büyük olduğunda her mantıksal pikseli tam sayı katıyla büyütür.

```python
game.world.pixel_snap = True
game.scale_mode = 'integer'
```

Motor, dönmeyen kameranın görünümünü ve çizim başlangıç noktalarını mantıksal
piksellere hizalar. Fizik, çarpışma ve kamera takibi kesirli konumlarla çalışır.
Dönmeyen bir görünümde uyumlu sprite'lar gruplu çizilmeye devam eder.
HUD kendi `Canvas` ayarını kullanır.

### Bölüm kaynakları ve asenkron akış

Bölüm içinde eklenen nesnelerin yüklediği varlıklar o bölümle ilişkilendirilir.
Hazırlığı elle yapmak için `scope.preload(...)` veya `scope.preload_async(...)`
kullan. Son kullanan bölüm kapanınca önbellek girdisi kaldırılır. Başka bir
bölümün veya oyunun genelinde yüklenen ortak varlıklar önbellekte kalır.

```python
scope.preload('res://ui/door.png')

async def open_door():
    await game.wait(0.5)
    args, kwargs = await game.wait_signal(button.pressed)
    door.open()

scope.spawn(open_door())
```

`game.spawn(...)` görevi oyun ömrüne, `scope.spawn(...)` ise açık bölüme bağlar.
Kapsam kapanınca bekleyen görev iptal edilir. Bu görevler ana oyun döngüsünde
ilerler. Dosya hazırlığı için `preload_async` işçileri kullanılabilir.

`game.time_scale = 0.5` dünyayı yarı hızda çalıştırır. Dünya fiziği,
animasyon ve `game.wait` bu hızı kullanır. Ekran katmanındaki arayüz normal
hızda kalır. Bir süreyi gerçek zamanla beklemek için `unscaled=True` ver.

### Arka plandan güvenli dönüş

Android'de oyun arka plana girdiğinde motor simülasyonu ve sesi duraklatır.
Masaüstünde aynı davranışı açmak için `Game(suspend_on_focus_loss=True)`
kullan veya proje ayarına ekle.

```toml
[window]
suspend_on_focus_loss = true
```

Otomatik kayıt için `game.suspending.connect(save_checkpoint)` kullan.
`game.resumed` geri dönüşü bildirir. Motor basılı girişleri temizler ve
arka planda geçen süreyi fizik hesabına katmaz.

### Yükleme ekranlı bölüm geçişi

```python
def build_next(scope):
    scope.add(Player())

transition = game.transition(build_next, old_scope=current_scope,
                             preload=["res://next_level.tmj", "res://terrain.png"],
                             loading_text="Yükleniyor")
transition.finished.connect(on_level_ready)  # on_level_ready(new_scope)
transition.failed.connect(on_level_error)     # on_level_error(error)
```

Motor ekranı karartır, kaynakları hazırlar, yeni scope'u kurar ve ekranı açar.
`preload` ile yüklenen kaynaklar yeni bölümün ömrünü izler.
`prepare=` ile ek veri hazırlığını arka planda yapabilirsin. Bu durumda
kurucu `build_next(scope, prepared)` biçimini alır. `progress` yüklemenin
0–1 aralığındaki durumunu verir. Kurulum başarısız olursa eski scope açık kalır.
Bölüm değişmeden önce geçişi iptal etmek için `transition.destroy()` çağır.

## Motorun debug katmanı

```python
from doku2d import Game, Key

game = Game(debug=True)                 # F3 ile aç/kapat
game.debug.key = Key.F8                 # F3 artık oyuna ait
game.debug.show_collisions = False      # İsteğe bağlı görünüm seçenekleri
```

Debug varsayılan olarak kapalıdır. Açıldığında katman FPS, kare aralığı,
nesne sayısı ve çizilen TileMap parça sayısını gösterir. Fizik şekillerini,
kamera sınırlarını ve çizilen karo parçalarını da işaretler. `show_stats`,
`show_collisions`, `show_camera` ve `show_chunks` ayrı ayrı değiştirilebilir.
Katman görünürken F4 geliştirici konsolunu açar.
`game.debug.console.register(name, callback)` ile kendi komutunu ekleyebilirsin.

F3 son tamamlanan karede olay işleme, fizik, oyun güncellemesi, bölge yükleme,
çizim, A* ve ekran sunumu sürelerini milisaniye olarak gösterir.
`Present` pencerenin ekran yenilemesini ya da FPS sınırlayıcısını beklediği
süreyi de içerir. Bölge yükleme ve A*, çağrıldıkları bölümün süresinden düşülür.
A* yanındaki sayı o karedeki yol sorgusu sayısıdır.

`Peak`, son 120 ölçümdeki en uzun kare aralığıdır. Bu değer
`game.debug.peak_frame_ms` ile okunur. Bölümlerin süreleri `game.debug.profile_ms`,
yol sorgusu sayısı ise `game.debug.path_queries` üzerinden okunur.
`game.debug.show_profile = False` süre toplamayı kapatır.

**Shift+F3** son 600 tamamlanmış kareyi JSON dosyası olarak kaydeder
(60 FPS'te yaklaşık 10 saniye). Debug kısayolunu değiştirdiysen Shift ile o
tuşa bas. Kayıt, debug açıkken F3 katmanı gizli olsa da toplanır. Dosya
yolu terminale yazılır. Aynı kaydı koddan `game.debug.save_profile()` ile
alıp dönen dosya yolunu kullanabilirsin.

Dosya `game.saves.root / 'profiles'` altında oluşturulur. İlk bakışta
`slowest_frame` alanından en uzun kareyi bulabilirsin. Her karede toplam
süre, bölüm süreleri, çizim çağrıları ve A* sorgu sayısı yer alır. Toplam
kare süresi aynı karenin olay işlemesinden ekran sunumunun sonuna kadar
ölçülür.

F3'teki `Draw calls`, son karede oyun penceresine ve motorun ara yüzeylerine
yapılan çizim çağrılarını sayar. Debug katmanının kendi çizimi sayıya girmez.
Koddan `game.debug.draw_calls` ile okunur. Pencere dışında da tam sayım için
hedefi `game.create_render_texture()` ile oluştur.

Motor aynı Canvas veya CanvasGroup içinde art arda gelen aynı dokulu
`Sprite` ve `AnimatedSprite` nesnelerini toplu çizer. Kare, bölge veya konum
değiştiğinde ilgili köşeler yenilenir. Her parçacık yayıcısı da parçacıklarını
tek çağrıda çizer. Özel shader kullanan çizimler ayrı kalır. Gerekirse
`sprite.batchable = False` ile bir nesneyi, `game.batching = False` ile tüm
toplu çizimi kapatıp farkı ölçebilirsin.

## Sprite atlası ve kamera dışı çizim

```python
from doku2d import AnimatedSprite, Sprite, SpriteAtlas

atlas = game.resources.load_atlas('res://art/world.json')
coin = game.add(Sprite(atlas['coin']))
hero = game.add(AnimatedSprite())
hero.add_animation('idle', [atlas['idle_0'], atlas['idle_1']], fps=6)
hero.play('idle')
play_button.icon = atlas['play_icon']
```

Basit atlas JSON dosyası şu yapıyı kullanır:

```json
{"image":"world.png", "frames":{"coin":[0,0,16,16], "play_icon":[16,0,24,24]}}
```

Görüntü yolu JSON dosyasına göre çözülür. Aseprite ve TexturePacker JSON çıktıları
kesilmemiş ve döndürülmemiş karelerle de çalışır. Ayrı dosyaları doğrudan bir
dokuya toplamak için `SpriteAtlas.pack({'coin': 'res://coin.png', 'icon': 'res://icon.png'},
resources=game.resources)` kullan. Animasyon kareleri atlas bölgelerini veya
normal sprite sheet indekslerini alır. UI ikonları aynı dokuyu paylaşır, UI
kontrollerinin çizim sırası ve kırpması kendi çağrılarında kalır.

Kamera dışındaki sprite ve parçacık çizimleri varsayılan olarak elenir. Kısmen
görünen nesneler, döndürülmüş kamera ve CanvasGroup dönüşümleri hesaba katılır.
Parçacık simülasyonu ekranda olmasa da sürer. Kendi shader'ıyla çizimi başka
yere taşıyan nesneler otomatik elemeye girmez. Karşılaştırma için
`game.culling = False` veya tek nesnede `sprite.cullable = False` kullanabilirsin.

## Ekrana giriş ve çıkış

```python
from doku2d import ScreenNotifier

watcher = game.add(ScreenNotifier(enemy, rect=(-16, -24, 32, 48), margin=64,
                                   auto_process=True))
watcher.screen_entered.connect(wake_up)
watcher.screen_exited.connect(sleep)
```

Dikdörtgen hedefin yerel koordinatlarında belirtilir. `margin` her kenarı
genişletir. Böylece düşman kamera kenarına varmadan uyanabilir. Hedef olmadan
notifier kendi konumunu, dönüşümünü ve Canvas'ını kullanır. Hedef varsa ve
notifier'a Canvas verilmemişse hedefin Canvas'ı kullanılır.

`on_screen` son oyun adımındaki görünürlük sonucudur. Sinyaller yalnızca sonuç
değiştiğinde gönderilir. `auto_process` varsayılan olarak kapalıdır. Açıldığında
hedefin güncelleme kodu, animasyon ve NPC rota takibi ekran dışında durur.
Çarpışma gövdesi fizik dünyasında kalır. Hedefin kendi `process_mode` ayarı
korunur ve notifier kaldırıldığında görünürlük kısıtı kalkar. Aynı hedefe birkaç
otomatik notifier bağlanırsa hedefin işlemesi için hepsinin görünür olması gerekir.

Yerleşik kısayolu `game.debug.key = None` ile kapatıp kendi olay kodundan
`game.debug.toggle()` çağırabilirsin. Bu çağrı da debug modu kapalıyken katmanı
açmaz. Proje dosyasından etkinleştirmek için:

```toml
[debug]
enabled = true
key = "F8"  # Atlanırsa F3; false verilirse yerleşik kısayol yok.
```

## Oyuncu ayarlarını saklama

```python
from doku2d import Game, JoyButton, Key

game = Game(persist_preferences=True)
game.input.bind('interact', Key.E)                       # Oyun varsayılanı
game.input.set_bindings('interact', Key.F, JoyButton(2)) # Oyuncu seçimi
game.input.joy_deadzone = 0.25
game.audio['Music'].volume = 60
game.audio['SFX'].muted = True
```

`get_bindings(action)` arayüzde göstermek için etkin atamaları verir.
`set_bindings(action)` atamayı boş bırakır. Oyuncu seçimi sonraki açılışta,
oyun aynı eyleme `bind` ile varsayılan tuşunu verse de korunur. `JoyAxis` için
ayrı bir `deadzone` verirsen o bağlantı kendi değerini kullanır.

Tercihler normal kapanışta diğer `game.settings` değerleriyle birlikte yazılır.
Bir ayar menüsündeki Uygula düğmesinden hemen kaydetmek için
`game.settings.save()` çağırabilirsin. Özel ses gruplarının seviyeleri de sonraki
açılışta aynı adla `add_bus` çağırınca uygulanır.

`Game.from_project()` kullanıyorsan proje dosyasından da etkinleştirebilirsin:

```toml
[preferences]
persist = true
```

### Ayar menüsünde tuş yakalama

```python
def change_jump():
    status.text = 'Yeni tuşa veya gamepad düğmesine bas'
    game.input.capture_binding('jump', update_jump_label)

def update_jump_label(binding):
    status.text = 'İptal edildi' if binding is None else 'Zıplama tuşu değişti'

change_button.pressed.connect(change_jump)
```

`capture_binding()` önceden tanımlanmış bir eylem için bir sonraki klavye
tuşunu, gamepad düğmesini veya eşik üstüne çıkan eksen hareketini yakalar.
Varsayılan eksen eşiği `0.65`. Yeni girdi mevcut atamaların yerini alır.
Mevcut tuşları da korumak için `append=True` kullan. Gamepad atamaları
yakalandığı kontrolcü numarasına bağlanmaz.

Escape veya `cancel_binding_capture()` isteği iptal eder. Pencere odağını
kaybettiğinde de istek kapanır. Geri çağrı başarıda yeni atamayı, iptalde
`None` alır. Escape'i atayabilmek için `cancel_key=None` ver.
Aynı anda bir eylem girdi bekleyebilir. `binding_capture_action` ile
hangisinin beklediğini öğrenebilirsin.

Yakalanan girdi aynı anda oyun, yazı alanı veya F3 kısayolunu tetiklemez.
Yeni atama, tuş bırakılıp yeniden basıldığında kullanılabilir.
`persist_preferences=True` seçiliyse atama mevcut tercih kaydına girer.
