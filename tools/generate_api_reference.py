"""Generate the API inventory from the current public exports and returned types."""
import argparse
import ast
from collections import defaultdict
from functools import cache
from importlib import import_module
import inspect
from pathlib import Path
import re
import sys
from textwrap import dedent
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
DESTINATIONS = {'en': ROOT/'docs'/'api-reference.md', 'tr': ROOT/'docs'/'api-referencetr.md'}
sys.path.insert(0, str(ROOT))


CLASS_SUMMARIES = {
    'Binding': 'Animasyon hedefinin bir özelliğini okur ve yazar.',
    'CanvasEffect': 'Canvas üzerine uygulanan shader ve parametreleri taşır.',
    'LightingRenderer': 'Işıkları ve gölgeleri birleştirir.',
    'MeasuredTexture': 'Kare istatistiklerine çizim sayılarını ekleyen render dokusu.',
    'MeasuredWindow': 'Kare istatistiklerine çizim sayılarını ekleyen pencere.',
    'SpriteBatch': 'Uyumlu sprite köşelerini aynı çizim için toplar.',
    'TileCollisions': 'TileMap verisinden fizik gövdeleri üretir ve yeniler.',
    'TileMapChunk': 'Bir akış bölgesinin yerel haritasını ve ek nesnelerini taşır.',
    'TileMapStream': 'Yakın TileMap bölgelerini yükler ve uzak bölgeleri kaldırır.',
    'DecalLayer': 'Dünya koordinatlarında ayak izi ve darbe izi tutar.',
    'FogOfWar': 'Görünen ve keşfedilen karoları izler ve keşif sisini çizer.',
    'LayeredNavigation': 'Aynı konumdaki ayrı yürüyüş katmanlarını geçitlerle bağlar.',
    'ReflectionSurface': 'Seçili dünya katmanlarını yatay bir yüzeyde yansıtır.',
    'CircleMask': 'Çizimi yerel bir dairenin içine kırpar.',
    'PolygonMask': 'Çizimi yerel bir çokgenin içine kırpar.',
    'TextureMask': 'Bir dokunun alfa kanalını çizim maskesi olarak kullanır.',
    'ViewCuller': 'Kamera dışında kalan çizilebilir nesneleri eler.',
    'Game': 'Oyun döngüsü, nesne kayıtları, pencere ve ortak motor servisleri.',
    'Object': 'Motorun adlandırılabilir ortak tabanı.',
    'Entity': 'Konum, Canvas, yaşam döngüsü ve işlem modu olan oyun nesnesi.',
    'Canvas': 'Çizim sırası, kamera/parallax, aydınlatma ve efekt ayarları.',
    'CanvasGroup': 'Birden çok görseli tek yüzeyde birleştirip renklendirir.',
    'EntityScope': 'Bir bölüme ait nesneleri, bağlantıları ve bekleyen işleri birlikte temizler.',
    'Resources': 'Projeye göre çözülen dosya yolları ve kaynak önbellekleri.',
    'Settings': 'Kullanıcı ayarları için JSON destekli sözlük.',
    'SaveStore': 'Adlandırılmış JSON kayıt yuvalarını okur ve atomik yazar.',
    'SaveError': 'Geçersiz kayıt içeriği hatası.',
    'Services': 'Oyun ömrü boyunca paylaşılan adlandırılmış nesneler.',
    'Input': 'Farklı giriş aygıtlarını isimli oyun eylemlerine eşler.',
    '_BindingCapture': 'Bir eylem için bekleyen tuş yakalama isteğini taşır.',
    'Signal': 'Bir olaya dinleyici bağlar ve olay oluşunca çağırır.',
    'Keyboard': 'SFML klavye tuşu sabitleri ve doğrudan tuş sorguları.',
    'Color': 'SFML RGBA rengi.',
    'Vector2': 'SFML iki bileşenli vektör.',
    'JoyAxis': 'Yön, ölü bölge ve isteğe bağlı aygıt taşıyan analog eksen bağı.',
    'JoyButton': 'Gamepad düğmesi bağı.',
    'MouseButton': 'Fare düğmesi bağı.',
    'ProjectConfig': 'doku2d.toml ayarları ve çözülmüş proje yolları.',
    'Localization': 'Oyun başına dil katalogları ve çeviri çözümleme.',
    'LocalizedText': 'Arayüzde dinamik çözülen çeviri anahtarı ve değerleri.',
    'Control': 'Odak, boyut, görünüm ve girdi davranışı olan GUI tabanı.',
    'UI': 'Kontrolleri yerleştirir ve odak, işaretçi ve popup olaylarını yönlendirir.',
    'Theme': 'Kontrol renkleri, font, köşe ve boşluk ayarları.',
    'Anchor': 'Kontrolü mantıksal ekranın bir noktasına bağlayan sabitler.',
    'HBox': 'Kontrolleri yatay sıralar.', 'VBox': 'Kontrolleri dikey sıralar.',
    'Box': 'Yatay veya dikey kutu yerleşimi.', 'Grid': 'Kontrolleri sütunlara böler.',
    'Center': 'Kontrolleri merkezler.', 'Layout': 'Kontrol yerleşimleri için ortak taban.',
    'Panel': 'Tema yüzeyi ve kenarlığı çizer.', 'Label': 'Statik metin çizer.',
    'RichLabel': 'Biçimli metin, bağlantı ve karakter efektlerini çizer.',
    'LineEdit': 'Tek satırlık düzenlenebilir metin ve parola kutusu.',
    'TextEdit': 'Çok satırlı metin, seçim, kaydırma ve satır numarası.',
    'BaseButton': 'Basış, odak, ikon ve seçili durum davranışı.',
    'Button': 'Metin ve isteğe bağlı ikon içeren standart düğme.',
    'CheckBox': 'İşaretli veya işaretsiz seçenek.', 'CheckButton': 'Açma kapama anahtarı.',
    'TextureButton': 'Duruma göre doku kullanan düğme.',
    'ItemList': 'Tekli veya çoklu seçim yapılabilen liste.',
    'OptionButton': 'Öğe seçmek için açılır menü.', 'TabBar': 'Sekme seçici ve sekme sinyalleri.',
    'ColorPickerButton': 'Renk seçici açan düğme.', 'Item': 'Listede veya açılır menüde gösterilen öğe verisi.',
    'NinePatchRect': 'Dokuyu köşeleri koruyarak dokuz parçayla ölçekler.',
    'Range': 'Alt ve üst sınırla sayısal değer tutan kontrol tabanı.',
    'Slider': 'Sürüklenerek sayısal değer seçilen kontrol.',
    'SpinBox': 'Yazılabilir ve adımlı sayısal alan.', 'ScrollBar': 'Kaydırma konumu ve sayfa miktarı.',
    'ProgressBar': 'Sayısal ilerlemeyi dolgu olarak gösterir.',
    'TextureProgressBar': 'İlerlemeyi dokulu dolgu olarak gösterir.',
    'TouchScreenButton': 'Dokunmatik basışları bir eyleme bağlar.',
    'VirtualJoystick': 'Dokunmatik yön vektörü ve hareket sinyalleri.',
    'CharacterEffect': 'RichLabel efekt çağrısında tek karakterin düzenlenebilir görünümü.',
    'Sprite': 'Doku, kare veya atlas bölgesi çizen nesne.',
    'AnimatedSprite': 'Sprite sheet ve atlas kareleri arasında oynatma.',
    'Animation': 'Kareler, FPS ve döngü bilgileri.',
    'MotionAnimation': 'Gövde hareketine göre sprite animasyonu seçer.',
    'AnimationPlayer': 'Adlandırılmış zaman çizelgelerini oynatır.',
    'Timeline': 'Özellik anahtarları ve çağrılar için zaman çizelgesi.',
    'Tween': 'Değerleri süre boyunca değiştirir veya bir çağrı zamanlar.',
    'PropertyTweener': 'Bir Tween özelliğinin geçiş ayarları.',
    'Path2D': 'Dünya koordinatlarında uzunluğa göre örneklenen eğri rota.',
    'PathMotion': 'Bir nesneyi eğri rota üzerinde ilerletir.',
    'ShaderMaterial': 'Doku girdisi ve değiştirilebilir GLSL parametreleri.',
    'SpriteAtlas': 'Aynı dokuyu paylaşan isimli bölgeler.',
    'AtlasRegion': 'Bir atlas dokusu içindeki piksel dikdörtgeni.',
    'ScreenNotifier': 'Kamera görünürlüğü sinyalleri ve isteğe bağlı işlem durdurma.',
    'Camera': 'Dünya görünümü, takip, yakınlaştırma, sınırlar ve sarsıntı.',
    'Marker': 'Konum ve dönüşüm referansı.',
    'Light': 'Işık rengi, gücü, maske ve gölge ayarları.',
    'PointLight': 'Bir noktadan çevreye yayılan ışık.',
    'DirectionalLight': 'Belirli yönde yayılan ışık ve gölge.',
    'LightOccluder': 'Işık ışınlarını kesen şekil.',
    'AmbientLight': 'Canvas için geniş alan ortam rengi.',
    'DayNightCycle': 'Zamana göre ortam rengini değiştirir.',
    'Particles': 'CPU parçacık simülasyonu ve yayıcı ayarları.',
    'TileMap': 'Katmanları, koordinat dönüşümlerini ve hücre yol bulmayı yönetir.',
    'TileLayer': 'TileMap içinde çizilebilir ve düzenlenebilir katman.',
    'TileSet': 'Karo dokuları, özellikleri, animasyonları ve autotile kuralları.',
    'TileCell': 'Karo kimliği, tileset ve çevirme bilgisi.',
    'TiledParser': 'Dik açılı ve izometrik Tiled haritalarını okur.',
    'MapData': 'Ayrıştırılmış Tiled harita verisi.',
    'MapObject': 'Tiled nesne geometrisi ve özel özellikleri.',
    'LayerData': 'Ayrıştırılmış Tiled katmanı.', 'TileSetData': 'Ayrıştırılmış Tiled karo seti.',
    'AutoTile': 'Komşu hücre maskelerine göre karo seçer.',
    'PhysicsWorld': 'Çarpışma dünyası, yerçekimi ve fizik sorguları.',
    'PhysicsBody': 'Şekil, hız, maske ve temas bilgisi olan fizik tabanı.',
    'CharacterBody': 'Kontrollü karakter hareketi, platform, zıplama ve NPC takibi.',
    'RigidBody': 'Kuvvet ve darbelerle hareket eden dinamik gövde.',
    'StaticBody': 'Fizik adımında kendiliğinden hareket etmeyen çarpışma gövdesi.',
    'AnimatableBody': 'Programlı hareketi diğer fizik gövdelerine aktarır.',
    'Area': 'Engellemeden giriş, çıkış ve örtüşme algılar.',
    'CollisionObject': 'Fizik katmanı ve maskesi ayarları.',
    'Collision': 'Bir fizik teması, ışın veya şekil sorgusunun sonucu.',
    'RayCast': 'Bir doğrultuda temas arayan oyun nesnesi.',
    'ShapeCast': 'Bir daire veya kutuyu süpürerek ilk fizik temasını izleyen nesne.',
    'Box shape': 'Dikdörtgen fizik şekli.',
    'Circle': 'Daire fizik şekli.', 'Polygon': 'Dışbükey çokgen fizik şekli.',
    'Segment': 'Kalınlığı olan kenar fizik şekli.',
    'PathFollower': 'NPC’yi bir TileMap rotası boyunca sürer.',
    'AudioPlayer': 'Ses veya akışkan müzik oynatır.',
    'PositionalAudio': 'Uzaklık ve stereo yönü hesaplanan oynatıcı.',
    'AudioListener': 'Konumsal sesin dinleme merkezi.',
    'AudioBus': 'Bir ses grubunun seviyesini ve mute durumunu tutar.',
    'AudioMixer': 'Oyunun ses gruplarını ve birleşik ses seviyelerini yönetir.',
    'AudioReverbZone': 'Dinleyicinin bulunduğu alana göre bir ses grubuna yankı ekler.',
    'SoundCue': 'Her oynatmada bir ses çeşidi ve perde çarpanı seçer.',
    'DebugOverlay': 'Debug katmanı, kare ölçümleri ve çizim sayacı.',
    'DebugConsole': 'Oyun içinde tanılama komutları çalıştırır.',
    'PreloadRequest': 'Arka planda istenen kaynakların yüklenme durumunu tutar.',
    'GameTask': 'Oyun döngüsünde ilerletilen ve iptal edilebilen eş yordam.',
    'Transition': 'Sahne geçişinin süre ve görünüm ayarları.',
    'HingeJoint': 'İki gövdeyi bir noktadan bağlar ve isteğe bağlı açı sınırı uygular.',
    'RopeJoint': 'Gövdelere bağlı iki nokta arasındaki en büyük mesafeyi sınırlar.',
    'SpringJoint': 'İki bağlantı noktasını sönümlü bir yayla dinlenme mesafesine çeker.',
    'PhysicsMaterial': 'Çarpışma yüzeyinin sürtünmesini ve sekmesini belirler.',
    'DragData': 'Sürükleme sırasında kaynak ile hedef arasında taşınan veri.',
    'InputHint': 'Son kullanılan giriş aygıtına uygun tuş veya düğme ipucunu gösterir.',
    'Tree': 'Hiyerarşik öğe listesi, açma kapama ve seçim denetimi.',
    'TreeItem': 'Bir ağaç satırının içeriği ve alt öğeleri.',
    'DialogueWarning': 'Diyalog çözümlemesinde bulunan olası bir akış sorunu.',
    'DialogueBox': 'Metni sırayla gösterir, yanıtları sunar ve diyalog akışını yürütür.',
    'DialogueHistoryEntry': 'Geçmişe kaydedilen bir konuşma satırı.',
    'DialogueGraph': 'Diyalog bölümlerini ve aralarındaki geçişleri gösterir.',
    'DialogueAssetReference': 'Diyalogda kullanılan bir kaynak dosyasına başvuru.',
    'DialogueCall': 'Başka bir diyalog dosyasındaki bölümü çağırır ve dönüş bölümünü taşır.',
    'DialogueChoice': 'Oyuncuya sunulan yanıt ve ilgili geçiş bilgisi.',
    'DialogueFormatError': 'Diyalog dosyasında sözdizimi veya çözülemeyen geçiş hatası.',
    'DialogueInput': 'Diyalog içinde oyuncudan alınan yazılı giriş.',
    'DialogueLine': 'Konuşmacı, metin ve satır seçenekleri.',
    'DialogueSection': 'Bir ad altında gruplanan diyalog adımları.',
    'DialogueTranslationReference': 'Çeviri kataloğunda çözülecek diyalog anahtarı.',
    'DialogueTree': 'Dosyadan okunan diyalog bölümleri ve geçişleri.',
    'DialogueHistory': 'Onaylanan replikleri ve seçilen yanıtları gösteren GUI listesi.',
    'SpeechBubble': 'Dünyadaki bir nesneye bağlı, çevrilebilir kısa konuşma balonu.',
    'AssetPack': 'Paketlenmiş oyun varlıklarını okuyup açar.',
    'DialoguePreview': 'Diyalog dosyasını oyun içinde önizler.',
    'AndroidKeyboard': 'Android yazılım klavyesi ile metin girdisini bağlar.',
    '_Callback': 'Tween tamamlandığında veya sırası geldiğinde bir çağrıyı yürütür.',
    '_Interval': 'Tween sırasına bir bekleme aralığı ekler.',
    '_Ducking': 'Bir ses grubu etkin olduğunda başka bir grubun sesini azaltır.',
    '_Gestures': 'Dokunma hareketlerinden üretilen eylemleri ve değerleri izler.',
    '_Vibration': 'Titreşim için yerel aygıta gönderilen parametreleri taşır.',
    '_Wait': 'Oyun süresi veya sinyal bekleyen eş yordamı askıya alır.',
    '_FlagList': 'Sıralı bayrak değerlerini saklayan yardımcı koleksiyon.',
    '_Drag': 'Devam eden bir sürüklemenin durumunu taşır.',
    '_DragDrop': 'Sürüklemenin olası hedefini ve bırakma işlemini yönetir.',
    '_LogicalPointerEvent': 'Mantıksal ekran koordinatlarındaki işaretçi olayı.',
    '_Editor': 'Metin alanlarının ortak düzenleme davranışı.',
    '_Cast': 'Fizik temasını izleyen sorgu nesnelerinin tabanı.',
    '_Joint': 'İki gövdeyi bağlayan fizik eklemlerinin ortak tabanı.',
    '_LayeredFollower': 'Katmanlar arası geçişleri içeren rotayı izler.',
    '_Mask': 'Çizimi belirli bir bölgeyle sınırlayan maskelerin tabanı.',
    '_MaskPass': 'Maskeyi ara çizim yüzeyine uygulayan çizim adımı.',
    '_Particle': 'Yaşayan bir parçacığın konumunu ve ömrünü taşır.',
    '_MeasuredTarget': 'Çizim çağrılarının ölçüldüğü yüzeylerin ortak tabanı.',
}

MEMBER_SUMMARIES = {
    'position': 'Nesnenin konumu.', 'rotation': 'Derece cinsinden dönüş.', 'scale': 'Eksen başına ölçek.',
    'size': 'Genişlik ve yükseklik.', 'visible': 'Çizime katılma durumu.', 'enabled': 'Özelliğin etkinliği.',
    'material': 'Çizime uygulanacak ShaderMaterial.', 'canvas': 'Nesnenin çizildiği katman.',
    'z_index': 'Aynı katmandaki çizim önceliği.', 'process_mode': 'Nesnenin duraklatma ve güncelleme kuralı.',
    'texture': 'Kullanılan görsel kaynak.', 'frame': 'Geçerli animasyon karesi.',
    'text': 'Gösterilen veya düzenlenen metin.', 'placeholder': 'Boş girişte gösterilen ipucu.',
    'color': 'Çizim veya aydınlatma rengi.', 'tint': 'Çizim rengi çarpanı.', 'opacity': 'Çizim opaklığı.',
    'name': 'Nesnenin veya kaynağın adı.', 'target': 'Takip edilen nesne veya hedef nokta.',
    'loop': 'Bittiğinde baştan devam etme durumu.', 'playing': 'Oynatma durumu.',
    'offset': 'Başlangıç konumuna göre yerel kaydırma.', 'radius': 'Yarıçap.',
    'velocity': 'Gövdenin hızı.', 'collision_mask': 'Hangi fizik katmanlarının dikkate alınacağı.',
    'collision_layer': 'Nesnenin fizik kategori bitleri.', 'friction': 'Temas sürtünmesi.',
    'elasticity': 'Çarpışma sekmesi.', 'one_way': 'Platformda yalnızca üst yüzeyin destek olması.',
    'direction': 'Hareket veya yayılım yönü.', 'volume': '0–100 arası ses seviyesi.',
    'muted': 'Ses çıkışının susturulması.', 'bus': 'Oynatıcının ses grubu.',
    'value': 'Kontrolün geçerli değeri.', 'min_value': 'En küçük değer.', 'max_value': 'En büyük değer.',
    'step': 'Değerin değişim adımı.', 'disabled': 'Etkileşimin kapalı olması.',
    'font': 'Metin çiziminde kullanılan font.', 'theme': 'Kontrolün görünüm ayarları.',
    'font_size': 'Metin boyutu.', 'path': 'Kalan rota noktaları veya dosya yolu.',
    'locale': 'Etkin dil etiketi.', 'fallback_locale': 'Eksik çeviride kullanılan yedek dil.',
    'scope': 'Sahip olunan nesne kapsamı.', 'objects': 'Sistemin kayıtlı nesneleri.',
    'resources': 'Oyun kaynak önbelleği.', 'settings': 'Oyuncu ve oyun ayarları.',
    'saves': 'Adlandırılmış kayıt yuvalarına erişim.', 'ui': 'Arayüz denetleyicisi.',
    'debug': 'Debug katmanı ve ölçümler.', 'screen_entered': 'İzlenen bölge ekrana girdiğinde.',
    'screen_exited': 'İzlenen bölge ekrandan çıktığında.', 'on_screen': 'Son görünürlük hesabının sonucu.',
    'arrived': 'NPC hedefe ulaştığında.', 'path_failed': 'NPC için rota bulunamadığında.',
    'ready': 'Nesne ilk kez eklenip hazır olduğunda.', 'added': 'Nesne oyuna eklendiğinde.',
    'removed': 'Nesne oyundan kaldırıldığında.', 'finished': 'Oynatma veya işlem tamamlandığında.',
    'pressed': 'Düğme etkinleştirildiğinde.', 'value_changed': 'Değer değiştiğinde.',
    'text_changed': 'Düzenlenen metin değiştiğinde.', 'locale_changed': 'Etkin dil değiştiğinde.',
    'resized': 'Kontrol boyutu değiştiğinde.', 'draw_calls': 'Son karedeki motor çizim çağrısı sayısı.',
    'find_path': 'Başlangıçtan hedefe hücre rotası bulur.',
    'find_world_path': 'Rota üzerindeki dünya koordinatlarını döndürür.',
    'navigate_to': 'Karakter için otomatik rota takibi başlatır.',
    'world_to_map': 'Dünya konumunu TileMap hücresine dönüştürür.',
    'map_to_world': 'Hücre merkezini dünya koordinatında verir.',
    'world_to_screen': 'Dünya konumunu mantıksal ekrana çevirir.',
    'screen_to_world': 'Mantıksal ekran noktasını dünya konumuna çevirir.',
    'window_to_world': 'Fiziksel pencere noktasını dünya konumuna çevirir.',
    'raycast': 'Işın üzerindeki ilk uygun çarpışmayı sorgular.',
    'move_and_slide': 'Karakterin hızını temaslara göre kaydırarak uygular.',
    'drop_through': 'Tek yönlü platformun içinden düşmeyi başlatır.',
    'create_scope': 'Birlikte temizlenebilecek nesne kapsamı oluşturur.',
    'create_render_texture': 'Oyunun çizim sayacına katılan ara yüzey oluşturur.',
    'add': 'Bu sisteme bir öğe ekler.', 'remove': 'Bu sistemden bir öğe kaldırır.',
    'clear': 'Geçerli öğeleri veya durumu temizler.', 'connect': 'Sinyale dinleyici ekler.',
    'disconnect': 'Dinleyici bağlantısını kaldırır.', 'emit': 'Sinyali dinleyicilere gönderir.',
    'start': 'İşlemi başlatır.', 'play': 'Oynatmayı başlatır.', 'pause': 'İşlemi duraklatır.',
    'stop': 'Etkin işlemi durdurur.', 'resume': 'Duraklatılan işlemi sürdürür.',
    'save': 'Güncel durumu veya veriyi saklar.', 'load': 'Saklanan veriyi yükler.',
    'render': 'Nesneyi verilen hedefe çizer.', 'update': 'Bir oyun adımı işler.',
    'physics_update': 'Sabit fizik adımında çağrılır.', 'handle_event': 'Girdiyi işler ve tüketilme durumunu bildirir.',
    'arrange': 'Kontrol ve alt yerleşim boyutlarını hesaplar.',
}

PREFIXES = {'get': 'Döndürür', 'set': 'Ayarlar', 'is': 'Durumu sorgular', 'has': 'Varlığı sorgular',
            'load': 'Yükler', 'from': 'Veriden oluşturur', 'create': 'Oluşturur', 'add': 'Ekler',
            'remove': 'Kaldırır', 'apply': 'Uygular', 'reset': 'Sıfırlar', 'enable': 'Etkinleştirir',
            'disable': 'Kapatır', 'update': 'Günceller', 'on': 'Yaşam döngüsü kancası'}

PROTOCOL_METHODS = {
    '__await__': 'Değerin `await` ile beklenmesini sağlar.',
    '__bool__': 'Nesnenin doğruluk değerini belirler.',
    '__call__': 'Nesnenin bir fonksiyon gibi çağrılmasını sağlar.',
    '__contains__': '`in` ile üyelik sorgular.',
    '__delitem__': '`del nesne[anahtar]` ile öğe siler.',
    '__enter__': '`with` bloğunda kaynak kullanımını başlatır.',
    '__exit__': '`with` bloğu kapanınca kaynağı temizler.',
    '__getitem__': '`nesne[anahtar]` ile öğe okur.',
    '__iter__': '`for` döngüsünde öğeleri dolaşır.',
    '__len__': '`len(...)` ile öğe sayısını verir.',
    '__next__': 'Yineleyicinin sıradaki öğesini verir.',
    '__setitem__': '`nesne[anahtar] = değer` ile öğe yazar.',
}

MEMBER_SUMMARIES.update({
    'lighting': 'Katmana dinamik ışık uygulanmasını belirler.',
    'y_sort': 'Aynı çizim önceliğindeki nesneleri dikey konumlarına göre sıralar.',
    'y_sort_offset': 'Y sıralamasında kullanılan referans noktasının kaydırması.',
    'execute': 'Tanılama konsoluna girilen komutu çalıştırır.',
    'register': 'Bir fonksiyonu adlandırılmış bir komuta veya kayda bağlar.',
    'console': 'Oyun içi tanılama konsolu.',
    'peak_frame_ms': 'Kare geçmişindeki en yüksek süre, milisaniye cinsinden.',
    'profile_ms': 'Fizik, girdi ve çizim gibi kare aşamalarının süreleri.',
    'show_camera': 'Kamera sınırlarının tanılama çizimini açar.',
    'show_chunks': 'TileMap bölümlerinin tanılama çizimini açar.',
    'show_collisions': 'Fizik şekillerinin tanılama çizimini açar.',
    'show_profile': 'Kare aşamalarının sürelerini gösterir.',
    'show_stats': 'Kare hızı ve çizim sayaçlarını gösterir.',
    'toggle': 'Etkin durumu tersine çevirir.',
    'bar_color': 'Oyun alanının dışında kalan pencere boşluklarının rengi.',
    'batching': 'Uyumlu çizimlerin tek çağrıda birleştirilmesini belirler.',
    'culling': 'Kamera dışındaki nesnelerin çizimden çıkarılmasını belirler.',
    'content_rect': 'Mantıksal oyun alanının pencerede kapladığı dikdörtgeni verir.',
    'replace': 'Geçici oyun nesnelerini kaldırır ve verilen nesneleri ekler.',
    'suspended': 'Oyun döngüsünün arka plan nedeniyle askıda olup olmadığını gösterir.',
    'transition': 'Eski bölümden yeni bölüme yüklemeli ve geçişli bir değişim başlatır.',
    'vsync': 'Kare sunumunu ekranın yenileme zamanıyla eşler.',
    'window_to_screen': 'Pencere pikselini mantıksal ekran koordinatına çevirir.',
    'binding_hint': 'Seçilen girdi aygıtında bir eyleme bağlı tuşun veya düğmenin etiketini verir.',
    'last_device': 'Son anlamlı girdinin geldiği aygıt türü.',
    'push_context': 'Geçici olarak etkin kalacak eylemleri seçen bir girdi kapsamı açar.',
    'pop_context': 'Daha önce açılan girdi kapsamını kapatır.',
    'deadzone': 'Analog girdinin hareketsiz sayıldığı eşik.',
    'device': 'Girdinin bağlı olduğu aygıtın numarası.',
    'locales': 'Yüklü çeviri kataloglarının dil etiketleri.',
    'default': 'Başka bir değer verilmediğinde kullanılan değer.',
    'done': 'İşin tamamlanıp tamamlanmadığını gösterir.',
    'errors': 'İş sırasında karşılaşılan hatalar.',
    'progress': 'İşin tamamlanan kısmı.',
    'preload_async': 'Kaynakları oyun döngüsünü bekletmeden hazırlamaya başlar.',
    'preloads_per_frame': 'Bir karede önbelleğe alınacak hazır kaynak sayısının üst sınırı.',
    'read_bytes': 'Kaynağı dosyadan veya varlık paketinden bayt olarak okur.',
    'root': 'Kaynak veya kayıt dosyalarının bulunduğu temel dizin.',
    'exists': 'Belirtilen kaydın var olup olmadığını sorgular.',
    'delete': 'Belirtilen kaydı siler.',
    'items': 'Anahtar ve değer çiftlerini verir.',
    'keys': 'Kayıtlı anahtarları verir.',
    'values': 'Kayıtlı veya biçimlendirmede kullanılan değerleri verir.',
    'cancel': 'Devam eden işi iptal eder.',
    'new_scope': 'Geçiş sırasında oluşturulan yeni oyun bölümü.',
    'assets': 'Projenin görselleri, sesleri ve diğer kaynakları için dizin.',
    'catalogs': 'Çeviri kataloglarının dil etiketleri ve dosya yolları.',
    'debug_key': 'Tanılama katmanını açıp kapatan tuş.',
    'entry': 'Oyunun başlangıç dosyası veya diyalog bölümü.',
    'game_options': 'Proje ayarlarından Game kurucusuna aktarılan değerler.',
    'persist_preferences': 'Oyuncu tercihlerinin yeniden açılışta geri yüklenmesini belirler.',
    'protect_assets': 'Derleme sırasında şifreli varlık paketi üretimini açar.',
    'save_dir': 'Oyuncu kayıtlarının ve tercihlerin tutulduğu dizin.',
    'secret': 'Metin girişinde yazılan karakterlerin görünümünü maskeler.',
    'h_scrollbar': 'Yatay kaydırmayı yöneten çubuk.',
    'v_scrollbar': 'Dikey kaydırmayı yöneten çubuk.',
    'editable': 'Oyuncunun metin içeriğini değiştirmesine izin verir.',
    'max_length': 'Metin girişine yazılabilecek karakter sayısının sınırı.',
    'drag_source': 'Sürükleme başlarken yerel konumdan taşınacak veriyi üreten fonksiyon.',
    'drop_filter': 'Bir bırakma konumu ve verisinin kabul edilip edilmeyeceğini belirleyen fonksiyon.',
    'get_drag_data': 'Belirtilen yerel noktadan sürükleme başlarsa taşınacak veriyi verir.',
    'can_drop_data': 'Bırakılacak verinin yerel konumda kabul edilip edilmediğini sorgular.',
    'drop_data': 'Kabul edilen bırakma verisini hedefte işler.',
    'selected_indices': 'Seçili liste öğelerinin indisleri.',
    'current_tab': 'Etkin sekmenin numarası.',
    'keyboard_captured': 'Klavyenin odaktaki bir arayüz kontrolü tarafından kullanılıp kullanılmadığını gösterir.',
    'save_profile': 'Kare ölçümlerini bir profil dosyasına yazar.',
    'spawn': 'Eş yordamı oyun döngüsünde çalıştırmaya başlar.',
    'wait': 'Eş yordamı verilen süre geçene kadar bekletir.',
    'wait_signal': 'Eş yordamı sinyalin bir sonraki yayınına kadar bekletir.',
    'suspending': 'Oyun askıya alınırken gönderilir.',
    'resumed': 'Oyun askıdan döndüğünde gönderilir.',
    'time_scale': 'Oyun saatinin çalışma hızını çarpar.',
    'safe_area': 'Arayüzün güvenle yerleştirilebileceği mantıksal ekran dikdörtgeni.',
    'suspend_on_focus_loss': 'Odak kaybında oyun döngüsünün askıya alınıp alınmayacağını belirler.',
    'pixel_snap': 'Çizim konumlarını piksel sınırlarına hizalar.',
    'bind_gesture': 'Bir dokunma hareketini adlandırılmış giriş eylemine bağlar.',
    'gesture_value': 'Bir eyleme bağlı son dokunma hareketinin değerini verir.',
    'vibrate': 'Belirtilen aygıtta kısa titreşim başlatır.',
    'vibration_enabled': 'Titreşim isteklerinin uygulanmasını belirler.',
    'edge_mode': 'Dokunun kenar bölümlerinin gerilme veya döşenme biçimi.',
    'occlusion_mask': 'Konumsal sesi engelleyebilecek fizik katmanlarını seçer.',
    'occluded_gain': 'Dinleyiciyle kaynak arasına engel girdiğindeki ses çarpanı.',
    'loop_region': 'Ses içindeki tekrar başlangıcı ve bitişi.',
    'voice_limit': 'Bir grubun aynı anda oynatabileceği ses sayısı.',
    'priority': 'Eş zamanlı işlemlerin sıralanmasında kullanılan öncelik.',
    'crossfade_music': 'Çıkan müziğin sesini azaltırken gelen müziğin sesini artırır.',
    'set_physics_material': 'Adlandırılmış bir fizik malzemesini haritada kullanılmak üzere kaydeder.',
    'register_object': 'Tiled nesne türünü oyun nesnesi üreten bir fonksiyona bağlar.',
    'visible_cells': 'Keşif sisinde bu anda görünür olan hücreler.',
    'seen_cells': 'Keşif sisinde daha önce görülmüş hücreler.',
    'orientation': 'TileMap hücrelerinin dik açılı veya izometrik yerleşimi.',
    'stamp': 'Dünya koordinatlarında süreli bir görsel iz bırakır.',
    'heading': 'Rota üzerindeki mesafede hareket yönünün açısını verir.',
    'physics_material': 'Yüzeyin sürtünme ve sekme ayarları.',
    'ambient': 'Katmanın ortam ışığından etkilenmesini belirler.',
    'order': 'Katmanların çizim sırasını belirler.',
    'parallax': 'Kamera hareketinin katmana uygulanan oranıdır.',
    'screen_space': 'Katmanı pencere içindeki mantıksal ekran koordinatlarında çizer.',
    'light_mask': 'Işık alan nesneleri bit maskesiyle eşleştirir.',
    'fps': 'Kare hızını saniyede kare olarak verir.',
    'fps_limit': 'Kare hızı üst sınırıdır.',
    'frame_ms': 'Kare süresini milisaniye cinsinden verir.',
    'path_queries': 'Karedeki yol arama sorgularının sayısıdır.',
    'tile_chunks': 'Karede çizilen karo kümelerinin sayısıdır.',
    'can_process': 'Nesnenin güncellenmeye uygun olup olmadığını sorgular.',
    'destroy': 'Nesneyi bağlı olduğu oyundan kaldırır.',
    'game': 'Nesnenin veya hizmetin bağlı olduğu Game örneğidir.',
    'input': 'Oyunun eylem eşlemelerine ve girdi durumuna erişim sağlar.',
    'transform': 'Konum, ölçek ve dönüşten oluşan çizim dönüşümüdür.',
    'app_id': 'Oyun verileri ve paketleme için kullanılan proje kimliğidir.',
    'audio': 'Ses veri yollarına ve oynatıcılara erişim sağlar.',
    'audio_listener': 'Konumsal ses hesabında kullanılacak dinleyicidir.',
    'call_deferred': 'Fonksiyonu güvenli güncelleme noktasına erteler.',
    'camera': 'Dünya görünümünü belirleyen etkin kameradır.',
    'clear_color': 'Yeni kare başında uygulanan arka plan rengidir.',
    'close': 'Kaynakları kapatır ve yaşam döngüsünü sonlandırır.',
    'closed': 'Örneğin kapatıldığını bildirir.',
    'draw_list': 'Kayıtlı nesneleri çizim sırasıyla verir.',
    'flush_deferred': 'Bekleyen ekleme, çıkarma ve ertelenmiş çağrıları işler.',
    'localization': 'Çeviri kataloglarına ve dil seçimine erişim sağlar.',
    'make_view': 'Canvas ve etkin kameraya uygun SFML görünümünü oluşturur.',
    'paused': 'Nesne veya oyunun geçici duraklama durumudur.',
    'physics': 'Yerçekimi ve fizik sorguları için fizik dünyasını verir.',
    'physics_fps': 'Saniyedeki sabit fizik adımı sayısıdır.',
    'physics_interpolation': 'Fizik adımları arasında görsel konum ve dönüşü yumuşatır.',
    'render_position': 'Çizimde kullanılan konumdur.',
    'render_rotation': 'Çizimde kullanılan açı, derece cinsindendir.',
    'render_transform': 'Çizimde kullanılan dönüşümdür.',
    'reset_physics_interpolation': 'Önceki fizik pozunu temizleyip gövdeyi güncel pozunda çizer.',
    'project_root': 'Proje ayarlarının bulunduğu temel dizindir.',
    'quit': 'Oyun döngüsünden çıkış ister.',
    'run': 'Oyun döngüsünü başlatır. max_frames kısa doğrulamalar için kare sayısını sınırlar.',
    'running': 'Döngünün çalışıp çalışmadığını gösterir.',
    'scale_mode': 'Mantıksal oyun alanının pencereye nasıl ölçekleneceğini seçer.',
    'screen_to_window': 'Mantıksal ekran koordinatını pencere pikseline çevirir.',
    'world_to_window': 'Dünya noktasını kamera ve Canvas üzerinden pencere pikseline çevirir.',
    'services': 'Oyuna kaydedilmiş servisleri verir.',
    'title': 'Pencere veya sekmede gösterilen başlıktır.',
    'window': 'Etkin SFML penceresini verir.',
    'window_size': 'Pencerenin piksel cinsinden boyutudur.',
    'window_icon': 'Pencere açıldığında yüklenen simge dosyasının yoludur.',
    'build_icon': 'Windows derlemesinin ICO simge dosyasının yoludur.',
    'world': 'Oyunun varsayılan dünya Canvas’ıdır.',
    'action_press': 'Eyleme programatik basış ve güç değeri gönderir.',
    'action_release': 'Programatik basışı ilgili kaynak için kaldırır.',
    'actions': 'Kayıtlı girdi eylemlerini verir.',
    'bind': 'Tuş, fare veya kontrolcü girdisini bir eyleme bağlar.',
    'capture_binding': 'Sıradaki tuş, gamepad düğmesi veya eşik üstü eksen hareketini eyleme atar.',
    'cancel_binding_capture': 'Bekleyen tuş yakalamayı iptal eder.',
    'binding_capture_action': 'Girdi bekleyen eylemin adını verir.',
    'joy_deadzone': 'Kontrolcü çubuğundaki küçük girdilerin yok sayıldığı eşiktir.',
    'release_source': 'Bir kaynağın ürettiği tüm etkin basışları kaldırır.',
    'translate': 'Etkin katalogdaki anahtarı çözer ve metindeki değişkenleri yerleştirir.',
    'cache_info': 'Türlerine göre önbelleğe alınmış kaynak sayılarını verir.',
    'preload': 'Kaynakları ilk kullanımdan önce önbelleğe alır.',
    'unload': 'Belirtilen kaynak için önbellek girdisini kaldırır.',
    'defer': 'İlgili kapsam canlı kaldığı sürece ertelenmiş çağrıyı yürütür.',
    'members': 'Kapsamın veya grubun bağlı nesnelerini verir.',
    'map_to_local': 'Karo hücresini TileMap’in yerel koordinatına çevirir.',
    'local_to_map': 'TileMap’in yerel koordinatından karo hücresini bulur.',
    'erase_cell': 'Katmandaki belirtilen karo hücresini temizler.',
    'cells': 'Katmanın hücre konumlarını ve karo atamalarını taşır.',
    'chunk': 'Karo verilerinin işlendiği hücre grubudur.',
    'tile_size': 'Bir karonun piksel boyutudur.',
    'tile_id': 'Karonun tileset içindeki numarasıdır.',
    'firstgid': 'Tileset’in Tiled haritasındaki ilk genel karo kimliğidir.',
    'tilesets': 'Haritaya ekli karo kaynaklarını verir.',
    'autotiles': 'Komşuluk kurallarıyla seçilen otomatik karo tanımlarıdır.',
    'paint_terrain': 'Hücreye arazi atar ve komşu karo seçimlerini günceller.',
    'navigation': 'Haritanın rota bulma verilerine erişim sağlar.',
    'follow': 'Kameraya izlenecek nesneyi ve takip ayarını verir.',
    'bounds': 'Hareket, çizim veya sorgunun dikdörtgen sınırlarıdır.',
    'shake': 'Geçici kamera sarsıntısı başlatır.',
    'stop_shake': 'Sürmekte olan kamera sarsıntısını bitirir.',
    'zoom': 'Kameranın yakınlaştırma oranıdır.',
    'floor_probe': 'Karakterin altındaki zemini arayan fizik sorgusudur.',
    'floor_layers': 'Zemin temasında dikkate alınacak fizik katmanlarıdır.',
    'wall_layers': 'Duvar temasında dikkate alınacak fizik katmanlarıdır.',
    'gravity_scale': 'Dünya yerçekiminin gövdeye uygulanan çarpanıdır.',
    'jump': 'Karaktere yukarı doğru sıçrama hızı verir.',
    'teleport': 'Gövdeyi normal hareket adımını kullanmadan konumlandırır.',
    'safe_margin': 'Karakterin temas sorgularındaki mesafe payıdır.',
    'motion_mode': 'Karakterin zeminli veya serbest hareket modelidir.',
    'up_direction': 'Zemin ve tavan ayrımı için kullanılan yukarı vektörüdür.',
    'monitoring': 'Alan algılamasının çalışıp çalışmadığını belirler.',
    'monitorable': 'Alanın diğer algılayıcılar tarafından görülmesini belirler.',
    'angular_velocity': 'Birim zamanda gerçekleşen açısal değişimdir.',
    'linear_velocity': 'Gövdenin doğrusal hız vektörüdür.',
    'occluder': 'Işığı keserek gölge oluşturacak çizim geometrisidir.',
    'energy': 'Işığın parlaklık çarpanıdır.',
    'mask': 'Katılım veya çizim filtresini belirleyen bit maskesidir.',
    'alive_count': 'O anda etkin olan parçacık sayısıdır.',
    'color_ramp': 'Parçacığın ömrü boyunca örneklenen renk geçişidir.',
    'emitting': 'Yayıcının yeni parçacık üretip üretmediğini belirler.',
    'seed': 'Yinelenebilir rastgelelik için başlangıç değeridir.',
    'lifetime': 'Parçacığın yaşama süresidir.',
    'bbcode_enabled': 'Zengin metinde BBCode etiketlerini yorumlar.',
    'clip_text': 'Metni kontrolün görünür alanıyla sınırlar.',
    'editable': 'Metnin kullanıcı tarafından değiştirilebilirliğini belirler.',
    'secret': 'Girdi karakterlerini gizler.',
    'secret_character': 'Gizli girdide her karakter yerine gösterilen işarettir.',
    'h_scrollbar': 'Yatay kaydırma çubuğuna erişim verir.',
    'v_scrollbar': 'Dikey kaydırma çubuğuna erişim verir.',
    'grab_focus': 'Klavye odağını bu kontrole alır.',
    'release_focus': 'Kontrolün klavye odağını bırakır.',
    'select_all': 'Tüm metni veya seçilebilir öğeleri seçer.',
    'selected_text': 'Girdi alanındaki seçili metni verir.',
    'selected_indices': 'Seçili liste öğelerinin indekslerini verir.',
    'toggle_mode': 'Düğmenin basılı durumunu tıklamalar arasında korur.',
    'button_pressed': 'Düğmenin basılı durumunu bildirir.',
    'current_tab': 'Etkin sekmenin indeksidir.',
    'context_menu_enabled': 'Sağ tık menüsünü açar veya kapatır.',
    'max_polyphony': 'Oynatıcının aynı anda çalabileceği ses sayısı üst sınırıdır.',
    'volume_db': 'Desibel cinsinden ses düzeyidir.',
    'stream_paused': 'Ses akışının duraklatma durumudur.',
    'attenuation': 'Konumsal sesin mesafeyle azalmasını belirler.',
    'list_slots': 'Kayıtlı oyun yuvalarının adlarını verir.',
})


def signature(value):
    try:
        text = str(inspect.signature(value))
        return re.sub(r'<object object at 0x[0-9a-fA-F]+>', '<sentinel>', text)
    except (TypeError, ValueError):
        doc = inspect.getdoc(value) or ''
        first = doc.splitlines()[0] if doc else ''
        return first[first.index('('):].split(' -> ')[0] if '(' in first and ')' in first else '(…)'


def clean(value):
    return str(value).replace('`', "'").replace('|', r'\|').replace('\n', ' ')


def first_doc(value):
    doc = inspect.getdoc(value) or ''
    line = doc.splitlines()[0] if doc else ''
    if not line or line.startswith(('Initialize self.', 'Return self.', 'Mapping', 'Helper for')) or '(' in line:
        return ''
    return line


ENGLISH_SUMMARIES = {
    'DialogueAssetReference': 'An asset path used by a dialogue, with its source line.',
    'DialogueBox': 'Reveals lines, displays choices and follows the dialogue tree.',
    'DialogueCall': 'Calls a section in another dialogue file and records where to return.',
    'DialogueChoice': 'A player response with a target and optional availability rules.',
    'DialogueFormatError': 'Invalid dialogue syntax or an unresolved branch target.',
    'DialogueGraph': 'Displays dialogue sections and the transitions between them.',
    'DialogueHistory': 'A GUI list of confirmed lines and selected responses.',
    'DialogueHistoryEntry': 'One confirmed line or selected response in the conversation history.',
    'DialogueInput': 'A request for a text or numeric value from the player.',
    'DialogueLine': 'The speaker, text and presentation settings for one line.',
    'DialoguePreview': 'Opens a dialogue playthrough and branch graph for inspection.',
    'DialogueSection': 'Dialogue steps grouped under a named section.',
    'DialogueTranslationReference': 'A dialogue key to resolve through a translation catalog.',
    'DialogueTree': 'Parsed dialogue sections and the links between them.',
    'DialogueWarning': 'A potential flow or reference problem found during analysis.',
    'SpeechBubble': 'Shows a short, localizable line near an entity in the world.',
    'Binding': 'Reads and writes a property on an animation target.',
    'CanvasEffect': 'Holds a shader and its parameters for a canvas.',
    'LightingRenderer': 'Composites lights and shadows.',
    'MeasuredTexture': 'A render texture whose draws count toward frame statistics.',
    'MeasuredWindow': 'A window whose draws count toward frame statistics.',
    'SpriteBatch': 'Collects compatible sprite vertices for one draw.',
    'TileCollisions': 'Creates and updates physics bodies from TileMap data.',
    'TileMapChunk': 'A streamed region’s local map and extra entities.',
    'TileMapStream': 'Loads nearby TileMap regions and removes distant ones.',
    'DecalLayer': 'Stores footprints and other imprints in world coordinates.',
    'FogOfWar': 'Tracks visible and explored cells and draws the fog.',
    'LayeredNavigation': 'Links separate walkable floors that can share coordinates.',
    'ReflectionSurface': 'Reflects selected world layers across a horizontal line.',
    'CircleMask': 'Clips a draw to a local circle.',
    'PolygonMask': 'Clips a draw to a local polygon.',
    'TextureMask': 'Uses a texture’s alpha as a draw mask.',
    'ViewCuller': 'Skips drawables outside the camera view.',
    'Object': 'The engine base type for named objects.',
    'Canvas': 'Sets draw order, camera and parallax behavior, lighting and effects.',
    'CanvasGroup': 'Composites several drawables on one surface before tinting.',
    'Settings': 'A JSON-backed mapping for user settings.',
    'SaveStore': 'Reads and atomically writes named JSON save slots.',
    'SaveError': 'Invalid save content.',
    'Services': 'Named shared objects that live as long as the game.',
    'Signal': 'Connects listeners and calls them when an event is emitted.',
    'Keyboard': 'SFML keyboard constants and direct key queries.',
    'Color': 'An SFML RGBA color.',
    'Vector2': 'An SFML two-component vector.',
    'JoyAxis': 'An analog binding with direction, dead zone and optional device.',
    'JoyButton': 'A controller button binding.',
    'MouseButton': 'A mouse button binding.',
    'Localization': 'Manages the game’s language catalogs and translation lookup.',
    'LocalizedText': 'A translation key and values resolved dynamically by the GUI.',
    'UI': 'Lays out controls and routes focus, pointer and popup events.',
    'Theme': 'Control colors, font, corners and spacing.',
    'Anchor': 'Constants for anchoring a control to the logical screen.',
    'HBox': 'Arranges controls in a row.',
    'VBox': 'Arranges controls in a column.',
    'Grid': 'Arranges controls into columns.',
    'Center': 'Centers controls.',
    'Layout': 'Shared base for control layouts.',
    'Panel': 'Draws a themed surface and border.',
    'Label': 'Draws plain text.',
    'RichLabel': 'Draws formatted text, links and per-character effects.',
    'LineEdit': 'Editable single-line text with an optional password mask.',
    'TextEdit': 'Multiline text with selection, scrolling and line numbers.',
    'BaseButton': 'Shared press, focus, icon and toggle behavior.',
    'Button': 'A standard button with text and an optional icon.',
    'CheckBox': 'A checked or unchecked option.',
    'CheckButton': 'An on/off switch.',
    'TextureButton': 'A button with separate textures for its states.',
    'ItemList': 'A list with single or multiple selection.',
    'OptionButton': 'A dropdown for choosing an item.',
    'TabBar': 'Tab selection and signals for tab interactions.',
    'ColorPickerButton': 'Opens a color picker.',
    'Item': 'An entry displayed in a list or dropdown.',
    'NinePatchRect': 'Resizes a nine-slice texture while preserving its corners.',
    'Range': 'Shared control for a numeric value with lower and upper bounds.',
    'Slider': 'Selects a numeric value by dragging.',
    'SpinBox': 'An editable numeric field with step buttons.',
    'ScrollBar': 'Tracks scroll position and visible page size.',
    'ProgressBar': 'Draws progress as a filled bar.',
    'TextureProgressBar': 'Draws progress using a textured fill.',
    'TouchScreenButton': 'Binds touch presses to an action.',
    'VirtualJoystick': 'Provides a touch direction vector and movement signals.',
    'CharacterEffect': 'The editable appearance of one character in a RichLabel effect.',
    'Sprite': 'Draws a texture, sheet frame or atlas region.',
    'Animation': 'Frames, playback rate and looping for a sprite clip.',
    'MotionAnimation': 'Selects a sprite animation from body movement.',
    'AnimationPlayer': 'Plays named timelines.',
    'Timeline': 'Schedules keyed property values and calls at explicit times.',
    'Tween': 'Changes values over time or schedules a call.',
    'PropertyTweener': 'Interpolation settings for a property in a Tween.',
    'Path2D': 'A curved world-space route sampled by distance.',
    'PathMotion': 'Moves an entity along a curved path.',
    'SpriteAtlas': 'Named image regions that share a texture.',
    'AtlasRegion': 'A pixel rectangle within an atlas texture.',
    'ScreenNotifier': 'Reports camera visibility and can suspend processing off-screen.',
    'Marker': 'A reference position and transform.',
    'Light': 'Light color, intensity, mask and shadow settings.',
    'PointLight': 'A light radiating from a point.',
    'DirectionalLight': 'Light and shadows along a particular direction.',
    'LightOccluder': 'A shape that blocks light.',
    'AmbientLight': 'Applies an ambient color across a canvas.',
    'DayNightCycle': 'Changes the ambient color with the time of day.',
    'Particles': 'A CPU particle simulation and its emitter settings.',
    'TileCell': 'A tile ID, tileset index and flip flags.',
    'MapData': 'Parsed Tiled map data.',
    'MapObject': 'Tiled object geometry and custom properties.',
    'LayerData': 'A parsed Tiled layer.',
    'TileSetData': 'A parsed Tiled tileset.',
    'AutoTile': 'Chooses a tile using a neighbor mask.',
    'PhysicsBody': 'The physics base type for shapes, velocity, masks and contacts.',
    'CharacterBody': 'Controlled movement, platforms, jumping and NPC navigation.',
    'RigidBody': 'A dynamic body moved by forces and impulses.',
    'StaticBody': 'A collision body that stays fixed during the physics step.',
    'AnimatableBody': 'Transfers scripted motion to other physics bodies.',
    'Area': 'Detects entry, exit and overlap without blocking movement.',
    'CollisionObject': 'Collision layer and mask settings.',
    'Collision': 'A physics contact or the result of a ray or shape query.',
    'RayCast': 'An entity that queries the first contact along a line.',
    'ShapeCast': 'An entity that sweeps a circle or box to track the first contact.',
    'Circle': 'A circular collision shape.',
    'Polygon': 'A convex polygon collision shape.',
    'Segment': 'A collision edge with thickness.',
    'PathFollower': 'Moves an NPC along a TileMap route.',
    'AudioListener': 'The listening position for positional audio.',
    'AudioBus': 'Volume and mute state for a group of sounds.',
    'AudioMixer': 'Manages the game’s audio buses and combined output levels.',
    'AudioReverbZone': 'Applies bus reverb based on the listener’s position.',
    'SoundCue': 'Chooses a sound variant and pitch factor on each play.',
    'DebugOverlay': 'Shows debug views, frame timings and draw counts.',
    'DebugConsole': 'Runs diagnostic commands within the game.',
    'PreloadRequest': 'Tracks the status of background asset loading.',
    'GameTask': 'A cancellable coroutine advanced by the game loop.',
    'Transition': 'Controls the timing and appearance of a level transition.',
    'HingeJoint': 'Pivots two bodies at an anchor and optionally limits their angles.',
    'RopeJoint': 'Limits the distance between anchors on two bodies.',
    'SpringJoint': 'Pulls two anchors toward a rest length with a damped spring.',
    'PhysicsMaterial': 'Friction and elasticity for a collision surface.',
    'DragData': 'Data carried from drag source to drop target.',
    'InputHint': 'Shows a key or button hint for the most recently used device.',
    'Tree': 'A hierarchical list with expansion and selection.',
    'TreeItem': 'A tree row’s contents and children.',
    'AssetPack': 'Reads packaged game assets.',
    'AndroidKeyboard': 'Bridges text input to the Android software keyboard.',
    '_BindingCapture': 'Holds a pending input binding capture.',
    '_Callback': 'Runs a callback as a tween step.',
    '_Interval': 'Adds a wait to a tween sequence.',
    '_Ducking': 'Lowers one audio bus while another is active.',
    '_Gestures': 'Tracks actions and values from touch gestures.',
    '_Vibration': 'Carries vibration parameters for the native device.',
    '_Wait': 'Suspends a coroutine until a game-time delay or signal.',
    '_FlagList': 'Stores an ordered collection of flags.',
    '_Drag': 'Holds the state of an active drag.',
    '_DragDrop': 'Tracks the potential drop target and processes the drop.',
    '_LogicalPointerEvent': 'A pointer event in logical screen coordinates.',
    '_Editor': 'Shared editing behavior for text fields.',
    '_Cast': 'Shared base for entities that track collision queries.',
    '_Joint': 'Shared base for joints between two physics bodies.',
    '_LayeredFollower': 'Follows a route crossing multiple navigation floors.',
    '_Mask': 'Base for masks that clip drawing to a region.',
    '_MaskPass': 'Applies a mask on an intermediate draw surface.',
    '_Particle': 'Holds the position and age of a live particle.',
    '_MeasuredTarget': 'Base for render targets whose draw calls are counted.',
    'Game': 'Owns the game loop, registered objects, window and shared services.',
    'Entity': 'A game object with a transform, lifecycle and drawing layer.',
    'EntityScope': 'Keeps a level’s objects, tasks and connections together.',
    'Resources': 'Resolves project asset paths and caches loaded resources.',
    'TileMap': 'Loads and edits tile layers and converts cells to world coordinates.',
    'TiledParser': 'Reads orthogonal and isometric Tiled maps.',
    'TileSet': 'Holds tile artwork, collision data, animations and autotile rules.',
    'TileLayer': 'An editable drawing layer inside a TileMap.',
    'Camera': 'Controls which part of the world appears on screen.',
    'ShaderMaterial': 'Applies a GLSL shader and its parameters to a drawing.',
    'AnimatedSprite': 'Plays frames from a texture or an atlas.',
    'Input': 'Maps keyboard, mouse, controller and touch data to named actions.',
    'AudioPlayer': 'Plays a sound effect or a streamed music track.',
    'PositionalAudio': 'Pans sound and changes its gain based on distance.',
    'PhysicsWorld': 'Steps the simulation and answers collision queries.',
    'Box shape': 'A rectangular collision shape.',
    'Box': 'Arranges controls vertically or horizontally.',
    'Control': 'The shared base for focus, sizing, input and drawing in the GUI.',
    'ProjectConfig': 'Reads doku2d.toml and resolves paths relative to the project.',
    'find_world_path': 'Return waypoints in world coordinates.',
    'set_cell': 'Set the tile at a cell coordinate.',
    'world_to_map': 'Convert a world point to a tile cell.',
    'map_to_world': 'Return the world position at the center of a cell.',
    'physics_fps': 'Fixed physics steps per second.',
    'fps_limit': 'Maximum frame rate. Zero removes the cap.',
    'collision_layer': 'Bitmask describing this body’s collision groups.',
    'collision_mask': 'Bitmask selecting the collision groups to interact with.',
    'pressed': 'Emitted when the button is activated.',
    'value_changed': 'Emitted when the current value changes.',
}


DIALOGUE_BOX_SUMMARIES = {
    'start': (
        'Starts a tree or file at the selected section, using the supplied game state.',
        'Ağacı veya dosyayı belirtilen bölümden, verilen oyun durumuyla başlatır.',
    ),
    'snapshot': (
        'Returns JSON-compatible conversation progress for saving.',
        'Konuşma ilerlemesini kayıt için JSON uyumlu biçimde döndürür.',
    ),
    'restore': (
        'Restores conversation progress against a tree or file and the supplied game state.',
        'Kayıtlı konuşma ilerlemesini ağaç veya dosya ve verilen oyun durumuyla geri yükler.',
    ),
    'confirm': (
        'Reveals the current line or advances the conversation.',
        'Geçerli repliği tamamlar veya konuşmayı ilerletir.',
    ),
    'line_changed': (
        'Emits the current DialogueLine when the displayed line changes.',
        'Gösterilen replik değişince geçerli DialogueLine nesnesini gönderir.',
    ),
    'choice_selected': (
        'Emits the chosen DialogueChoice.',
        'Seçilen DialogueChoice nesnesini gönderir.',
    ),
    'event_triggered': (
        'Emits the event name from a dialogue event directive.',
        'Diyalogdaki olay yönergesinin adını gönderir.',
    ),
    'finished': (
        'Emitted without arguments when the conversation ends.',
        'Konuşma sona erdiğinde argümansız gönderilir.',
    ),
}


def detail(name, value, kind, *, english=False, owner=None):
    if owner == 'DialogueBox' and name in DIALOGUE_BOX_SUMMARIES:
        en, tr = DIALOGUE_BOX_SUMMARIES[name]
        return en if english else tr
    if english:
        if name in ENGLISH_SUMMARIES:
            return ENGLISH_SUMMARIES[name]
        source = value.fget if isinstance(value, property) else value
        if source is not None and (doc := first_doc(source)):
            return doc
        words = name.strip('_').replace('_', ' ')
        if kind == 'signal':
            return f'Emitted on the {words} event.'
        if kind == 'property':
            return f'The current {words} value.'
        return words.capitalize() + '.'
    if name in MEMBER_SUMMARIES:
        return MEMBER_SUMMARIES[name]
    if name in PROTOCOL_METHODS:
        return PROTOCOL_METHODS[name]
    if kind == 'Sinyal':
        return f'`{name}` olayı gerçekleştiğinde gönderilir.'
    head, _, rest = name.partition('_')
    if kind == 'Metot' and head in PREFIXES:
        return f'`{rest or name}` · {PREFIXES[head]}.'
    return f'`{name}` {"ayarı" if kind == "Özellik" else "işlemi"}.'


@cache
def stored_attributes(cls):
    if not cls.__module__.startswith('doku2d.'):
        return set()
    source = ast.parse(dedent(inspect.getsource(cls)))
    result = set()
    for node in ast.walk(source):
        if (isinstance(node, ast.Attribute) and isinstance(node.ctx, ast.Store)
                and isinstance(node.value, ast.Name) and node.value.id == 'self'
                and not node.attr.startswith('_')):
            result.add(node.attr)
    return result


def attributes(cls):
    return set(cls.__dict__.get('__annotations__', {})) | stored_attributes(cls)


def public_member(name):
    return not name.startswith('_') or name in PROTOCOL_METHODS


def anchor(heading):
    return re.sub(r'[^\w -]', '', heading.lower()).replace(' ', '-')


def class_heading(name, group, *, english):
    if name == 'Box':
        if english:
            return 'Box (physics)' if group == 'physics' else 'Box (layout)'
        return 'Box (fizik)' if group == 'physics' else 'Box (yerleşim)'
    return name


def class_members(cls, headings):
    definitions = dict(cls.__dict__)
    fields = attributes(cls)
    seen = set(definitions) | fields
    inherited = defaultdict(list)
    for base in cls.__mro__[1:]:
        base_fields = attributes(base)
        for name in sorted((base.__dict__.keys() | base_fields) - seen):
            if not public_member(name):
                continue
            seen.add(name)
            if base in headings:
                inherited[base].append(name)
            else:
                if name in base.__dict__:
                    definitions[name] = base.__dict__[name]
                if name in base_fields:
                    fields.add(name)
    return definitions, fields, inherited


def reference(language='tr'):
    import doku2d
    from doku2d.android.build_android import build_android
    from doku2d.android.run_android import run_android
    from doku2d.cli import build_atlas, build_project, create_project, run_project
    from doku2d.core.console import DebugConsole
    from doku2d.core.debug import DebugOverlay
    from doku2d.core.tasks import GameTask
    from doku2d.dialogue.tree import DialogueAssetReference, DialogueTranslationReference
    from doku2d.gui.effects import CharacterEffect
    from doku2d.gui.runtime import UI
    from doku2d.physics.physical import PhysicsBody
    from doku2d.rendering.tiledparser import LayerData, TileSetData

    exports = defaultdict(list)
    for name in doku2d.__all__:
        value = getattr(doku2d, name)
        if inspect.isclass(value):
            exports[value].append(name)
    for value in (DebugOverlay, DebugConsole, GameTask, CharacterEffect, UI, PhysicsBody, LayerData,
                  TileSetData, DialogueAssetReference, DialogueTranslationReference):
        if value not in exports:
            exports[value].append(value.__name__)

    internal = {}
    for source in sorted((ROOT/'doku2d').rglob('*.py')):
        if 'template' in source.relative_to(ROOT).parts or source.name == '__main__.py':
            continue
        classes = [node.name for node in ast.parse(source.read_text(encoding='utf-8-sig')).body
                   if isinstance(node, ast.ClassDef)]
        if not classes:
            continue
        parts = source.relative_to(ROOT).with_suffix('').parts
        module = import_module('.'.join(parts[:-1] if parts[-1] == '__init__' else parts))
        for name in classes:
            value = getattr(module, name)
            if value not in exports:
                internal[value] = [name]

    def section(value):
        if value in internal:
            return 'internal'
        return value.__module__.split('.')[1] if value.__module__.startswith('doku2d.') else 'sfml'

    by_section = defaultdict(list)
    for value, names in (exports | internal).items():
        names.sort(key=lambda n: (n != value.__name__, n))
        by_section[section(value)].append((names, value))
    english = language == 'en'
    groups = {'core': 'Game, resources, input and settings', 'config': 'Project settings',
              'rendering': 'Graphics, TileMap and camera', 'animation': 'Animation',
              'physics': 'Physics and navigation', 'audio': 'Audio', 'gui': 'GUI', 'dialogue': 'Dialogue',
              'sfml': 'SFML types', 'internal': 'Internal engine classes'} if english else {
              'core': 'Oyun, kaynaklar, girdi ve ayarlar', 'config': 'Proje ayarları',
              'rendering': 'Çizim, TileMap ve kamera', 'animation': 'Animasyon',
              'physics': 'Fizik ve NPC', 'audio': 'Ses', 'gui': 'Arayüz', 'dialogue': 'Diyalog',
              'sfml': 'SFML türleri',
              'internal': 'Motorun iç sınıfları'}
    headings = {cls: class_heading(names[0], group, english=english) for group, entries in by_section.items()
                for names, cls in entries}
    anchors = {cls: anchor(heading) for cls, heading in headings.items()}
    if len(set(anchors.values())) != len(anchors):
        raise ValueError('API reference class headings need distinct anchors')

    def class_link(cls, label=None):
        return f'[{label or headings[cls]}](#{anchors[cls]})'

    title = 'Doku2D API reference' if english else 'Doku2D API başvurusu'
    index_title = 'Class index' if english else 'Sınıf dizini'
    module_title = 'Module functions' if english else 'Modül işlevleri'
    language_links = ('[TR](api-referencetr.md) · [Documentation](index.md)' if english
                      else '[EN](api-reference.md) · [Belge dizini](indextr.md)')
    rows = [f'# {title}', '', language_links, '', '<!-- Generated by tools/generate_api_reference.py -->', '',
            f'## {index_title}', '']
    for group, title in groups.items():
        links = [(headings[cls], class_link(cls)) for names, cls in by_section.get(group, ())]
        links += [(alias, class_link(cls, alias)) for names, cls in by_section.get(group, ()) for alias in names[1:]]
        if links:
            rows.append(f'- **{title}** · ' + ' · '.join(link for _, link in sorted(links, key=lambda item: item[0].casefold())))
    rows += [f'- [{module_title}](#{anchor(module_title)})', '']
    if english:
        rows += [f'{len(exports)} public or returned types and {len(internal)} internal classes.',
                 'Each class lists constructors and public members. Inherited members link to the class that defines them.',
                 'Internal classes are implementation details.', '']
    else:
        rows += [
            f'{len(exports)} genel sınıf veya dönüş türü ve {len(internal)} iç sınıf listelenir.',
            'Kurucular ve açık üyeler gösterilir. Kalıtılan üyelerin açıklaması onları tanımlayan sınıftadır.',
            'Motorun iç sınıfları uygulama ayrıntısıdır.', '']
    labels = {'Sinyal': 'Signal', 'Metot': 'Method', 'Özellik': 'Property',
              'Özellik (salt okunur)': 'Property (read-only)'}
    for group, title in groups.items():
        if group not in by_section:
            continue
        rows += [f'## {title}', '']
        for names, cls in sorted(by_section[group], key=lambda item: (item[1].__module__, item[0][0])):
            name = names[0]
            source = inspect.getsourcefile(cls) if group != 'sfml' else None
            where = ''
            if source:
                line = inspect.getsourcelines(cls)[1]
                where = f' [{"Source" if english else "Kaynak"}](../{Path(source).resolve().relative_to(ROOT).as_posix()}#L{line})'
            summary_key = 'Box shape' if name == 'Box' and group == 'physics' else cls.__name__
            summaries = ENGLISH_SUMMARIES if english else CLASS_SUMMARIES
            desc = summaries.get(summary_key)
            if not desc:
                desc = (first_doc(cls) or f'{name} engine type.') if english else f'{name} motor türü.'
            heading = headings[cls]
            rows += [f'### {heading}', '', desc + where, '',
                     f'{"Constructor" if english else "Kurucu"}: `{name}{clean(signature(cls))}`.', '']
            bases = [class_link(base) if base in anchors else f'`{base.__name__}`'
                     for base in cls.__bases__ if base is not object]
            if bases:
                rows += [('Base type: ' if english else 'Üst tür: ') + ', '.join(bases) + '.', '']
            if len(names) > 1:
                rows += [('Alias: ' if english else 'Eş ad: ') + ', '.join(f'`{alias}`' for alias in names[1:]) + '.', '']
            members, constants = [], []
            definitions, annotations, inherited = class_members(cls, headings)
            for member in sorted(set(definitions) | annotations):
                if not public_member(member):
                    continue
                value = definitions.get(member)
                if isinstance(value, doku2d.Signal):
                    kind, display = 'Sinyal', member
                elif isinstance(value, property) or inspect.isgetsetdescriptor(value) or inspect.ismemberdescriptor(value) or member in annotations:
                    kind, display = 'Özellik', member
                    if isinstance(value, property) and value.fset is None:
                        kind += ' (salt okunur)'
                elif callable(value) or isinstance(value, (classmethod, staticmethod)):
                    kind, display = 'Metot', member + signature(getattr(cls, member))
                elif member in definitions:
                    constants.append(member)
                    continue
                else:
                    continue
                description_kind = labels[kind].split(' (')[0].lower() if english else kind.split(' (')[0]
                members.append((display, labels[kind] if english else kind,
                                detail(member, value, description_kind, english=english, owner=cls.__name__)))
            if members:
                rows += ['| Member | Type | Summary |' if english else '| Üye | Tür | Kısa bilgi |', '|---|---|---|']
                rows += [f'| `{clean(display)}` | {kind} | {clean(desc)} |' for display, kind, desc in members]
                rows.append('')
            if constants:
                rows += [('Constants and defaults: ' if english else 'Sabitler ve öntanımlar: ') +
                         ', '.join(f'`{value}`' for value in constants) + '.', '']
            if inherited:
                rows += ['Inherited members' if english else 'Kalıtılan üyeler', '']
                for base, names in inherited.items():
                    rows.append(f'- {class_link(base)} · ' + ', '.join(f'`{member}`' for member in names))
                rows.append('')
    rows += [f'## {module_title}', '']
    public_functions = [getattr(doku2d, name) for name in doku2d.__all__ if inspect.isroutine(getattr(doku2d, name))]
    for func in (*public_functions, create_project, run_project, build_project, build_atlas, build_android, run_android):
        description = {'tr': 'Metni oyunun etkin dilinde çözülmek üzere işaretler.',
                                         'analyze_dialogue': 'Ulaşılamayan bölümleri ve tüm yanıtları kapatabilen durumları bulur.',
                                         'create_project': 'Boş dizinde başlangıç projesi oluşturur.',
                                         'run_project': 'Projenin giriş dosyasını çalıştırır.',
                                         'build_project': 'Projeyi Nuitka ile bağımsız bir masaüstü uygulamasına derler.',
                                         'build_atlas': 'PNG dosyalarını ortak atlas görseline ve JSON tanımına yerleştirir.',
                                         'build_android': 'Android test APK’sı veya imzalı AAB üretir.',
                                         'run_android': 'Android oyununu derler, cihaza kurar ve açar.'}.get(func.__name__, '')
        if english:
            description = {'tr': 'Mark text to be resolved in the active locale.',
                                             'analyze_dialogue': 'Find unreachable sections and states that can block all responses.',
                                             'create_project': 'Create a starter in an empty directory.',
                                             'run_project': 'Run the project entry point.',
                                             'build_project': 'Compile the project with Nuitka into a standalone desktop application.',
                                             'build_atlas': 'Pack PNGs into a shared atlas image and JSON definition.',
                                             'build_android': 'Build a debug APK or signed release AAB.',
                                             'run_android': 'Build, install and launch on an Android device.'}.get(func.__name__) or first_doc(func)
        rows += [f'- `{func.__module__}.{func.__name__}{signature(func)}`. {description}'.rstrip(), '']
    return '\n'.join(rows).rstrip() + '\n'


def check_documentation_links():
    @cache
    def markdown(path):
        return re.sub(r'(?ms)^\s*```[^\n]*\n.*?^\s*```[^\n]*$', '', path.read_text(encoding='utf-8'))

    files = [*(ROOT/name for name in ('README.md', 'READMEtr.md', 'CHANGELOG.md', 'CHANGELOGtr.md')),
             *sorted((ROOT/'docs').rglob('*.md')),
             *sorted((ROOT/'doku2d'/'cli'/'template').glob('README*.md')),
             *sorted((ROOT/'examples'/'starter_project').glob('README*.md'))]
    errors = []
    for source in files:
        for link in re.findall(r'\[[^\]\n]+\]\(([^)\s]+)\)', markdown(source)):
            parsed = urlsplit(link)
            if parsed.scheme or parsed.netloc:
                continue
            target = (source.parent / unquote(parsed.path)).resolve() if parsed.path else source
            if not target.exists():
                errors.append(f'{source.relative_to(ROOT)}: missing {link}')
            elif parsed.fragment and target.suffix == '.md':
                headings = re.findall(r'^#{1,6} (.+)$', markdown(target), re.MULTILINE)
                if unquote(parsed.fragment) not in {anchor(heading) for heading in headings}:
                    errors.append(f'{source.relative_to(ROOT)}: missing heading {link}')
    if errors:
        raise SystemExit('\n'.join(errors))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    for language, destination in DESTINATIONS.items():
        rendered = reference(language)
        if args.check:
            if not destination.is_file() or rendered != destination.read_text(encoding='utf-8'):
                raise SystemExit(f'{destination.name} is stale. Run tools/generate_api_reference.py.')
        else:
            destination.write_text(rendered, encoding='utf-8')
    if args.check:
        check_documentation_links()


if __name__ == '__main__':
    main()
