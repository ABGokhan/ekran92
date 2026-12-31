# Ekran 92

Bugünün gerçek haberlerini 1992 televizyon ekranında sunan retro bülten. Sabah ve akşam birer baskı çıkar.

- **`index.html`**: son bülten. Dosyayı indirip tarayıcıda aç, "Yayını başlat"a bas.
- **[medya-sabah](../../tree/medya-sabah)** ve **[medya-aksam](../../tree/medya-aksam)** dalları: son sabah ve son akşam baskısının Reels videoları, X videoları, kapakları ve metinleri. Genel bülten ve her haber için ayrı. Her gün üzerine yazılır.
- **`arsiv/<baskı>/metinler.md`**: paylaşım metinleri, X metin gönderileri ve kaynaklar.
- **`veri/`**: baskıların verisi. **`GOREV.md`**: yeni baskı hazırlama rehberi.

Üretmek için: `./kur.sh`, sonra `python3 uret.py veri/<baskı>.json`. Linux, Python 3 ve ffmpeg gerekir.

## Notlar

Ekran 92 kurmaca bir kanaldır ve hiçbir gerçek kanalla ilgisi yoktur. Haberler gerçek, görüntüler çizim, spiker sesi yapaydır.

Yazı tipi Jost (SIL Open Font License, `yazitipi/`). Spiker sesi Piper `tr_TR-fahrettin-medium` (veri kümesi CC0). Haber fonu Stable Audio ile üretildi, diğer müzikler bu proje için sentezlendi.
