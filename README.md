# Ekran 92

Bugünün gerçek haberlerini 1992 televizyon ekranında sunan retro bülten. Sabah ve akşam birer baskı çıkar.

- **`index.html`**: son bülten. Dosyayı indirip tarayıcıda aç, "Yayını başlat"a bas.
- **[Releases](../../releases)**: her baskının Reels videoları, X videoları ve kapakları. Genel bülten ve her haber için ayrı.
- **`arsiv/<baskı>/metinler.md`**: paylaşım metinleri, X metin gönderileri ve kaynaklar.
- **`veri/`**: baskıların verisi. **`GOREV.md`**: yeni baskı hazırlama rehberi.

Üretmek için: `./kur.sh`, sonra `python3 uret.py veri/<baskı>.json`. Linux, Python 3 ve ffmpeg gerekir.

## Notlar

Ekran 92 kurmaca bir kanaldır ve hiçbir gerçek kanalla ilgisi yoktur. Haberler gerçek, görüntüler çizim, spiker sesi yapaydır.

Yazı tipi Jost (SIL Open Font License, `yazitipi/`). Spiker sesi Piper `tr_TR-fahrettin-medium` (veri kümesi CC0). Haber fonu Stable Audio ile üretildi, diğer müzikler bu proje için sentezlendi.
