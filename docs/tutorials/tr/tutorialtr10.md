# 10. Linux uygulaması derle

[EN](../en/tutorial10.md) · [Ders dizini](index.md) · [Önceki](tutorialtr9.md) · [Sonraki](tutorialtr11.md)

**Hedef.** Ubuntu 24.04 masaüstünde veya WSLg'de Linux x86-64 için çalıştırılabilir dosya üret.

1. `main.py`, `doku2d.toml` ve `assets/` dosyalarını `~/projects/grove` gibi bir klasöre kopyala. WSLg'de Linux dosya sisteminde çalış. Derleme için ayrı Linux sanal ortamı oluştur.
2. Ubuntu'da derleme ve grafik kitaplıklarını kur.

```sh
sudo apt update
sudo apt install python3-venv python3-dev build-essential patchelf \
  libxrender1 libxrandr2 libxcursor1 libxi6 libudev1 libgl1-mesa-dri libglx-mesa0 libopengl0
```

3. Linux'taki proje kopyasından çalıştır.

```sh
cd ~/projects/grove
python3 -m venv .venv
source .venv/bin/activate
python -m pip install "doku2d[build]>=1.0.0rc5,<2"
doku2d run --frames 3
doku2d build
./dist/grove.dist/grove.bin --frames 3
```

4. `dist/grove.dist` klasörünün tamamını paylaş. Kaynak dışındaki bir kopyadan `grove.bin` dosyasını aç. Oyunu destekleyeceğin Linux dağıtımında ve işlemci mimarisinde dene. Grafik kitaplıkları hedef sistemden gelir.

**Kontrol.** `.bin` açılır ve haritayı okur. Ekran hatasında grafik oturumunu kontrol et. Oynamak için Linux masaüstü veya WSLg kullan. Grafik oturumu olmayan test makinesinde `xvfb` ve `xauth` varsa `xvfb-run -a ./dist/grove.dist/grove.bin --frames 3` çalıştır. Şifreli derleme için `libssl-dev` ve `protection` eklentisini kurup `--protect-assets` kullan. [Masaüstü rehberi](../../buildtr.md)

WSLg pencereyi açarken `BadMatch` hatası verirse Ubuntu'daki Mesa paketlerinin birlikte güncel olduğunu kontrol et. Açık grafik oturumunda yazılımla çizimi denemek için `LIBGL_ALWAYS_SOFTWARE=1 ./dist/grove.dist/grove.bin --frames 3` çalıştır.
