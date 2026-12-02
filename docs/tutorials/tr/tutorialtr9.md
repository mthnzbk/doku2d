# 9. Windows uygulaması derle

[EN](../en/tutorial9.md) · [Ders dizini](index.md) · [Önceki](tutorialtr8.md) · [Sonraki](tutorialtr10.md)

**Hedef.** Windows x64 için `.exe` üret ve kaynak klasörü dışında aç.

1. Windows PowerShell ve oyunu açtığın Windows sanal ortamını kullan. `doku2d.toml` dosyasının olduğu `grove/` klasörüne gir. Oyunun açıldığını kontrol edip derle.

```powershell
python -m pip install "doku2d[build]>=1.0.0rc6,<2"
doku2d run --frames 3
doku2d build
```

2. İlk derleme, derleyici veya yardımcı araç indirmek için onay isteyebilir. Terminalde yanıt ver. Derleyici hatası çıkarsa Nuitka'nın gösterdiği hatayı giderip yeniden dene. `build.icon`, çalıştırılabilir dosya için `assets/icon.ico` kullanır.

3. Komut çıktı yolunu yazar. `app_id = "grove"` için PowerShell'de çalıştır:

```powershell
& .\dist\grove.dist\grove.exe --frames 3
```

4. `dist/grove.dist` klasörünün tamamını kopyala veya zip olarak sıkıştır. Kaynak klasöründen farklı bir yere çıkartıp `grove.exe` dosyasını aç. Haritayı, toplama sesini, kayıt ve yüklemeyi dene.

Derlenen oyunu konsol penceresi olmadan açmak için `doku2d.toml` dosyasındaki
mevcut `[build]` tablosuna `windows_console = false` ekle ve yeniden derle.

**Kontrol.** Oyun Python sanal ortamın olmadan açılır. Kopyaladıktan sonra eksik dosya hatası alırsan DLL'lerin ve varlık klasörünün de taşındığından emin ol. Şifreleme için `protection` eklentisini kurup `--protect-assets` kullan. [Masaüstü rehberi](../../buildtr.md) · [Nuitka derleyici gereksinimleri](https://nuitka.net/user-documentation/user-manual.html)
