# Üçüncü taraf bileşenler

[EN](THIRD_PARTY.md)

Android şablonu CPython, SFML, PySFML ve Doku2D'nin fizik bağımlılıklarını
uygulamaya dahil eder.

| Bileşen | Sürüm veya kaynak | Lisans ve bildirimler |
| --- | --- | --- |
| CPython | 3.13.9, python.org | Python Software Foundation License ve beraberindeki bildirimler |
| SFML | 3.0.2, SFML/SFML | zlib lisansı |
| PySFML | 3.0.2.0, intjelic/python-sfml | zlib lisansı |
| Pymunk ve Munk2D | 7.3.1 ve paketteki kaynak | MIT lisansları |
| CFFI | 2.0.0 | MIT lisansı |
| FreeType | SFML'nin sabitlediği kaynak | FreeType lisansı, dağıtılan FTL.TXT dosyasına bak |
| FLAC, Ogg, Vorbis | SFML'nin sabitlediği kaynaklar | Kaynaklardaki COPYING bildirimleri |
| miniaudio, minimp3, stb, glad | SFML ile gelen başlık dosyaları | Kaynak başlıklarındaki bildirimler |
| OpenSSL, SQLite, libffi, bzip2, xz | CPython Android kaynak bağımlılıklarının sürümleri | CPython Android derleme kaynakları ve bileşenlerin lisansları |
| Android NDK libc++ | r28c | LLVM üçüncü taraf bildirimleri |

Orijinal kaynak arşivlerinin adresleri ve SHA-256 özetleri
`sources.lock.json` dosyasındadır. CPython'un `Android/android.py` dosyası
yerel bağımlılıkların tam sürümlerini de listeler. Şablon CPython kaynağında
yalnızca `Android/android-env.sh` dosyasında seçilen NDK sürümünü r27d'den
r28c'ye çevirir.

`scripts/prepare_sfml.py`, Android SFML derlemesini uygulamaya özel
depolamadaki mutlak yolları açacak ve ekran dışı çizimde kullanılan eksik
EGL pbuffer kurucusunu sağlayacak biçimde düzenler.

Derleme, kaynaklardan toplanabilen bildirimleri uygulamanın
`assets/notices` klasörüne ekler. Bu demoyu yeniden dağıtırken veya
genişletirken bildirimleri koru.
