# Sürüm notları

[EN](CHANGELOG.md)

## 1.0.0

- Diyalog akışı, çalışma zamanı tanılaması, parçalı harita yükleme ve modül örnekleri dahil olmak üzere Türkçe ve İngilizce motor rehberlerinin kapsamı eşitlendi.
- Başlangıç yönergeleri, belgelendirme listesi ve API açıklamaları iki dilde eşleştirildi.
- Doku2D'nin ilk kararlı sürümü yayımlandı.

## 1.0.0rc6

- Windows derlemesinde konsol penceresini kapatmak için `build.windows_console` eklendi. Debug çizimi kamera dışındaki şekilleri atlar. Aynı atlası kullanan karo parçalarında animasyon ilerlerken yalnızca değişen karolar güncellenir.
- Masaüstü uygulaması yeniden derlenirken paket içindeki proje kayıt dizini korunur.
- Piksel hizalama açıkken dönmeyen kamera ve tam sayı ölçekli çıktı ekran pikseline hizalanır. Uyumlu sprite'lar gruplu çizilmeye devam eder. Harita parçaları animasyon zamanını paylaşır ve alan algılayıcıları yalnızca seçili çarpışma katmanlarını tarar.
- Bölüm geçişinin iptali düzeltildi. Önceden yüklenen kaynaklar yeni bölümle birlikte temizlenir. Kurulum sırasında iptal edilen geçiş eski bölümü ve kamerayı korur.
- Bozuk `settings.json` varsa oyun varsayılan tercihlerle açılır ve yeni tercihler kaydedilmeden önce dosyanın yedeği alınır. Okuma sırasında silinen kayıt yuvası verilen varsayılan değeri döndürür.
- Bir ADB kurulumu veya WSL aygıt sorgusu hata verdiğinde Android cihaz seçimi çalışan ADB ile devam eder.
- Eklendiği karede kaldırılan nesne ve servisler kaydolmaz. Başarısız sahne değişiminde kuyruğa alınan nesneler temizlenir. Yeniden bağlanan sinyal dinleyicisi bir sonraki yayını bekler.
- Eğitim, temiz RC4 kurulumu, bağımsız Windows ve Linux çıktıları, Android emülatör APK'sı ve imzalı Android AAB ile doğrulandı.
- Yeni proje şablonlarındaki `doku2d.toml` ve `pyproject.toml` ayarlarına satır
  sonu açıklamaları eklendi. İsteğe bağlı Doku2D ayarları yorumlu geliyor.
- API başvurusuna tıklanabilir sınıf dizini ve kalıtılan üyelere bağlantılar
  eklendi. Başvuruya Android derleme ve çalıştırma işlevleri de dahil edildi.
- Kök README ve kullanım rehberleri Türkçe ve İngilizce olarak ayrıldı.
  Belgeler `docs/` altına taşındı ve modüllere göre düzenlendi.
- Eski eğitim dizisinin yerini aynı örnek oyunu geliştiren 11 eşleşmiş ders
  aldı. Son üç ders Windows ve Linux masaüstü çıktısını, Android APK'sını ve
  imzalı AAB'yi anlatır.
- İki API başvurusu ortak sınıf ve üye envanterinden üretiliyor. GitHub
  doğrulaması başvuruların güncelliğini ve yerel belge bağlantılarını denetler.
- Geçiş notlarından kaldırılmış prototip bilgileri temizlendi. Çalışan
  `EntityScope`, `Path2D` ve `ShaderMaterial` kullanımı belgelendi.
- Başlangıç projesine Türkçe README eklendi. Dolu varlık klasörlerindeki
  `.gitkeep` ve artık şablonda bulunmayan dosyalara ait kopyalama istisnaları kaldırıldı.

## 1.0.0rc4

- 1.0 özellik kapsamı donduruldu. Kararlı sürüme kadar hata düzeltmeleri,
  uyumluluk, doğrulama ve belge güncellemeleri alınacak.
- Android release derlemesi imzalı AAB üretir. Masaüstü ve Android paketleri,
  proje ayarıyla her varlığı ayrı anahtarla şifrelenmiş `.dpk` içinde taşıyabilir.
  GitHub doğrulaması açık varlıkları ve geçici anahtar dosyalarını denetler.
- F3 kare geçmişi, asenkron oyun görevleri, bölüm kaynak önbelleği ve HUD'dan
  bağımsız dünya hızı eklendi. Masaüstü ve Android arka plan geçişlerinde
  takılı girişleri temizler.
- Dokunma jestleri, Android güvenli ekran kenarları, kumanda ipucu simgeleri
  ve desteklenen cihazlarda titreşim eklendi.
- TileMap değişen çarpışma parçalarını yeniler. İzometrik haritalar, Tiled
  işaretçilerinden nesne üretimi, katmanlı yol bulma, görüş alanı, keşif sisi,
  fizik malzemeleri ve fizik bağlantıları eklendi.
- Eğri rotalar, çizim maskeleri, yüzey yansımaları, yüzey izleri, piksel
  hizalama ve dokuz dilimli çerçevelerde desenli kenar tekrarı eklendi.
- Ses varyasyonları, yankı bölgeleri, engel arkasında ses azaltma, ses
  önceliği, müzik döngü aralıkları ve parçalar arası geçiş eklendi.

## 1.0.0rc3

- `doku2d build android` ARM64 telefonlar ve x86-64 emülatörler için
  APK paketi oluşturuyor. Bağımsız derleme betiği Windows’ta WSL2’yi,
  x86-64 Linux’ta yerel araçları ve macOS’ta Docker’ı kullanıyor.
- Android derlemesi proje içinde düzenlenebilir manifest ve kaynak
  dosyaları oluşturuyor. Sonraki derlemeler bu değişiklikleri kullanıyor.
- `doku2d run android` cihazı seçip APK’yı kuruyor, oyunu açıyor ve
  uygulama günlüklerini terminale aktarıyor.
- `LineEdit` ve `TextEdit` Android sistem klavyesini kullanıyor.
  Klavye açıkken oyun görüntüsü kalan alana sığıyor.
- Yeni projeler varsayılan Doku2D pencere ve uygulama ikonuyla geliyor.
  Projeye özel pencere ikonu ve Windows uygulama ikonu destekleniyor.

## 1.0.0rc2

- Diyalog dosyaları, koşullu ve süreli seçimler, oyuncu girişi, ortak alt
  konuşmalar, konuşma içi kayıt noktaları ve konuşma geçmişi. Yerelleştirme, portreler, ses,
  metin efektleri ve karaktere bağlı konuşma balonları.
- Diyalog önizlemesi, tıklanabilir dal haritası, otomatik yenileme ve
  dosya satırını gösteren akış, varlık ve çeviri uyarıları.
- Tree, arayüz genelinde sürükle-bırak, girdi bağlamları, tuş atama ve
  gamepad ipuçları. Otomatik ses kısma ve F3 üzerinden geliştirici konsolu.
- Arka planda varlık yükleme ve bölüm geçişleri. Canvas Y sıralaması,
  hareket interpolasyonu, yönlü animasyon ve animasyon işaretleri.
- Parçalı TileMap yükleme, parçalar arası NPC navigasyonu, şekil
  taramaları, zıplama yardım ayarları ve yeni örnek galeri ekranları.
- `Scripts/doku2d` başlatıcısı ve PNG klasörlerinden sprite atlası
  üreten `doku2d atlas` komutu.
- Shader desteği olmayan Windows grafik ortamlarında başlangıç oyunu
  açılıyor. Ortam rengi ve CanvasGroup saydamlığı temel çizimle çalışıyor.

## 1.0.0rc1

- Oyun döngüsü, `Entity`, katmanlı `Canvas`, bölüm kapsamları, sinyaller,
  girdi eşleme, kayıt/yükleme ve ayar API'leri.
- Tiled içe aktarma, katmanlı TileMap, animasyonlu autotile, grid üzerinden
  yol bulma ve `NavigationAgent` ile NPC yol takibi.
- Pymunk tabanlı fizik, karakter hareketi, tek yönlü platformlar, alanlar
  ve ışın sorguları.
- Sprite ve atlas animasyonu, sprite batching, görünürlük elemesi ve ekran
  giriş/çıkış bildirimleri. Gölge, parçacık, shader materyali, CanvasGroup
  ve gece-gündüz için ortam rengi.
- Boyutlandırılabilir UI, tema ve yerelleştirme, metin ve liste kontrolleri,
  kamera, konumsal ses ve geliştiricinin değiştirebildiği F3 paneli.
- `doku2d create`, `run` ve Nuitka tabanlı `build`. Şablon oyunda kayıt
  yüklenirken yeniden eklenen nesneler artık bölümleriyle birlikte temizleniyor.
- On adımlı eğitim, sınıf başvurusu ve temiz kurulumdan bağımsız uygulamaya
  kadar otomatik sürüm doğrulaması.

Belgelendirilmiş Windows ve Linux kapsamı, macOS durumu ve bağımlılıklar
[platform rehberinde](docs/buildtr.md). 1.0 sonrası genel API kapsamı
[uyumluluk notlarında](docs/apitr.md).
