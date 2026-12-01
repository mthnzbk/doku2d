# 1. Kurulum ve ilk proje

[EN](../en/tutorial1.md) · [Ders dizini](index.md) · [Sonraki](tutorialtr2.md)

**Hedef.** Başlangıç oyununu aç ve düzenleyeceğin dosyaları bul.

1. Python 3.11 veya üzerini kullan. Oyunun oluşturulacağı üst klasörde terminal aç, bir sanal ortam oluştur ve etkinleştir.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Linux'ta `python3 -m venv .venv` ve `source .venv/bin/activate` kullan. Gerekirse [Linux derleme dersindeki](tutorialtr10.md) kitaplıkları kur.
Windows'ta Python 3.11 veya 3.12 kullanıyorsan `-3.13` yerine kendi sürümünü yaz.

2. Motoru PyPI'den kur, projeyi oluştur ve aç.

```sh
python -m pip install "doku2d>=1.0.0rc5,<2"
doku2d create grove
cd grove
doku2d run
```

3. WASD veya oklarla yürü. Pencereyi kapat. Kod için `main.py`, ayarlar için `doku2d.toml`, görseller ve haritalar için `assets/` klasörünü aç. Diğer derslerde terminali `grove/` klasöründe tut.

**Kontrol.** Başlangıç oyunu açıldı ve karakter hareket etti. Dördüncü ders için şablonun varlıklarını sakla. Terminal `doku2d` komutunu bulamazsa etkin ortamda `python -m doku2d` kullan.
