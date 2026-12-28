# Rapor Bölümleri (§6.5 RFE, §7 ve §8) — Atakan Şahin (23040101062)

*Not: Aşağıdaki metin ve tablolar, `AtakanSahin_23040101062_HeadsDEV_FET445_1.ipynb` ve `AtakanSahin_23040101062_HeadsDEV_FET445_2.ipynb` defterlerinin 400.000 eğitim / 100.000 test satırı üzerindeki kesin çıktılarından üretilmiştir. Word şablonuna doğrudan eklenebilir.*

---

## §6.5 Öznitelik Seçimi — RFE (Sarmalayıcı) Paragrafı (Atakan Şahin)

Özyinelemeli Öznitelik Eleme (RFE), her çapraz doğrulama katında yalnızca eğitim alt kümesi üzerinde sığ ve sınıf ağırlıklı bir karar ağacı (`max_depth=8`, `min_samples_leaf=100`, `class_weight="balanced"`) kullanılarak `k ∈ {8, 10, 12}` adayları arasında arandı; hem HGB hem de LR için en iyi alt küme boyutu **`k = 10`** çıktı. Beş kat boyunca dokuz öznitelik (`log_oynama`, `satin_alindi`, `yil`, `ay`, `saat`, `karakter_sayisi`, `unlem_sayisi`, `soru_sayisi`, `dil`) 5/5 katta istikrarlı biçimde seçildi, 10. sırayı ise `haftanin_gunu` (3/5 kat) aldı. Elenen beş öznitelik (`iki_saatten_az`, `ucretsiz_alindi`, `erken_erisim`, `hafta_sonu`, `baglanti_var`) incelendiğinde, RFE'nin `log_oynama` ile örtüşen `iki_saatten_az` ve `haftanin_gunu` ile örtüşen `hafta_sonu` gibi türetilmiş ikili değişkenleri 0/5 katta tutarlı biçimde elediği görüldü. Sonuç olarak RFE, 15 öznitelikten 10'a inerken HGB'de AP'yi yalnızca `0.3462`'den `0.3417`'ye (`-0.0044`) düşürerek bilgi kaybını sınırlı tuttu ve aynı `k = 10` boyutundaki karşılıklı bilgi (`0.3405`) ile ağaç tabanlı önem (`0.3335`) yollarına karşı küçük bir üstünlük sağladı; buna karşın ağaç tabanlı eleme doğrusal modelin yararlandığı ikili göstergeleri dışarıda bıraktığından LR'de AP `0.2758`'den `0.2514`'e (`-0.0244`) geriledi. En yüksek doğrulama başarısını koruduğu için nihai testte 15 öznitelikli yapı tercih edildi.

---

## 7. Sonuçlar ve Ekip Karşılaştırması

### 7.1 Zorunlu Ekip Karşılaştırma Tablosu

Üç ekip üyesi de aynı 400.000 satırlık eğitim kümesi, aynı 5 katlı ön-tanımlı çapraz doğrulama (`TOHUM = 42`) ve aynı karar eşiği (`0.5`) altında ortak modellerini (Kukla, LR, HGB) ve kendi ek modellerini karşılaştırmıştır. Tüm sonuçlar `sonuclar/AtakanSahin_ekip_karsilastirma_tablosu.csv` dosyasında toplanmıştır (bkz. Şekil: `docs/sekiller/AtakanSahin_ekip_modelleri_karsilastirma_grafigi.png`).

| Üye | Öznitelik Seçim Yolu | Model | Öznitelik | AP (ÇD ort ± ss) | Makro F1 (ÇD) | Dengeli Doğ. (ÇD) | ROC-AUC (ÇD) | Eğitim−ÇD AP | Süre (sn/kat) | Final Test (100k) |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| Ortak | Referans | Kukla (`most_frequent`) | 0 | 0.1381 ± 0.0000 | 0.4629 | 0.5000 | 0.5000 | 0.0000 | 0.2 | Baz oran: 0.1381 |
| **Ortak (Enes/Atakan/Ferhat)** | **Tüm öznitelikler** | **HGB (15 öznitelik)** | **15** | **0.3462 ± 0.0054** | **0.5840** | **0.6843** | **0.7523** | **+0.0451** | **3.7** | **AP 0.3514 · F1 0.5808 · DD 0.6860 · AUC 0.7566** |
| Atakan | RFE (sarmalayıcı) | HGB (RFE) | 10 | 0.3417 ± 0.0048 | 0.5817 | 0.6822 | 0.7498 | +0.0436 | 2.9 | – |
| Enes | Karşılıklı bilgi (filtre) | HGB (karşılıklı bilgi) | 10 | 0.3405 ± 0.0047 | 0.5812 | 0.6818 | 0.7496 | +0.0430 | 2.3 | – |
| Enes | Tüm öznitelikler | Random Forest | 15 | 0.3347 ± 0.0051 | **0.5980** | 0.6767 | 0.7453 | +0.2023 | 15.3 | – |
| Ferhat | Ağaç tabanlı önem (gömülü) | HGB (ağaç tabanlı önem) | 10 | 0.3335 ± 0.0039 | 0.5769 | 0.6759 | 0.7428 | +0.0418 | 5.1 | – |
| Atakan | Tüm öznitelikler | Bagging (50 ağaç, derinlik ≤ 12) | 15 | 0.3262 ± 0.0043 | 0.5841 | 0.6732 | 0.7368 | +0.0462 | 14.2 | – |
| Enes | Tüm öznitelikler | Karar Ağacı | 15 | 0.3095 ± 0.0041 | 0.5683 | 0.6653 | 0.7254 | +0.0257 | 3.4 | – |
| Ferhat | Tüm öznitelikler | Extra Trees | 15 | 0.3020 ± 0.0052 | 0.5808 | 0.6515 | 0.7183 | +0.1340 | 21.4 | – |
| Atakan | Tüm öznitelikler | k-NN (alt örnekli, k=61) | 15 | 0.2894 ± 0.0053 | 0.5572 | 0.6563 | 0.7131 | +0.3234 | 0.2 | – |
| Ortak | Tüm öznitelikler | LR (15 öznitelik) | 15 | 0.2758 ± 0.0053 | 0.5687 | 0.6554 | 0.7102 | +0.0000 | 1.8 | – |
| Enes | Karşılıklı bilgi (filtre) | LR (karşılıklı bilgi) | 10 | 0.2733 ± 0.0051 | 0.5683 | 0.6550 | 0.7098 | -0.0000 | 2.0 | – |
| Ferhat | Ağaç tabanlı önem (gömülü) | LR (ağaç tabanlı önem) | 10 | 0.2656 ± 0.0051 | 0.5656 | 0.6501 | 0.7049 | +0.0000 | 0.9 | – |
| Atakan | RFE (sarmalayıcı) | LR (RFE) | 10 | 0.2514 ± 0.0054 | 0.5379 | 0.6351 | 0.6839 | +0.0002 | 1.2 | – |
| Ferhat | Tüm öznitelikler | Naive Bayes (alt örnekli) | 15 | 0.2333 ± 0.0030 | 0.5137 | 0.6279 | 0.6619 | +0.0003 | 0.2 | – |

### 7.2 En İyi Kombinasyonun Gerekçesi ve Final Test Sonucu

Üç üyenin bağımsız modelleme yolları aynı sonuca yakınsamıştır: **HGB (15 öznitelik)** (`learning_rate=0.05`, `max_leaf_nodes=63`, `class_weight="balanced"`) birincil ölçüt olan AP'de (**0.3462 ± 0.0054**), dengeli doğrulukta (**0.6843**) ve ROC-AUC'de (**0.7523**) tüm adayları geride bırakmıştır. **Random Forest** makro F1'de hafifçe daha yüksek görünse de (`0.5980`), eğitim–ÇD AP farkı `+0.2023` ile belirgin aşırı öğrenme göstermiştir; benzer şekilde **k-NN** (`+0.3234`) ve **Extra Trees** (`+0.1340`) de yüksek aşırı öğrenme sergilemiştir. HGB ise `+0.0451` gibi düşük bir aşırı öğrenme farkı ve kat başına yalnızca `3.7` saniyelik eğitim süresiyle hem en doğru hem en verimli seçenektir.

Öznitelik seçim yöntemleri (`k = 10`) karşılaştırıldığında, ağaç tabanlı doğrusal olmayan etkileşimleri yakalayan **RFE (Atakan)** HGB üzerinde en iyi 10-öznitelikli sonucu (`0.3417`) verirken, **karşılıklı bilgi (Enes)** LR üzerinde en düşük bilgi kaybıyla (`0.2733`) öne çıkmıştır. Ancak üç yöntemde de 15 öznitelikli HGB'yi geçen bir alt küme oluşmadığından final testine **HGB (15 öznitelik)** gönderilmiştir.

Üç üyenin çapraz doğrulaması tamamlandıktan sonra **yalnızca bir kez** açılan 100.000 satırlık kilitli test kümesinde (`sonuclar/atakan_test.json`) HGB (15 öznitelik) şu sonuçları vermiştir:
- **AP = `0.3514`** (test baz oranı `0.1381`'in **2.54 katı** — hedef `≥ 2×` aşıldı),
- **Makro F1 = `0.5808`** (kukla modelin `+0.1179` üzerinde — hedef `≥ +0.10` aşıldı),
- **Dengeli Doğruluk = `0.6860`**,
- **ROC-AUC = `0.7566`**.

Test skorlarının çapraz doğrulama ortalamalarıyla birebir tutarlı (hatta AP ve ROC-AUC'de hafifçe yüksek) olması, veri bölmesinde ve Pipeline içi önişlemede sızıntı olmadığını ve modelin genelleme gücünün sağlam olduğunu doğrulamaktadır.

### 7.3 HGB Sağlamlık Kontrolleri (Yalnızca Eğitim Verisi)

Kazanan modelin oyun kimliklerine veya takvim trendine aşırı yaslanıp yaslanmadığını test etmek için 400.000 eğitim satırı üzerinde iki ek 5 katlı ÇD kontrolü yapılmıştır (`sonuclar/AtakanSahin_hgb_saglamlik_kontrolleri.csv`):

| Sağlamlık Senaryosu | Öznitelik | AP (ort ± ss) | Standart ÇD'ye Fark | Makro F1 | Dengeli Doğ. | ROC-AUC |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Standart 5-katlı ÇD (referans) | 15 | 0.3462 ± 0.0054 | 0.0000 | 0.5840 | 0.6843 | 0.7523 |
| Görülmemiş oyunlar (`appid` GroupKFold) | 15 | 0.3056 ± 0.0127 | -0.0406 | 0.5687 | 0.6583 | 0.7224 |
| Zamansız (`yil` ve `ay` çıkarılmış) | 13 | 0.3238 ± 0.0057 | -0.0224 | 0.5674 | 0.6709 | 0.7343 |

Model daha önce hiç görmediği oyunlarda (`appid` gruplu ÇD) AP'de `-0.0406` düşüş yaşasa da baz oranın **2.21 katı** (`0.3056`) ve `0.7224` ROC-AUC ile anlamlı genelleme gücünü korumaktadır. Takvim bilgisi (`yil`, `ay`) çıkarıldığında düşüş yalnızca `-0.0224`'tür (`0.3238`, bazın **2.34 katı**); bu da modelin esasen oynama süresi, yazım uzunluğu ve dil pazarı davranışından öğrendiğini kanıtlamaktadır.

---

## 8. Hata Analizi, Öznitelik Önemi ve Dil Pazarı Adalet Değerlendirmesi

### 8.1 Karışıklık Matrisi ve Tipik Hata Profilleri

100.000 satırlık final test kümesinde (`esik = 0.5`, bkz. `docs/sekiller/AtakanSahin_final_test_karisiklik_matrisi.png`) karışıklık matrisi **TN = 58.623 (%68.0)**, **FP = 27.569 (%32.0)**, **FN = 4.254 (%30.8)** ve **TP = 9.554 (%69.2)** olarak gerçekleşmiştir. Azınlık sınıfında (`önermiyorum`) **duyarlılık (recall) = `0.6919`**, **kesinlik (precision) = `0.2574`** ve **özgüllük = `0.6801`** elde edilmiştir. Sınıf ağırlıklandırması (`class_weight="balanced"`) nedeniyle model incelemelerin %37.1'ini pozitif tahmin etmekte, böylece gerçek olumsuz incelemelerin yaklaşık %70'ini yakalarken karşılığında %32.0 yanlış pozitif üretmektedir.

Hata gruplarının öznitelik profilleri (`sonuclar/AtakanSahin_hata_analizi_fp_fn_profili.csv`, Steam oynama süresi dakika cinsindendir) modelin iki tipik yanılma biçimini açıkça ortaya koymaktadır:

| Grup | Adet | Ort. Olasılık | Medyan Oynama (dk / saat) | < 2 Saat Oranı | Medyan Karakter | Ort. Soru İşareti |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **TN** (Doğru Olumlu) | 58.623 | 0.301 | 1.171 dk (~19.5 sa) | %2.3 | 24 | 0.016 |
| **FP** (Yanlış Olumsuz) | 27.569 | 0.632 | 369 dk (~6.2 sa) | %32.1 | 109 | 0.217 |
| **FN** (Kaçırılan Olumsuz) | 4.254 | 0.366 | 1.013 dk (~16.9 sa) | %3.5 | 34 | 0.020 |
| **TP** (Doğru Olumsuz) | 9.554 | 0.691 | 193 dk (~3.2 sa) | %43.8 | 124 | 0.379 |

- **Tipik FP (27.569 adet):** Kısa süre oynayıp (`medyan 369 dk`, %32.1'i 2 saatten az) görece uzun ve detaylı inceleme (`medyan 109 karakter`, sık soru işareti) yazan **memnun** oyuncular. Yüksek güvenli FP'lerde (`p >= 0.75`, `3.874` adet — tüm FP'lerin %14.1'i) medyan süre `41 dk` ve medyan uzunluk `150 karakter`dir; model bu örüntüyü olumsuz inceleme profiline benzetmektedir.
- **Tipik FN (4.254 adet):** Uzun süre oynadıktan (`medyan 1.013 dk`, yalnızca %3.5'i 2 saatten az) sonra çok kısa (`medyan 34 karakter`) olumsuz yorum bırakan oyuncular. Yüksek güvenli FN'lerde (`p <= 0.25`, `640` adet — tüm FN'lerin %15.0'i) medyan süre `1.140 dk (~19 saat)` ve medyan uzunluk yalnızca `11 karakter`dir; metin içeriği modele verilmediği için uzun saat oynayıp tek cümleyle "önermiyorum" diyen bu grup yalnızca üst-veriden ayırt edilememektedir.

### 8.2 Permütasyon Öznitelik Önemi

Test kümesinde 5 tekrarla hesaplanan permütasyon önemine göre (`sonuclar/AtakanSahin_permutasyon_oznitelik_onemi.csv`, bkz. `docs/sekiller/AtakanSahin_permutasyon_oznitelik_onemi_grafigi.png`) birincil ölçüt olan AP'yi en çok etkileyen öznitelikler sırasıyla:
1. **`log_oynama` (`0.1280 ± 0.0021`)** — açık ara en güçlü belirleyici,
2. **`karakter_sayisi` (`0.0788 ± 0.0009`)** — olumsuz incelemelerin belirgin biçimde daha uzun yazılması,
3. **`dil` (`0.0555 ± 0.0017`)** — dil pazarları arasındaki memnuniyet ve yazım farkları,
4. **`yil` (`0.0307 ± 0.0006`)** ve **`ay` (`0.0198 ± 0.0010`)** — dönemsel eğilimler,
5. **`unlem_sayisi` (`0.0182`)** ve **`soru_sayisi` (`0.0170`)** — yazım üslubu sinyalleri.

Öte yandan `hafta_sonu` (`0.0000`) ve `iki_saatten_az` (`-0.0002`) test kümesinde sıfır katkı göstermiş olup bu bulgu RFE'nin bu iki özniteliği 0/5 katta elemesiyle birebir örtüşmektedir.

### 8.3 Dil Pazarlarına Göre Başarı ve Adalet Kontrolü

Test kümesinde en az 500 incelemeye sahip **14 dil pazarı** ayrı ayrı değerlendirilmiştir (`sonuclar/AtakanSahin_dil_pazari_adalet_analizi.csv`, bkz. `docs/sekiller/AtakanSahin_dil_pazari_adalet_analizi_grafigi.png`):

| Dil Pazarı | Örnek (n) | Baz Oran | AP | AP Katı | Makro F1 | Dengeli Doğ. | ROC-AUC | Duyarlılık | FP Oranı |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `english` | 44.618 | 0.1354 | 0.3521 | 2.60× | 0.5862 | 0.6903 | 0.7594 | 0.6879 | 0.3074 |
| `schinese` | 16.323 | 0.1840 | 0.3887 | 2.11× | 0.5113 | 0.6374 | 0.7168 | 0.7875 | 0.5128 |
| `russian` | 11.387 | 0.1352 | 0.3063 | 2.26× | 0.5717 | 0.6611 | 0.7270 | 0.6273 | 0.3051 |
| `spanish` | 4.009 | 0.0900 | 0.3064 | 3.40× | 0.6226 | 0.6936 | 0.7946 | 0.5402 | 0.1530 |
| `brazilian` | 3.990 | 0.0817 | 0.2591 | 3.17× | 0.6059 | 0.6522 | 0.7738 | 0.4294 | 0.1250 |
| `german` | 3.345 | 0.1480 | 0.4111 | 2.78× | 0.5914 | 0.7042 | 0.7848 | 0.7434 | 0.3351 |
| `turkish` | 2.944 | 0.1247 | 0.3068 | 2.46× | 0.5940 | 0.6882 | 0.7509 | 0.6431 | 0.2666 |
| `polish` | 2.599 | 0.0997 | 0.3054 | 3.06× | 0.6168 | 0.6951 | 0.7604 | 0.5714 | 0.1812 |
| `french` | 2.299 | 0.1392 | 0.4054 | 2.91× | 0.6301 | 0.7301 | 0.8077 | 0.7219 | 0.2617 |
| `koreana` | 2.046 | 0.1598 | 0.3121 | 1.95× | 0.5060 | 0.6319 | 0.7000 | 0.7431 | 0.4793 |
| `tchinese` | 1.055 | 0.1953 | 0.3988 | 2.04× | 0.5381 | 0.6505 | 0.7285 | 0.7816 | 0.4806 |
| `czech` | 679 | 0.1046 | 0.3874 | 3.70× | 0.6069 | 0.6747 | 0.7598 | 0.5352 | 0.1859 |
| `italian` | 644 | 0.1165 | 0.4002 | 3.44× | 0.5980 | 0.7163 | 0.7912 | 0.7067 | 0.2742 |
| `japanese` | 510 | 0.2078 | 0.3608 | 1.74× | 0.4540 | 0.6132 | 0.6736 | 0.8774 | 0.6510 |

**Adalet bulgusu:** 14 dil pazarında ROC-AUC `0.6736` (`japanese`) ile `0.8077` (`french`) arasında (`0.134` fark), dengeli doğruluk ise `0.6132` (`japanese`) ile `0.7301` (`french`) arasında değişmektedir. Türkçe (`turkish`, `n = 2.944`) `0.6882` dengeli doğruluk ve `0.7509` ROC-AUC ile genel test ortalamasına çok yakındır. Buna karşın **Doğu Asya pazarlarında** (`japanese`, `tchinese`, `schinese`, `koreana`) yüksek baz önerilmeme oranı (%16.0–%20.8) sabit `0.5` eşiğinde çok yüksek yanlış pozitif oranına (`%47.9–%65.1`) yol açarken, düşük baz oranlı pazarlarda (`brazilian` %8.2, `spanish` %9.0) yanlış pozitif oranı düşük kalmakta (`%12.5–%15.3`) fakat olumsuz inceleme yakalama oranı (`%42.9–%54.0`) gerilemektedir. Bu nedenle modelin gerçek bir erken uyarı veya moderasyon sisteminde kullanılması durumunda tek bir sabit `0.5` eşiği yerine **dil pazarına özgü kalibre edilmiş karar eşiklerinin** belirlenmesi adalet farklarını azaltacaktır.
