# Veri sözlüğü

Bu dosyayı 2 numaralı defter üretir.

## steam_ortak.parquet

| değişken | açıklama | tür | aralık (eğitim) | eksik (%) | rol |
|---|---|---|---|---|---|
| satir_no | Karıştırılmış satır numarası | sayısal | – | 0.0 | yardımcı |
| log_oynama | İnceleme anındaki oynama süresi, log(1 + dakika) | sayısal | 0 – 14.302 | 0.0 | öznitelik |
| iki_saatten_az | Oynama süresi 120 dakikadan az mı | ikili | 0 – 1 | 0.0 | öznitelik |
| satin_alindi | Oyun Steam'den satın alındı mı | ikili | 0 – 1 | 0.0 | öznitelik |
| ucretsiz_alindi | Oyun ücretsiz edinildi mi | ikili | 0 – 1 | 0.0 | öznitelik |
| erken_erisim | İnceleme erken erişim döneminde mi yazıldı | ikili | 0 – 1 | 0.0 | öznitelik |
| yil | Yazıldığı yıl (UTC) | sayısal | 2010 – 2023 | 0.0 | öznitelik |
| ay | Yazıldığı ay (UTC) | sıralı | 1 – 12 | 0.0 | öznitelik |
| haftanin_gunu | Haftanın günü (UTC), 0 = pazartesi | sıralı | 0 – 6 | 0.0 | öznitelik |
| saat | Yazıldığı saat (UTC) | sıralı | 0 – 23 | 0.0 | öznitelik |
| hafta_sonu | Cumartesi veya pazar mı | ikili | 0 – 1 | 0.0 | öznitelik |
| karakter_sayisi | Metindeki karakter sayısı (en fazla 8.000) | sayısal | 0 – 8000 | 0.0 | öznitelik |
| unlem_sayisi | Ünlem işareti sayısı | sayısal | 0 – 7850 | 0.0 | öznitelik |
| soru_sayisi | Soru işareti sayısı | sayısal | 0 – 1522 | 0.0 | öznitelik |
| baglanti_var | Metinde bağlantı var mı | ikili | 0 – 1 | 0.0 | öznitelik |
| dil | İncelemenin dili (Steam dil kodu) | kategorik | 29 kategori | 0.0 | öznitelik |
| hedef | 1 = önermiyorum, 0 = öneriyorum | ikili | 0 – 1 | 0.0 | hedef |
| bolme | egitim / test | kategorik | 1 kategori | 0.0 | yardımcı |
| kat | Çapraz doğrulama katı 0–4; testte -1 | kategorik | 0 – 4 | 0.0 | yardımcı |
| appid | Oyunun Steam numarası | kategorik | 10 – 2.61492e+06 | 0.0 | yalnızca gruplama |
| duzenlenmis | İnceleme sonradan düzenlenmiş mi | ikili | 0 – 1 | 0.0 | yalnızca kontrol (sızıntı) |

## Kaynak sütunlar

Eksik yüzdeleri seçilen 100 dosyanın tamamından hesaplanmıştır.

| sütun | açıklama | tür | birim / kategori | eksik (%) | rol | kullanım / gerekçe |
|---|---|---|---|---|---|---|
| recommendationid | İncelemenin numarası | sayısal | – | 0.0 | kimlik | Yalnızca tekrar kontrolü |
| appid | Oyunun Steam numarası | kategorik | – | 0.0 | kimlik | Yalnızca gruplama; öznitelik değil |
| game | Oyunun adı | metin | – | 0.0009 | kimlik | appid ile aynı bilgi |
| author_steamid | Oyuncunun Steam kimliği (kaynakta yuvarlanmış) | sayısal | – | 0.0 | kimlik | Yalnızca oyuncu başına tek inceleme için; paylaşılmaz |
| author_num_games_owned | Oyuncunun sahip olduğu oyun sayısı | sayısal | adet | 0.0 | dışarıda (sızıntı) | Veri toplama anındaki değer, inceleme anındaki değil |
| author_num_reviews | Oyuncunun yazdığı inceleme sayısı | sayısal | adet | 0.0 | dışarıda (sızıntı) | Veri toplama anındaki değer |
| author_playtime_forever | Toplam oynama süresi | sayısal | dakika | 0.0 | dışarıda (sızıntı) | İncelemeden sonraki oynamayı da içerir |
| author_playtime_last_two_weeks | Son iki haftadaki oynama | sayısal | dakika | 0.0 | dışarıda (sızıntı) | Veri toplama anına göre |
| author_playtime_at_review | İnceleme anındaki oynama süresi | sayısal | dakika | 0.0 | öznitelik kaynağı | log_oynama, iki_saatten_az |
| author_last_played | Son oynama zamanı | tarih | Unix sn | 0.0 | dışarıda (sızıntı) | İncelemeden sonra değişir |
| language | İncelemenin dili | kategorik | Steam dil kodu | 0.0 | öznitelik kaynağı | dil |
| review | İnceleme metni | metin | karakter | 0.0013 | öznitelik kaynağı | Yalnızca sayım öznitelikleri; ham metin saklanmaz |
| timestamp_created | Oluşturulma zamanı | tarih | Unix sn, UTC | 0.0 | öznitelik kaynağı | yil, ay, haftanin_gunu, saat, hafta_sonu |
| timestamp_updated | Son düzenlenme zamanı | tarih | Unix sn, UTC | 0.0 | dışarıda (sızıntı) | Sonradan oluşur; yalnızca duzenlenmis kontrolünde |
| voted_up | Tavsiye kararı | ikili | 1 = öneriyor | 0.0 | hedef | hedef = 1 - voted_up |
| votes_up | Faydalı oyu sayısı | sayısal | adet | 0.0 | dışarıda (sızıntı) | Yayından sonra birikir |
| votes_funny | Komik oyu sayısı | sayısal | adet | 0.0 | dışarıda (sızıntı) | Yayından sonra birikir |
| weighted_vote_score | Faydalılık puanı | sayısal | 0–1 | 0.0 | dışarıda (sızıntı) | Yayından sonra oluşur |
| comment_count | Yorum sayısı | sayısal | adet | 0.0 | dışarıda (sızıntı) | Yayından sonra birikir |
| steam_purchase | Oyun Steam'den mi alındı | ikili | 0/1 | 0.0 | öznitelik kaynağı | satin_alindi |
| received_for_free | Oyun ücretsiz mi edinildi (oyuncunun beyanı) | ikili | 0/1 | 0.0 | öznitelik kaynağı | ucretsiz_alindi |
| written_during_early_access | Erken erişimde mi yazıldı | ikili | 0/1 | 0.0 | öznitelik kaynağı | erken_erisim |
| hidden_in_steam_china | Steam China'da gizli mi | ikili | 0/1 | 0.0 | dışarıda | Soruyla ilgisi yok; ne zaman belirlendiği bilinmiyor |
| steam_china_location | Steam China konumu | metin | – | 99.9995 | dışarıda | Neredeyse tamamen boş |
