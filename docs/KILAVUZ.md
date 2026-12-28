# HeadsDEV Çalışma Kılavuzu: Kim Ne Yapacak?

FET445 Veri Madenciliği Final Projesi. Enes Hamza Arslan, Atakan Şahin, Ferhat Sayın.

## 1. Proje kısaca

- **Başlık:** Steam Oyun Değerlendirmelerinde Dil Pazarı ve Oynama Özelliklerine Göre Oyuncu Memnuniyetinin Tahmini
- **Soru:** Bir Steam incelemesinde kayıtlı "önermiyorum" kararı; oynama süresi, edinme biçimi, zaman, dil ve yazım özelliklerinden ne ölçüde tahmin edilebilir?
- **Veri:** Hugging Face `adde023/steam-reviews`. Yaklaşık 114 milyon satır, 24 sütun.
- **Hedef:** "Önermiyorum" = 1, "öneriyorum" = 0.
- **Amaç:** Yalnızca yüksek skor değil, üç farklı yolu adil biçimde karşılaştırmak.

## 2. Kim ne yapacak?

|  | Enes | Atakan | Ferhat |
|---|---|---|---|
| Öznitelik seçimi | Karşılıklı bilgi (filtre) | RFE (sarmalayıcı) | Ağaç tabanlı önem (gömülü) |
| Ortak modeller | Kukla, LR, HGB | Kukla, LR, HGB | Kukla, LR, HGB |
| Ek temel model | Karar ağacı | k-NN | Naive Bayes |
| Ek topluluk modeli | Random Forest | Bagging (50 ağaç, derinlik en fazla 12) | Extra Trees |
| Ekip işi | Veri, bölme, veri sözlüğü, grafikler, raporu birleştirme | GitHub, ortak ölçütler, sonuç tablosu, dil ve hata analizi | Benzer çalışmalar, raporun başı, slayt |
| Rapor bölümleri | §4, §5, §6, §10, §12 | §7, §8, §9, §11 | §1, §2, §3 |

LR: lojistik regresyon. HGB: HistGradientBoosting. Herkes §6.5 ve §7'ye kendi yöntemini anlatan birer paragraf ekler.

## 3. Kişisel yapılacaklar

### Enes

- [ ] Yaklaşık 100 Parquet dosyasından 500 bin satırlık havuzu oluşturmak
- [ ] Tekrarları temizlemek, oyuncu başına tek inceleme bırakmak
- [ ] 15 özniteliği çıkarmak, kimlikleri ve ham metni silmek
- [ ] Test kümesini ve 5 katı belirleyip kaydetmek
- [ ] Öğrenme eğrisini çizmek, 100 bin mi 500 bin mi kararını ekiple vermek
- [ ] Son veri dosyasını Atakan ve Ferhat'a göndermek
- [ ] Veri sözlüğünü ve EDA grafiklerini hazırlamak
- [ ] Kendi model defterini yazmak ve çalıştırmak
- [ ] Raporu Word şablonunda birleştirmek

### Atakan

- [ ] GitHub deposunu düzenlemek: klasörler, README, `requirements.txt`, öneri PDF'i
- [ ] Herkesin kullanacağı ortak ölçüt kodunu yazıp paylaşmak
- [ ] Kendi model defterini yazmak ve çalıştırmak
- [ ] HGB ile ek kontroller: görülmemiş oyunlar, yıl ve ay olmadan
- [ ] Üç defterin sonuçlarını ekip tablosunda toplamak
- [ ] En iyi modelde karışıklık matrisi, hata analizi ve permütasyon önemi
- [ ] Dillere göre başarıyı karşılaştırmak
- [ ] Deponun herkese açık olduğunu ve dosya boyutlarını kontrol etmek

### Ferhat

- [ ] İnternet varken Anaconda'yı ve kütüphaneleri kurmak, veri dosyasını almak
- [ ] 2–4 benzer çalışma bulup karşılaştırma tablosunu yazmak
- [ ] Raporun §1, §2 ve §3 bölümlerini yazmak
- [ ] Kendi model defterini yazıp önce 5 bin satırda denemek
- [ ] Tam çalıştırmayı yapmak; bilgisayarı yetmezse defteri Enes'e göndermek
- [ ] Slaytı hazırlamak, ilk slayta ad ve numaraları yazmak

**Yedek plan:** Tam çalıştırma Enes'in bilgisayarında yapılırsa kod yine Ferhat'ındır. Kullanılan donanım raporda §11.1'e yazılır.

## 4. İş sırası

| Adım | Kim | Bitti sayılması için |
|---|---|---|
| 1. Ortam kurulumu | Herkes | `fet445` ortamı açılıyor |
| 2. Ortak veri | Enes | Veri, test kümesi ve katlar paylaşıldı, artık değişmiyor |
| 3. EDA ve rapor başı | Enes, Ferhat | Grafikler ve §1–4 taslağı hazır |
| 4. Model defterleri | Herkes, aynı anda | Baştan sona hatasız, ÇD tablosu dolu |
| 5. Final testi | Herkes | Her üye tek modelini bir kez denedi |
| 6. Ekip analizi | Atakan | Ekip tablosu, hata ve dil analizi hazır |
| 7. Slayt ve video | Ferhat + ekip | En fazla 10 dakika, YouTube'da |
| 8. Rapor | Enes + ekip | Bağlantılar kapakta, PDF alındı |
| 9. Teslim | Herkes | GitHub, üç ALMS ZIP'i ve basılı rapor tamam |

Atakan ortak ölçüt kodunu ve GitHub düzenini 2. adım sürerken hazırlar. Böylece 4. adımda kimse beklemez.

## 5. 100 bin mi, 500 bin mi?

- Havuz önce %80 eğitim, %20 test olarak ayrılır. 100 binlik veri: eğitim kısmından 80 bin, test kısmından 20 bin satır.
- Enes yalnızca **eğitim** kısmında HGB ile artan veri miktarlarını dener ve AP skoruna bakar. Test kısmına dokunulmaz.
- **Kural:** 80 binden 400 bin eğitim satırına geçince AP artışı **0,01'i geçerse 500 bin**, geçmezse **100 bin** kullanılır.
- Karar model defterlerinden önce bir kez verilir. **Üç üye de aynı veriyi kullanır.**
- 500 bine geçilirse Ferhat'ın tam çalıştırması Enes'in bilgisayarında yapılır.

## 6. Herkesin defterinde olması gerekenler

1. Ortak veriyi göreli yolla okuma, sabit tohum (42).
2. Kukla model (`most_frequent`), 2 temel ve 2 topluluk modeli.
3. LR ve HGB hem 15 öznitelikle hem kendi seçtiği alt kümeyle.
4. Kodlama, ölçekleme, öznitelik seçimi ve alt örnekleme Pipeline içinde. Seçim adımı önbelleğe alınır (`memory`).
5. Dengesizlik: `class_weight="balanced"`; Bagging'de içindeki ağaçta; k-NN ve Naive Bayes'te alt örnekleme.
6. Aynı 5 kat, model başına en fazla 6 ayar. Önce tek ayarla dene, sonra aramayı aç.
7. Ölçütler: AP (birincil), makro F1, dengeli doğruluk, ROC-AUC. Karar eşiği 0,5.
8. Son tablo: model, öznitelik sayısı, ÇD ortalama ± ss, eğitim süresi, seçilen modelin test skoru.
9. 3–4 cümle yorum: kuklaya göre kazanç ve eğitim–ÇD farkı.

**Başarı hedefi:** AP kuklanın en az 2 katı, makro F1 kukladan en az 0,10 yüksek.

## 7. Bozulmaması gereken kurallar

- Test kümesi **yalnızca bir kez**, üç defter hazır olunca açılır. Sonuç kötü olsa da modele dönülmez.
- Ortak veri paylaşıldıktan sonra kimse kendi başına değiştirmez.
- Sonradan oluşan sütunlar (toplam oynama, son iki hafta, oylar, yorum sayısı vb.) modele girmez.
- Herkes kendi defterini yazar ve anlatabilir.
- Her grafikte başlık, eksen adı, birim ve desteklediği kararı anlatan bir cümle bulunur.

## 8. Dosya adları

| Dosya | Ad |
|---|---|
| Enes: ortak veri | `EnesHamzaArslan_23040101032_HeadsDEV_FET445_1.ipynb` |
| Enes: EDA | `EnesHamzaArslan_23040101032_HeadsDEV_FET445_2.ipynb` |
| Enes: modeller | `EnesHamzaArslan_23040101032_HeadsDEV_FET445_3.ipynb` |
| Atakan: modeller | `AtakanSahin_23040101062_HeadsDEV_FET445_1.ipynb` |
| Atakan: ekip analizi | `AtakanSahin_23040101062_HeadsDEV_FET445_2.ipynb` |
| Ferhat: modeller | `FerhatSayin_23040101070_HeadsDEV_FET445_1.ipynb` |
| Rapor | `<AdSoyad>_<No>_HeadsDEV_FET445_ProjectReport.pdf` |
| Video | `<AdSoyad>_<No>_HeadsDEV_FET445_Presentation.mp4` |

Defterlerde yazan kişinin, rapor ve videoda dosyayı teslim eden üyenin adı ve numarası kullanılır. Boşluk ve Türkçe karakter olmaz.

## 9. Teslim kontrol listesi

- [ ] **GitHub (herkese açık):** rapor, öneri PDF'i, defterler, slayt, README, `requirements.txt`, veri, veri sözlüğü, MP4, YouTube bağlantısı. Her dosya 100 MB altında.
- [ ] **ALMS:** Her üye tüm teslimleri tek ZIP olarak kendi hesabından yükler. Yalnızca buradaki dosyalar notlandırılır. Son saat final günü 23:59.
- [ ] **Rapor:** Word şablonu, hedef 12–15 sayfa, IEEE atıflar, katkı beyanları. Kapakta GitHub ve YouTube bağlantıları.
- [ ] **Sınav:** Üç üye de imza atar, ekip bir basılı rapor verir.
