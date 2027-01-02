# Baskı hazırlama rehberi

Bir baskı tek bir veri dosyasıdır: `veri/YYYY-AA-GG-sabah.json` ya da `-aksam.json`. Örnek olarak `veri/` içindeki en yeni dosyaya bak, aynı alanları kullan. Kuralların çoğunu `python3 uret.py <dosya> --denetle` denetler.

## Haber seçimi

- 6-8 öğe: 4-6 haber, 1 `piyasa`, 1 `spor`, en sonda 1 `hava`. Son 12-16 saatin haberleri.
- Bir önceki baskıyla aynı haberi ancak yeni gelişme varsa al.
- Her bilgi en az bir, tartışmalı ya da kritik olanlar iki kaynakta görülmüş olmalı. Emin olunmayan bilgi yazılmaz. Tek kaynaklı iddia "… basınına göre" diye verilir.
- Siyasette bütün taraflara aynı mesafe. Yorum, alay, taraf yok.
- Kaynağın cümlesi kopyalanmaz, kendi sözcüklerimizle yazılır.
- Ölüm, ağır yaralanma, saldırı, afet, cinsel suç, intihar ya da çocuk mağdur içeren haberde `"hassas": true`. Bu haber bültende sade dille yer alır, ama video, kapak ve nostalji esprisi üretilmez, yalnız ağırbaşlı X metni çıkar. `genel` listesine de giremez.
- Özel kişilerin adı ve kimlik bilgisi yazılmaz.

## Alanlar

| Alan | Anlamı |
| --- | --- |
| `id`, `tarih`, `gun`, `baski`, `yil` | `2027-01-01-sabah`, `1 Ocak 2027`, `Cuma`, `Sabah bülteni`, `2027`. `yil` üst yazıda kullanılır |
| `acilis`, `kapanis` | Spikerin ilk ve son cümlesi. `kapanis.baslik` kapanış ekranındaki yazı (`GÜNAYDIN`, `İYİ AKŞAMLAR`) |
| `genel` | Genel videoya girecek 4-5 slug |
| `yazi` / `oku` | Ekrandaki metin / spikerin okuyacağı metin. `oku` rakam içeremez: `yüzde iki virgül on üç`. Yabancı adlar okunduğu gibi (`Selta Vigo`), kısaltmalar hecelenerek (`ö te ve`). `oku` yoksa `yazi` okunur |
| `cumleler` | Uzun bülten için 2-4 cümle |
| `sosyal` | Kısa videolar için tam 2 cümle, en çok 85 karakter |
| `kabartma`, `renk` | Taş paneldeki kabartma (en çok 12 karakter) ve rengi: kirmizi altin yesil haki mavi gri kum koyu |
| `panel`, `bant` | Panelin altındaki kırmızı başlık ve görüntünün üstündeki kırmızı bant |
| `gorsel` | Çizim: ucak liman kis banka kuyruk borsa saha piyango altin kursu meclis adliye yol hastane okul teknoloji pazar benzin sehir dunya fabrika sahne konut kutlama |
| `tablo` | Yalnız `piyasa`: 4 satır |
| `derece`, `kar`, `gun` | Yalnız `hava`: altı kentin en yüksek sıcaklığı, kar beklenen iller, `BUGÜN` ya da `YARIN` |
| `kaynak` | `[ad, adres]`. Yalnız gerçekten açılmış ya da arama sonucunda görülmüş adresler |
| `reels`, `x_video`, `x_metin` | Reels açıklaması, X videosunun metni, 2 ayrı metin gönderisi (280 karakter) |
| `gonderi_genel` | Instagram kaydırmalı gönderisinin açıklaması: giriş cümlesi, `genel` listesindeki haberler için `•` ile birer satır, soru, etiketler. Piyasa varsa "Yatırım tavsiyesi değildir." |
| `reels_genel`, `x_video_genel`, `x_genel` | Aynısının genel bülten sürümü. `x_genel` 2-3 gönderi |

Instagram açıklamaları (`reels`, `reels_genel`, `gonderi_genel`): en çok 5 etiket (Instagram sınırı). İkisi `#90lar #nostalji`, kalanı habere özel. "Yarın" ve "bugün" yerine tarih yaz (`1 Ocak'ta`), çünkü gönderi sonra paylaşılabilir. Kurmaca kanal notunu ekleme, üretici ekler.

X metinleri: ilki bilgi veren kısa özet, ikincisi soru ya da merak uyandıran bir açı. Piyasa metinlerinde "Yatırım tavsiyesi değildir." Gerçek kanal adı, `@` ile hesap etiketleme, uydurma alıntı ve uydurma rakam yok.

## Üretim

```
./kur.sh
python3 uret.py veri/<id>.json --denetle
python3 uret.py veri/<id>.json      # yaklaşık 5-10 dakika
python3 yayinla.py <id>
```

## Buffer (Instagram taslakları)

`uret.py` gönderi listesini `cikti/<id>/buffer.json` dosyasına yazar, `yayinla.py` medya adreslerini ekler. Sıra önem sırasıdır: genel Reels, kaydırmalı gönderi, haber Reels'leri. Hassas haber listeye girmez.

Her kayıt için bütün `dosyalar` öğelerini `upload_asset` ile (`url`, `name`=`ad`) yükle, sonra `create_post` ile **taslak** oluştur:

- `schedulingType: automatic`, `saveToDraft: true` (her çağrıda, istisnasız). `mode` ve `dueAt` verme.
- `text`: `metin` alanı, değiştirmeden.
- `metadata.instagram`: `type` = `tur`, `shouldShareToFeed: true`, `isAiGenerated: true`.
- Video: `metadata.thumbnailOffset` = `kapak_ms`. Görsel: `metadata.altText` = `alt`, dosya sırasını koru.

Taslaklar paylaşılmaz, kuyruğa alınmaz. Var olan gönderi ve taslaklar düzenlenmez, silinmez. Aylık istek sınırı 1000 olduğu için gereksiz okuma çağrısı yapma.

## Logo

Kanalın logosu `logo/` klasöründedir: EKRAN yazısı ve içinde 92 yazan kırmızı işaret. `motor/` bunu sayfaya, videolara, kapaklara ve Instagram görsellerine kendisi çizer. Elle hazırlanan her görselde de bu dosyalar kullanılır, başka logo çizilmez. `paylasim.jpg` site linki paylaşıldığında görünen görseldir.
