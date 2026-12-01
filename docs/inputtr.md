# Girdi

[EN](input.md) · [Belge dizini](indextr.md)

Bir tuşu oyun eylemine bağlayarak başla. Aşağıdaki örneklerde `game`, çalışmakta olan `Game` örneğidir.

## Girdi eşlemeleri

Varsayılan `move_left/right/up/down` eylemleri WASD, oklar ve gamepad eksenlerini
birleştirir. Çapraz hareket normalize edilir; analog kuvvet korunur.
`jump`: Space/gamepad 0, `interact`: E/gamepad 0,
`pause`: Escape/P/gamepad 7. Gamepad düğme numaraları cihaza göre değişebilir.

```python
from doku2d import Key, JoyButton, JoyAxis, MouseButton

game.input.bind("attack", Key.F, JoyButton(2), MouseButton(0))
game.input.bind("move_right", Key.D, Key.RIGHT, JoyAxis("X", deadzone=0.2))

# update veya physics_update içinde:
if self.input.is_action_just_pressed("attack"):
    self.attack()

held = self.input.is_action_pressed("attack")
released = self.input.is_action_just_released("attack")
strength = self.input.get_action_strength("attack")
horizontal = self.input.get_axis("move_left", "move_right")
direction = self.input.get_vector()  # veya dört özel eylem adı
```

`bind` o eylemin önceki eşlemesini değiştirir. `JoyButton(..., device=0)` ve
`JoyAxis(..., device=0)` yalnızca belirli cihazı dinler; varsayılan bütün cihazlardır.
İlk basış/bırakış bilgisi çizim karesinde bir kez, fizik adımında da bir kez görünür.
O karede fizik çalışmamışsa ilk sonraki fizik adımına saklanır.
Pencere odağı kaybolunca girdiler temizlenir.

Odak bir GUI kontrolündeyken oyun eylemleri baskılanır. GUI tarafından tüketilen
tuşlar bırakılana kadar oyuna geçmez. `global_action=True` eylemleri genel odak
baskılamasından muaftır; GUI'nin tükettiği tuşlara yine öncelik verilmez.
Metin yazarken kısayol istemiyorsan eylemi global yapma.

```python
from doku2d import TouchScreenButton, VirtualJoystick

button = TouchScreenButton()
button.action = "jump"
game.add(button)

stick = game.add(VirtualJoystick())  # doğrudan varsayılan move_* eylemlerine bağlı
stick.bind_actions("left", "right", "up", "down")  # isteğe bağlı özel adlar
```

Dokunmatik kontroller normal GUI boyut/konum ayarlarını kullanır. Elle sanal girdi
göndermek için `action_press("jump", source=nesne)` / `action_release(...)` vardır.
Kaynaklar bağımsızdır; birini bırakmak başka cihazın basılı girdisini kesmez.
Kontrol gizlenince, devre dışı bırakılınca veya kaldırılınca dokunma bırakılır.

## Dokunma hareketleri, kumanda ipuçları ve titreşim

Arayüzün kullanmadığı iki parmak hareketini, kaydırmayı veya uzun basmayı
bir aksiyona bağlayabilirsin. Android'de sistem jest alanından başlayan
dokunuşlar oyun hareketine dönüşmez.

```python
from doku2d import InputHint

game.input.bind_gesture('map_zoom', 'pinch')
game.input.bind_gesture('next_page', 'swipe_left')
game.input.bind_gesture('inspect', 'long_press')
game.add(InputHint('interact', caption='Etkileşim',
                   icons={'Gamepad 1': 'res://ui/gamepad-a.png'}))
```

`game.input.gesture_value('map_zoom')` o karedeki işaretli yakınlaştırma
değişimini verir. Kaydırma için `swipe_left`, `swipe_right`, `swipe_up` ve
`swipe_down` kullanılabilir. `InputHint` bağlama veya giriş cihazına göre
güncellenir. Eşleşen bir ikon yoksa metin göstergesi kullanılır.

`game.input.vibrate(duration=0.12, strength=0.55)` Android cihaza veya
destekleyen bir masaüstü kumandasına titreşim gönderir ve kabul edilirse
`True` döner. Windows'ta XInput, diğer masaüstü sistemlerinde mevcutsa SDL2
kullanılır. Oyuncuya kapatma seçeneği vermek için `vibration_enabled` ayarını
giriş nesnesine uygula.
