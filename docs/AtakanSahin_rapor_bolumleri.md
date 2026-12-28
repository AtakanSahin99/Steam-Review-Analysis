# Rapor Bölümleri (§6.3, §6.5, §7, §8, §9 ve §11) — Atakan Şahin (23040101062)

*Bu dosya, `EnesHamzaArslan_23040101032_HeadsDEV_FET445_ProjectReport.docx` genel rapor şablonundaki başlık numaraları, tablo/şekil düzeni ve yazım diliyle birebir uyumlu olacak biçimde hazırlanmıştır. Her bölüm, genel rapordaki karşılık gelen yer tutucunun yerine doğrudan yapıştırılabilir.*

---

## 6.3 Dönüşümler ve kodlama (Tablo 6.2 eklemesi — Atakan)

*Genel rapordaki Tablo 6.2'ye eklenecek sütunlar (k-NN ve Bagging):*

| Öznitelikler | k-NN (alt örnekli) | Bagging (50 ağaç, derinlik ≤ 12) |
| :--- | :--- | :--- |
| Metin sayımları | `log(1 + x)` ve standart ölçekleme | Olduğu gibi |
| Diğer sayısallar | Standart ölçekleme | Olduğu gibi |
| `dil` | Tekil (one-hot) kodlama; 1.000'den az görülenler tek grupta | Tekil (one-hot) kodlama; aynı gruplama |

*Tablo 6.2 altına eklenecek kısa açıklama:* Uzaklık tabanlı k-NN modeli, öznitelik ölçeklerine duyarlı olduğu için lojistik regresyonla aynı `log(1 + x)` ve standart ölçekleme hattını kullanır; ayrıca 400.000 satırda bellek ve süre maliyetini sınırlamak ve sınıf dengesini sağlamak amacıyla her eğitim katı içinde sınıf başına en fazla 15.000 satırlık 1:1 rastgele alt örnekleme uygulanır. Bagging içindeki karar ağaçları sıralamaya baktığından ölçekleme gerektirmez, yalnızca `dil` sütunu tekil kodlanır.

---

## 6.5 Öznitelik seçimi ve boyut indirgeme (RFE paragrafı — Atakan)

*Genel raporda §6.5'teki `[Atakan: RFE (sarmalayıcı) paragrafı ...]` yer tutucusunun yerine yapıştırılacak metin:*

**RFE — Özyinelemeli öznitelik eleme (Atakan, sarmalayıcı).** Filtre yöntemleri öznitelikleri tek tek puanladığından birbirini tekrar eden değişkenleri birlikte seçebilir; RFE ise öznitelikleri bir modelle birlikte değerlendirerek en düşük katkılı değişkeni adım adım eler. Doğrusal olmayan ilişkileri yakalayabilmesi ve 400.000 satırda hızlı çalışması için her katta yalnızca eğitim verisi üzerinde sığ bir karar ağacı (`max_depth=8`, `min_samples_leaf=100`, `class_weight="balanced"`) kullandık ve `k ∈ {8, 10, 12}` adaylarını denedik. Hem HistGradientBoosting hem lojistik regresyonda en iyi alt küme boyutu **10 öznitelik** çıktı. Beş katın tamamında dokuz öznitelik (`log_oynama`, `satin_alindi`, `yil`, `ay`, `saat`, `karakter_sayisi`, `unlem_sayisi`, `soru_sayisi`, `dil`) istikrarlı biçimde seçildi, 10. sırayı `haftanin_gunu` (3/5 kat) aldı. RFE, birbiriyle örtüşen `iki_saatten_az` ve `hafta_sonu` değişkenlerini `erken_erisim` ve `ucretsiz_alindi` ile birlikte 5 katın tamamında (0/5) eledi; `baglanti_var` ise yalnızca 2/5 katta seçildi. Sonuçta RFE, 15 öznitelikten 10'a inerken HistGradientBoosting'de AP'yi `0,3462`'den `0,3417`'ye (`-0,0044`) düşürerek aynı boyuttaki karşılıklı bilgi (`0,3405`) ve ağaç tabanlı önem (`0,3335`) yollarını küçük bir farkla geride bıraktı. Buna karşın ağaç tabanlı eleme doğrusal modelin yararlandığı ikili göstergeleri dışarıda bıraktığı için lojistik regresyonda AP `0,2758`'den `0,2514`'e geriledi. En yüksek doğrulama başarısı 15 öznitelikte kaldığından final testinde tüm öznitelikler korundu.

---

## 7. Yöntemler

### 7.1 Temel model (baseline)

Alt sınır referansı olarak çoğunluk sınıfını (`0 = öneriyorum`) tahmin eden **Kukla sınıflandırıcı** (`DummyClassifier(strategy="most_frequent")`) kullandık. Bu model hiçbir öznitelik öğrenmez; 400.000 satırlık eğitim kümesinde ortalama kesinlik (AP) değeri pozitif sınıfın baz oranına (`0,1381`), makro F1 değeri `0,4629`'a, dengeli doğruluk ve ROC-AUC değerleri ise `0,5000`'a eşittir. Tüm aday modellerin başarısı bu referansın üzerine koyduğu kazançla değerlendirilir.

### 7.2 Aday modeller

Sınıflandırma rotasında farklı önyargı-varyans özelliklerine sahip doğrusal, uzaklık tabanlı, olasılıksal ve ağaç/topluluk tabanlı altı model ailesini karşılaştırdık. Üç üye de **Kukla**, **Lojistik Regresyon (LR)** ve **HistGradientBoosting (HGB)** modellerini ortak referans olarak hem 15 öznitelikle hem de kendi öznitelik seçimi yöntemiyle (`k = 10`) eğitti; buna ek olarak her üye bir ek temel model ve bir ek topluluk modeli geliştirdi (Tablo 7.1).

- **Lojistik Regresyon (Ortak):** Doğrusal ve yorumlanabilir temel model. EDA'daki (§5.3) doğrusal olmayan oynama süresi ilişkisini tek başına yakalayamasa da ağaç tabanlı modellerin ne kadar ek değer ürettiğini ölçmek için referans sağlar.
- **HistGradientBoosting (Ortak):** 400.000 satırda histogram tabanlı bölme sayesinde hızlı çalışan, doğrusal olmayan etkileşimleri ve `dil` kategorik değişkenini doğal olarak işleyebilen gradyan artırmalı topluluk modeli.
- **Karar Ağacı ve Random Forest (Enes):** Tek bir karar ağacının yorumlanabilirliği ile çok sayıda bağımsız ağacın varyans azaltma etkisini karşılaştırmak için seçildi.
- **k-NN ve Bagging (Atakan):** Uzaklık tabanlı yerel karar sınırlarını (k-NN) ve sığ/orta derinlikli karar ağaçlarının torbalama topluluğunu (Bagging, 50 ağaç, `max_depth ≤ 12`) sınamak için eklendi.
- **Naive Bayes ve Extra Trees (Ferhat):** Hızlı olasılıksal bir alt sınır (GaussianNB) ile rastgele eşikli ağaç topluluğunu (Extra Trees) karşılaştırmak için eklendi.

**Tablo 7.1** Aday modeller, sorumlu üyeler ve seçilen nihai hiperparametreler

| Model | Sorumlu | Öznitelik | Seçilen nihai hiperparametreler (5 katlı ÇD en iyi AP) |
| :--- | :--- | :---: | :--- |
| Kukla (`most_frequent`) | Ortak | 0 | — |
| Lojistik Regresyon (LR) | Ortak | 15 | `C=0,01`, `class_weight="balanced"` |
| HistGradientBoosting (HGB) | Ortak | 15 | `learning_rate=0,05`, `max_leaf_nodes=63`, `max_iter=300`, `class_weight="balanced"` |
| Karar Ağacı | Enes | 15 | `max_depth=14`, `min_samples_leaf=200`, `class_weight="balanced"` |
| Random Forest | Enes | 15 | `max_depth=20`, `min_samples_leaf=5`, `class_weight="balanced"` |
| k-NN (alt örnekli) | Atakan | 15 | `n_neighbors=61`, `weights="distance"`, 1:1 alt örnekleme (sınıf başı 15.000) |
| Bagging (50 ağaç) | Atakan | 15 | `n_estimators=50`, `max_depth=12`, `min_samples_leaf=50`, `class_weight="balanced"` |
| Naive Bayes (alt örnekli) | Ferhat | 15 | `var_smoothing=0,001`, 1:1 alt örnekleme (`sampling_strategy=1,0`) |
| Extra Trees | Ferhat | 15 | `max_depth=None`, `min_samples_leaf=5`, `class_weight="balanced"` |
| HGB + öznitelik seçimi | Enes / Atakan / Ferhat | 10 | `learning_rate=0,1`, `k=10` (KB, RFE veya ağaç tabanlı önem) |
| LR + öznitelik seçimi | Enes / Atakan / Ferhat | 10 | `C=0,1`, `k=10` (KB, RFE veya ağaç tabanlı önem) |

### 7.3 Hiperparametre ayarı

Her model ailesi için yalnızca eğitim kümesi (400.000 satır) üzerinde aynı 5 katlı çapraz doğrulama şemasıyla sınırlı bir ızgara araması (model başına en fazla 6 ayar) yaptık. En iyi ayar, 5 katın ortalama **AP** değerine göre seçildi. Öznitelik seçimi içeren hatlarda seçim adımı `joblib.Memory` ile önbelleğe alınarak gereksiz yeniden hesaplama önlendi; hiperparametre seçiminde test kümesine hiçbir aşamada bakılmadı.

### 7.4 Sınıf dengesizliği

Veri setinde pozitif sınıf (`1 = önermiyorum`) yalnızca **%13,8** oranındadır (§5.2). Dengesizliği iki yolla yönettik:
1. **Sınıf ağırlıklandırması:** LR, HGB, Karar Ağacı, Random Forest, Extra Trees ve Bagging içindeki taban karar ağacında `class_weight="balanced"` kullandık; böylece azınlık sınıfındaki hatalar çoğunluk sınıfına göre ters frekansla ağırlıklandırıldı.
2. **Kat içi 1:1 alt örnekleme:** Sınıf ağırlığı desteklemeyen **k-NN** ve **Naive Bayes** modellerinde yalnızca eğitim katı içinde 1:1 rastgele alt örnekleme uyguladık; doğrulama ve test katlarının gerçek sınıf dağılımına (%13,8) dokunmadık.

---

## 8. Değerlendirme Tasarımı

### 8.1 Doğrulama protokolü

Eğitim/test bölmesi (400.000 eğitim / 100.000 test, %80/%20 tabakalı) ve eğitim içindeki **5 katlı tabakalı çapraz doğrulama** indeksleri modelleme başlamadan önce tek seferde sabitlenip `data/ortak/steam_ortak.parquet` dosyasına sütun olarak kaydedildi (`TOHUM = 42`). Üç üyenin tüm modelleri scikit-learn `PredefinedSplit` üzerinden tam olarak aynı 5 katta değerlendirildi.

Veri sızıntısını önlemek için üç kural uygulandı: (i) inceleme yayımlandıktan sonra oluşan sütunlar veri hazırlığında çıkarıldı (§5.1), (ii) oyuncu başına tek inceleme kuralı bölmeden önce uygulanarak aynı oyuncunun eğitim ve testte birden bulunması engellendi (§6.1), (iii) kodlama, ölçekleme, öznitelik seçimi ve alt örnekleme adımlarının tamamı `Pipeline` içinde tutularak her katta yalnızca o katın eğitim satırlarından öğrenildi. **100.000 satırlık kilitli test kümesi**, üç üyenin tüm çapraz doğrulama deneyleri tamamlanıp en iyi model seçildikten sonra **yalnızca bir kez** açıldı ve test sonucuna göre modele geri dönülmedi.

### 8.2 Metrikler

Sınıflar dengesiz olduğundan (%86,2 olumlu / %13,8 olumsuz) ham doğruluk yanıltıcıdır (§5.2). Tüm modeller dört tamamlayıcı metrikle ölçüldü (`src/metrics_utils.py`):

- **Ortalama Kesinlik — AP / PR-AUC (birincil ölçüt):** Azınlık sınıfındaki (`önermiyorum`) kesinlik–duyarlılık dengesini tüm eşiklerde özetler ve model seçiminde tek karar ölçütü olarak kullanılır.
- **Makro F1:** İki sınıfın F1 skorunun eşit ağırlıklı ortalamasıdır; çoğunluk sınıfının skoru baskılamasını engeller.
- **Dengeli Doğruluk:** Pozitif sınıf duyarlılığı ile negatif sınıf özgüllüğünün ortalamasıdır.
- **ROC-AUC:** Eşik bağımsız genel sıralama gücünü gösterir.

Sınıf tahmini gerektiren metriklerde (Makro F1, Dengeli Doğruluk, karışıklık matrisi) tüm modellerde ortak ve sabit **`0,5` karar eşiği** kullanıldı. Modelleme öncesinde belirlenen başarı hedefleri (§1.4): final testte **AP ≥ 2 × Kukla** (`≥ 0,2762`) ve **Makro F1 ≥ Kukla + 0,10** (`≥ 0,5629`) olarak tanımlandı.

---

## 9. Sonuçlar ve Yorumlama

### 9.1 Model karşılaştırması

Üç üyenin tüm modellerinin aynı 5 katlı çapraz doğrulama üzerindeki sonuçları ile kazanan modelin kilitli test kümesi başarısı Tablo 9.1'de ve Şekil 9.1'de özetlenmiştir (`sonuclar/ekip_karsilastirma_tablosu.csv`).

**Tablo 9.1** Ekip model karşılaştırması (400.000 eğitim, 5 katlı ÇD ortalama ± ss; final test: 100.000 satır)

| Üye | Öznitelik Seçimi | Model | Öz. | AP (ÇD) | Makro F1 (ÇD) | Dengeli Doğ. (ÇD) | ROC-AUC (ÇD) | Eğ.–ÇD AP | Süre (sn/kat) | Final Test (100k) |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| Ortak | Referans | Kukla | 0 | 0,1381 ± 0,0000 | 0,4629 ± 0,0000 | 0,5000 ± 0,0000 | 0,5000 ± 0,0000 | 0,0000 | 0,2 | Baz oran: 0,1381 |
| **Ortak** | **Tümü** | **HGB (15 öznitelik)** | **15** | **0,3462 ± 0,0054** | 0,5840 ± 0,0018 | 0,6843 ± 0,0021 | 0,7523 ± 0,0025 | +0,0451 | 3,7 | **AP 0,3514 · F1 0,5808 · DD 0,6860 · AUC 0,7566** |
| Atakan | RFE (sarmalayıcı) | HGB (RFE) | 10 | 0,3417 ± 0,0048 | 0,5817 ± 0,0019 | 0,6822 ± 0,0023 | 0,7498 ± 0,0024 | +0,0436 | 2,9 | – |
| Enes | Karşılıklı bilgi | HGB (KB) | 10 | 0,3405 ± 0,0047 | 0,5812 ± 0,0021 | 0,6818 ± 0,0022 | 0,7496 ± 0,0025 | +0,0430 | 2,3 | – |
| Enes | Tümü | Random Forest | 15 | 0,3347 ± 0,0051 | **0,5980 ± 0,0027** | 0,6767 ± 0,0026 | 0,7453 ± 0,0031 | +0,2023 | 15,3 | – |
| Ferhat | Ağaç önemi | HGB (ağaç önemi) | 10 | 0,3335 ± 0,0039 | 0,5769 ± 0,0024 | 0,6759 ± 0,0031 | 0,7428 ± 0,0025 | +0,0418 | 5,1 | – |
| Atakan | Tümü | Bagging (50 ağaç) | 15 | 0,3262 ± 0,0043 | 0,5841 ± 0,0022 | 0,6732 ± 0,0029 | 0,7368 ± 0,0028 | +0,0462 | 14,2 | – |
| Enes | Tümü | Karar Ağacı | 15 | 0,3095 ± 0,0041 | 0,5683 ± 0,0046 | 0,6653 ± 0,0029 | 0,7254 ± 0,0024 | +0,0257 | 3,4 | – |
| Ferhat | Tümü | Extra Trees | 15 | 0,3020 ± 0,0052 | 0,5808 ± 0,0032 | 0,6515 ± 0,0031 | 0,7183 ± 0,0034 | +0,1340 | 21,4 | – |
| Atakan | Tümü | k-NN (k=61) | 15 | 0,2894 ± 0,0053 | 0,5572 ± 0,0024 | 0,6563 ± 0,0018 | 0,7131 ± 0,0030 | +0,3234 | 0,2 | – |
| Ortak | Tümü | LR (15 öznitelik) | 15 | 0,2758 ± 0,0053 | 0,5687 ± 0,0035 | 0,6554 ± 0,0040 | 0,7102 ± 0,0042 | +0,0000 | 1,8 | – |
| Enes | Karşılıklı bilgi | LR (KB) | 10 | 0,2733 ± 0,0051 | 0,5683 ± 0,0032 | 0,6550 ± 0,0039 | 0,7098 ± 0,0041 | -0,0000 | 2,0 | – |
| Ferhat | Ağaç önemi | LR (ağaç önemi) | 10 | 0,2656 ± 0,0051 | 0,5656 ± 0,0034 | 0,6501 ± 0,0043 | 0,7049 ± 0,0044 | +0,0000 | 0,9 | – |
| Atakan | RFE (sarmalayıcı) | LR (RFE) | 10 | 0,2514 ± 0,0054 | 0,5379 ± 0,0027 | 0,6351 ± 0,0038 | 0,6839 ± 0,0045 | +0,0002 | 1,2 | – |
| Ferhat | Tümü | Naive Bayes | 15 | 0,2333 ± 0,0030 | 0,5137 ± 0,0185 | 0,6279 ± 0,0041 | 0,6619 ± 0,0035 | +0,0003 | 0,2 | – |

*Not: Ortak modellerin (Kukla, LR, HGB) sonuçları üç üyenin defterinde birebir tutarlıdır (HGB 15 AP: Atakan/Ferhat `0,3462`, Enes `0,3461`). Sütunlarda kalın değerler, bir sonraki farklı model ailesini kat standart sapmasından büyük farkla geçen liderleri gösterir; HGB (15) ile HGB (RFE) arasındaki fark kat varyasyonu sınırındadır.*

**Şekil 9.1** (`docs/sekiller/sekil_ekip_modelleri_karsilastirma.png`) Ekip modellerinin 5 katlı çapraz doğrulama AP ortalamaları ve standart sapmaları. HGB (15 öznitelik) tüm aileleri geride bırakırken, üç öznitelik seçimi yöntemi (`k = 10`) 15 özniteliğin hafifçe gerisinde kalmıştır.

**Seçim gerekçesi ve final test sonucu.** Üç üyenin bağımsız deneyleri aynı sonuca yakınsadı: **HGB (15 öznitelik)** birincil ölçüt olan AP'de (`0,3462 ± 0,0054`), dengeli doğrulukta (`0,6843`) ve ROC-AUC'de (`0,7523`) en yüksek ortalamaya ulaştı. Random Forest makro F1'de önde görünse de (`0,5980`) eğitim–ÇD AP farkı `+0,2023` ile belirgin aşırı öğrenme sergiledi; benzer biçimde k-NN (`+0,3234`) ve Extra Trees (`+0,1340`) yüksek aşırı öğrenme gösterdi. HGB ise `+0,0451` gibi düşük bir aşırı öğrenme farkı ve kat başına yalnızca `3,7` saniyelik eğitim süresiyle hem en doğru hem en verimli aday oldu. Öznitelik seçiminde (`k = 10`) HGB üzerinde **RFE** (`0,3417`), LR üzerinde ise **karşılıklı bilgi** (`0,2733`) en az bilgi kaybını verdi; ancak hiçbiri 15 öznitelikli HGB'yi geçemediği için final testine **HGB (15 öznitelik)** gönderildi.

Kilitli 100.000 satırlık test kümesinde (`sonuclar/atakan_test.json`) HGB (15 öznitelik) şu sonuçları elde etti:
- **AP = `0,3514`** — test baz oranının (`0,1381`) **2,54 katı** (hedef `≥ 2×` aşıldı),
- **Makro F1 = `0,5808`** — kukla modelin (`0,4629`) **`+0,1179`** üzerinde (hedef `≥ +0,10` aşıldı),
- **Dengeli Doğruluk = `0,6860`**,
- **ROC-AUC = `0,7566`**.

Test skorlarının çapraz doğrulama ortalamalarıyla birebir tutarlı (AP ve ROC-AUC'de hafifçe yüksek) olması, veri bölmesinde ve önişlemede sızıntı olmadığını ve modelin genelleme gücünü doğrulamaktadır.

**Sağlamlık kontrolleri.** §5.3'te öngörüldüğü üzere, kazanan modelin oyun kimliklerine veya takvim dönemine aşırı yaslanıp yaslanmadığını yalnızca eğitim verisi (400.000 satır) üzerinde iki ek 5 katlı ÇD deneyiyle kontrol ettik (Tablo 9.2, `sonuclar/hgb_saglamlik_kontrolleri.csv`).

**Tablo 9.2** HGB (15 öznitelik) sağlamlık kontrolleri (eğitim kümesi, 5 katlı ÇD)

| Senaryo | Öznitelik | AP (ort ± ss) | Standart ÇD farkı | Makro F1 | Dengeli Doğ. | ROC-AUC |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Standart 5 katlı ÇD (referans) | 15 | 0,3462 ± 0,0054 | 0,0000 | 0,5840 | 0,6843 | 0,7523 |
| Görülmemiş oyunlar (`appid` GroupKFold) | 15 | 0,3056 ± 0,0127 | -0,0406 | 0,5687 | 0,6583 | 0,7224 |
| Zamansız (`yil` ve `ay` çıkarılmış) | 13 | 0,3238 ± 0,0057 | -0,0224 | 0,5674 | 0,6709 | 0,7343 |

Model hiç görmediği oyunlarda AP'de `-0,0406` gerilese de baz oranın **2,21 katını** (`0,3056`) ve `0,7224` ROC-AUC değerini korumaktadır. Yıl ve ay çıkarıldığında düşüş yalnızca `-0,0224`'tür (`0,3238`, bazın **2,34 katı**). Bu iki kontrol, modelin esasen oynama süresi, yazım uzunluğu ve dil pazarı davranışından öğrendiğini göstermektedir.

### 9.2 Hata analizi

**Karışıklık matrisi ve tipik hatalar.** 100.000 satırlık final test kümesinde (`eşik = 0,5`, Şekil 9.2) karışıklık matrisi **TN = 58.623 (%68,0)**, **FP = 27.569 (%32,0)**, **FN = 4.254 (%30,8)** ve **TP = 9.554 (%69,2)** olarak gerçekleşti. Azınlık sınıfında **duyarlılık = `0,6919`**, **kesinlik = `0,2574`** ve **özgüllük = `0,6801`** elde edildi. Sınıf ağırlıklandırması nedeniyle model incelemelerin %37,1'ini olumsuz tahmin etmekte; gerçek olumsuz incelemelerin yaklaşık %70'ini yakalarken karşılığında %32,0 yanlış pozitif üretmektedir. Hata gruplarının profilleri (Tablo 9.3, `sonuclar/hata_analizi_fp_fn_profili.csv`) modelin iki tipik yanılma biçimini açıklamaktadır:

**Şekil 9.2** (`docs/sekiller/sekil_final_test_karisiklik_matrisi.png`) HGB (15 öznitelik) final test karışıklık matrisi (`n = 100.000`, `eşik = 0,5`).

**Tablo 9.3** Karışıklık matrisi gruplarının davranışsal profilleri (final test, 100.000 satır)

| Grup | Adet | Ort. olasılık | Medyan oynama (dk / saat) | < 2 saat (%) | Medyan karakter | Ort. soru işareti |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **TN** (Doğru olumlu) | 58.623 | 0,301 | 1.171 dk (~19,5 sa) | 2,3 | 24 | 0,016 |
| **FP** (Yanlış olumsuz) | 27.569 | 0,632 | 369 dk (~6,2 sa) | 32,1 | 109 | 0,217 |
| **FN** (Kaçırılan olumsuz) | 4.254 | 0,366 | 1.013 dk (~16,9 sa) | 3,5 | 34 | 0,020 |
| **TP** (Doğru olumsuz) | 9.554 | 0,691 | 193 dk (~3,2 sa) | 43,8 | 124 | 0,379 |

- **Tipik yanlış pozitifler (FP, 27.569 adet):** Kısa süre oynayıp (medyan `369 dk`, %32,1'i 2 saatten az) görece uzun ve detaylı inceleme (medyan `109` karakter) yazan **memnun** oyuncular. Yüksek güvenli FP'lerde (`p ≥ 0,75`, `3.874` inceleme — FP'lerin %14,1'i) medyan süre `41 dk` ve medyan uzunluk `150` karakterdir; model bu örüntüyü olumsuz inceleme profiline benzetmektedir.
- **Tipik yanlış negatifler (FN, 4.254 adet):** Uzun süre oynadıktan (medyan `1.013 dk`, yalnızca %3,5'i 2 saatten az) sonra çok kısa (medyan `34` karakter) olumsuz yorum bırakan oyuncular. Yüksek güvenli FN'lerde (`p ≤ 0,25`, `640` inceleme — FN'lerin %15,0'i) medyan süre `1.140 dk (~19 saat)` ve medyan uzunluk `11` karakterdir. İnceleme metninin anlamı modele verilmediğinden, uzun saat oynayıp tek cümleyle "önermiyorum" diyen bu grup yalnızca üstveriden ayırt edilememektedir.

**Dil pazarlarına göre başarı ve adalet kontrolü.** §4.4'teki yanlılık riskini ölçmek için test kümesinde en az 500 incelemeye sahip **14 dil pazarını** ayrı ayrı değerlendirdik (Tablo 9.4, Şekil 9.3, `sonuclar/dil_pazari_adalet_analizi.csv`).

**Şekil 9.3** (`docs/sekiller/sekil_dil_pazari_adalet_analizi.png`) En az 500 test satırı bulunan 14 dil pazarında ROC-AUC, dengeli doğruluk ve yanlış pozitif oranı karşılaştırması.

**Tablo 9.4** Dil pazarlarına göre final test başarısı ve adalet metrikleri (`n ≥ 500`, `eşik = 0,5`)

| Dil pazarı | Satır (n) | Baz oran | AP | AP katı | Makro F1 | Dengeli Doğ. | ROC-AUC | Duyarlılık | FP oranı |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `english` | 44.618 | 0,1354 | 0,3521 | 2,60× | 0,5862 | 0,6903 | 0,7594 | 0,6879 | 0,3074 |
| `schinese` | 16.323 | 0,1840 | 0,3887 | 2,11× | 0,5113 | 0,6374 | 0,7168 | 0,7875 | 0,5128 |
| `russian` | 11.387 | 0,1352 | 0,3063 | 2,26× | 0,5717 | 0,6611 | 0,7270 | 0,6273 | 0,3051 |
| `spanish` | 4.009 | 0,0900 | 0,3064 | 3,40× | 0,6226 | 0,6936 | 0,7946 | 0,5402 | 0,1530 |
| `brazilian` | 3.990 | 0,0817 | 0,2591 | 3,17× | 0,6059 | 0,6522 | 0,7738 | 0,4294 | 0,1250 |
| `german` | 3.345 | 0,1480 | 0,4111 | 2,78× | 0,5914 | 0,7042 | 0,7848 | 0,7434 | 0,3351 |
| `turkish` | 2.944 | 0,1247 | 0,3068 | 2,46× | 0,5940 | 0,6882 | 0,7509 | 0,6431 | 0,2666 |
| `polish` | 2.599 | 0,0997 | 0,3054 | 3,06× | 0,6168 | 0,6951 | 0,7604 | 0,5714 | 0,1812 |
| `french` | 2.299 | 0,1392 | 0,4054 | 2,91× | 0,6301 | 0,7301 | 0,8077 | 0,7219 | 0,2617 |
| `koreana` | 2.046 | 0,1598 | 0,3121 | 1,95× | 0,5060 | 0,6319 | 0,7000 | 0,7431 | 0,4793 |
| `tchinese` | 1.055 | 0,1953 | 0,3988 | 2,04× | 0,5381 | 0,6505 | 0,7285 | 0,7816 | 0,4806 |
| `czech` | 679 | 0,1046 | 0,3874 | 3,70× | 0,6069 | 0,6747 | 0,7598 | 0,5352 | 0,1859 |
| `italian` | 644 | 0,1165 | 0,4002 | 3,44× | 0,5980 | 0,7163 | 0,7912 | 0,7067 | 0,2742 |
| `japanese` | 510 | 0,2078 | 0,3608 | 1,74× | 0,4540 | 0,6132 | 0,6736 | 0,8774 | 0,6510 |

14 dil pazarında ROC-AUC `0,6736` (`japanese`) ile `0,8077` (`french`) arasında (`0,134` fark), dengeli doğruluk ise `0,6132` ile `0,7301` arasında değişmektedir. Türkçe (`turkish`, `n = 2.944`) `0,6882` dengeli doğruluk ve `0,7509` ROC-AUC ile genel test ortalamasına çok yakındır. Buna karşın **Doğu Asya pazarlarında** (`japanese`, `tchinese`, `schinese`, `koreana`) yüksek baz önerilmeme oranı (%16,0–%20,8) sabit `0,5` eşiğinde çok yüksek yanlış pozitif oranına (`%47,9–%65,1`) yol açmaktadır; düşük baz oranlı pazarlarda (`brazilian` %8,2, `spanish` %9,0) ise yanlış pozitif oranı düşük kalmakta (`%12,5–%15,3`) fakat olumsuz inceleme yakalama oranı (`%42,9–%54,0`) gerilemektedir. Bu bulgu, gerçek bir erken uyarı sisteminde tek bir sabit `0,5` eşiği yerine **dil pazarına özgü kalibre edilmiş karar eşiklerinin** belirlenmesi gerektiğini göstermektedir.

### 9.3 Yorumlama

Final test kümesinde 5 tekrarla hesaplanan **permütasyon öznitelik önemine** göre (Şekil 9.4, `sonuclar/permutasyon_oznitelik_onemi.csv`) birincil ölçüt olan AP'yi en çok düşüren öznitelikler sırasıyla şunlardır:

1. **`log_oynama` (`0,1280 ± 0,0021`):** Açık ara en güçlü belirleyicidir; oynama süresi bozulduğunda modelin AP'si üçte birden fazla düşer.
2. **`karakter_sayisi` (`0,0788 ± 0,0009`):** Memnuniyetsiz oyuncuların belirgin biçimde daha uzun incelemeler yazması güçlü bir sinyal üretir.
3. **`dil` (`0,0555 ± 0,0017`):** Dil pazarları arasındaki baz memnuniyet ve yazım davranışı farklarını yakalar.
4. **`yil` (`0,0307 ± 0,0006`) ve `ay` (`0,0198 ± 0,0010`):** Dönemsel eğilimleri yansıtır (ancak Tablo 9.2'de gösterildiği gibi çıkarıldıklarında model hâlâ güçlüdür).
5. **`unlem_sayisi` (`0,0182`) ve `soru_sayisi` (`0,0170`):** Yazım üslubunun ve şikâyet tonunun dolaylı göstergeleridir.

Buna karşın `hafta_sonu` (`0,0000`) ve `iki_saatten_az` (`-0,0002`) test kümesinde sıfır katkı göstermiştir. Bu sonuç, §6.5'te RFE'nin bu iki türetilmiş değişkeni 5 katın tamamında elemesiyle ve §5.3'teki EDA karşılıklı bilgi bulgularıyla birebir örtüşmektedir.

**Şekil 9.4** (`docs/sekiller/sekil_permutasyon_oznitelik_onemi.png`) HGB (15 öznitelik) için final test kümesinde permütasyon öznitelik önemi (AP düşüşü, 5 tekrar).

---

## 11. Yeniden Üretilebilirlik

### 11.1 Ortam

Tüm deneyler sabit rastgele tohum (`TOHUM = 42`) ve izole `fet445` Anaconda ortamıyla yürütüldü. Kullanılan temel yazılım sürümleri (`requirements.txt`):
- **Python:** `3.12`
- **Veri ve modelleme:** `pandas==3.1.0`, `pyarrow==26.0.1`, `scikit-learn==1.9.1`, `imbalanced-learn==0.14.2`
- **Görselleştirme ve veri erişimi:** `matplotlib==3.11.2`, `seaborn==0.13.2`, `huggingface_hub==2.4.0`
- **Defter ortamı:** `notebook==7.6.3`, `jupyterlab==4.6.6`, `ipykernel==7.3.0`

**Çalışma süreleri (400.000 eğitim satırı, 5 katlı ÇD):** Tek bir katta eğitim süresi HGB (15) için `3,7 sn`, LR (15) için `1,8–2,1 sn`, Karar Ağacı için `3,4 sn`, Bagging için `14,2 sn`, Random Forest için `15,3 sn` ve Extra Trees için `21,4 sn`'dir. Tüm bireysel modelleme defterleri standart bir dizüstü bilgisayarda 10–25 dakika içinde, ekip analizi defteri (`AtakanSahin_23040101062_HeadsDEV_FET445_2.ipynb`) ise yaklaşık 2 dakika içinde baştan sona tamamlanır. *(Not: Ferhat'ın tam çalıştırması farklı bir bilgisayarda yapıldıysa kullanılan donanım buraya bir cümleyle eklenebilir.)*

### 11.2 Depo içeriği

Projenin herkese açık GitHub deposu: `https://github.com/AtakanSahin99/Steam-Review-Analysis`

```text
Steam-Review-Analysis/
├── data/ortak/          # steam_ortak.parquet (7,7 MB), secilen_dosyalar.txt, veri_sozlugu.md
├── docs/                # Proje önerisi PDF, final raporu PDF, slayt, video (.mp4) ve docs/sekiller/
├── notebooks/
│   ├── EnesHamzaArslan_23040101032_HeadsDEV_FET445_1.ipynb   # Ortak veri hazırlama ve bölme
│   ├── EnesHamzaArslan_23040101032_HeadsDEV_FET445_2.ipynb   # EDA ve veri sözlüğü
│   ├── EnesHamzaArslan_23040101032_HeadsDEV_FET445_3.ipynb   # Enes modelleri (Karşılıklı bilgi, DT, RF)
│   ├── AtakanSahin_23040101062_HeadsDEV_FET445_1.ipynb       # Atakan modelleri (RFE, k-NN, Bagging, HGB test)
│   ├── AtakanSahin_23040101062_HeadsDEV_FET445_2.ipynb       # Ekip tablosu, sağlamlık, hata, permütasyon ve dil analizi
│   └── FerhatSayin_23040101070_HeadsDEV_FET445_1.ipynb       # Ferhat modelleri (Ağaç önemi, NB, Extra Trees)
├── sonuclar/            # ÇD tabloları, final test JSON, sağlamlık, hata, permütasyon ve dil CSV'leri
├── src/metrics_utils.py # Ortak değerlendirme ölçütleri modülü
├── README.md
└── requirements.txt
```

### 11.3 Sonuçların yeniden üretilmesi

Depodaki tüm tablo ve şekiller, göreli yollarla sıfırdan aşağıdaki sırayla yeniden üretilebilir:

1. **Ortamı kurun:**
   ```bash
   conda create -n fet445 python=3.12 -y
   conda activate fet445
   pip install -r requirements.txt
   ```
2. **Ortak veriyi kullanın (veya sıfırdan indirin):** Hazır `data/ortak/steam_ortak.parquet` dosyası depoda yer alır. Ham Hugging Face verisinden sıfırdan üretmek için `EnesHamzaArslan_23040101032_HeadsDEV_FET445_1.ipynb` çalıştırılır.
3. **EDA grafiklerini üretin:** `EnesHamzaArslan_23040101032_HeadsDEV_FET445_2.ipynb` defterini çalıştırın.
4. **Üç üyenin modelleme defterlerini çalıştırın:** `EnesHamzaArslan_..._3.ipynb`, `AtakanSahin_..._1.ipynb` ve `FerhatSayin_..._1.ipynb` defterlerini çalıştırın (`sonuclar/*_cd.csv` ve final test çıktıları oluşur).
5. **Ekip analizini üretin:** `AtakanSahin_23040101062_HeadsDEV_FET445_2.ipynb` defterini çalıştırarak `sonuclar/` altındaki ekip karşılaştırma, sağlamlık, hata, permütasyon ve dil analizi tabloları ile `docs/sekiller/` grafiklerini yeniden oluşturun.
