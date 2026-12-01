# Doku2D 1.0 belge yapılacakları

[EN](documentation-todo-en.md)

1. [x] **Türkçe ve İngilizce belgeleri ayrı dosyalarda oluştur.** Kök dizinde
   İngilizce `README.md` ve Türkçe `READMEtr.md` olsun. Her ikisi de kısa
   motor tanıtımı, kurulum komutları ve örnek projelerle sınırlı kalsın.
   En altta `Belgeler` başlığı altında **EN** ve **TR** bağlantıları, `docs/`
   içindeki ilgili belge giriş sayfasına gitsin. Mevcut `doc/` içeriği `docs/`
   altına taşınırken iç bağlantıları, belge üreticisinin çıktı yolunu ve GitHub
   doğrulamasını güncelle.
2. [x] **İlk kurulum yolunu sadeleştir.** README ve ilk derste PyPI'den kurulum,
   `doku2d create` ve `doku2d run` ile başla. Motoru geliştirmek için depodan
   kurulumu ayrı bir bölümde anlat. Hangi örneğin depo kopyasını istediğini belirt.
3. [x] **Platform ve dağıtım rehberini güncelle.** Windows, Linux, macOS ve
   Android için oyunu çalıştırma, oyunu paketleme ve doğrulama durumunu göster.
   Masaüstü `.dist` klasörü, test APK'sı, imzalı AAB ve `.dpk` varlık korumasını
   karşılaştır. Debug imzasının otomatik olduğunu, AAB için geliştiricinin
   yükleme anahtarını hazırladığını açıkça yaz.
4. [x] **Eğitimleri EN ve TR olarak ayır.** `docs/tutorials/en/` ve
   `docs/tutorials/tr/` içinde dersleri aynı sıra ve kapsamla yayımla. Örneğin
   `tutorial1.md` ile `tutorialtr1.md` aynı konuyu işlesin. Ders sayısını
   konuya göre belirle. Tek bir küçük oyun geliştir. İki dil de aynı çalışan
   örnek dosyalarını kullansın. Her ders tek bir hedefe odaklansın ve önceki dersten
   devam etmesi gerekiyorsa hangi dosyadan başlanacağını söylesin. Her derste
   gereken dosyaları, komutun çalıştırılacağı dizini, çalışan kodu ve beklenen
   sonucu sırayla göster. Son üç dersi Windows, Linux ve Android dağıtımına ayır. Shader örneğini efekt
   rehberinde tut.
5. [x] **Her motor modülü için iki dilde kullanım rehberi yaz.** `docs/`
   girişinde arayüz, grafik ve TileMap, animasyon, ses, yapay zekâ ve yol bulma,
   fizik, diyalog, çekirdek ve girdi, proje araçları ve Android bölümlerine
   bağlantı ver. Motorun modüllerini ve belgelenen özelliklerini kaynakla eşleştir.
   Her rehber geliştiricinin sorusuyla ve en kısa çalışan örnekle başlasın. Yeni kavramı ilk kullanıldığı
   yerde açıkla. Her iki dilde tüm belgeler aynı açıklık ve kapsama sahip olsun.
6. [x] **API rehberini ve örnekleri 1.0 ile uyumlu hâle getir.** README'de
   `EntityScope` adını kullan. `Path2D` hakkındaki eski geçiş notunu düzelt.
   Her iki dildeki API başvurusunu aynı sınıf, metot ve özellik listesine dayandır.
   Başlarına `TileMap` gibi sınıf adlarından ilgili başlığa atlayan dizinler ekle.
   Kalıtılan metot, özellik ve sinyalleri de sınıfın altında göster ve tanımlarına bağla.
7. [x] **Eskimiş kodu, belgeleri ve depo içeriğini temizle.** Değişmiş adları,
   ayarları ve komutları kodda ve her iki dildeki belgelerde güncelle. Kaldırılmış
   özelliklere ait kalıntıları ve artık kullanılmayan araç, örnek ve testleri
   kaldır. Önce başvurularına, paketleme akışına, CI kullanımına ve yerine geçen
   içeriğe bak. Desteklenen API'yi ve geçerli davranışı doğrulayan testleri koru.
8. [x] **Yayımdan önce belge yollarını ve komutları doğrula.** İki dilin giriş
   sayfalarından derslere, API'ye ve dağıtım rehberlerine ulaşılabildiğini kontrol
   et. Temiz ortamda kurulum, ilk oyun ve paketleme komutlarını sırayla dene.
9. [x] **Tamamlanan değişiklikleri `CHANGELOG.md` dosyasına yaz.** Belge yapısı,
   API ve şablon güncellemeleri ile kaldırılan kod, araç, örnek ve testleri
   ilgili sürüm başlığı altında kaydet.

Uygulama sırası **envanter ve temizlik → rehber taslağı → iki dilde yazım → komut ve bağlantı doğrulaması**.

Temiz RC4 kurulumunda derslerin kodları açıldı. Işık toplama, kayıt, sıfırlama
ve yükleme çalıştı. Windows çıktısı kaynak klasör dışından açıldı. Android
test APK'sı x86-64 emülatörde başladı ve ARM64 AAB'nin imzası doğrulandı.
Linux çıktısı Ubuntu 24.04 üzerinde üretildi ve uyumlu Mesa kitaplıklarıyla
WSLg'de kaynak klasörün dışından açıldı. macOS masaüstü çıktısı doğrulanmadı.
