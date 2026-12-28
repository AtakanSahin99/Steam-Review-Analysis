# Steam Oyun Değerlendirmelerinde Olumsuz İnceleme Tahmini — HeadsDEV

**Ders:** Veri Madenciliği (FET445) — Final Projesi  
**Öğretim Üyesi:** Dr. Yıldız Karadayı  
**Ekip:** HeadsDEV  
- **Atakan Şahin** (`23040101062`) — RFE (sarmalayıcı), Kukla / LR / k-NN / HGB / Bagging, GitHub düzeni, ortak ölçütler, ekip analizi (`§7, §8, §9, §11`)
- **Enes Hamza Arslan** (`23040101032`) — Karşılıklı bilgi (filtre), Kukla / LR / Karar Ağacı / HGB / Random Forest, ortak veri, bölme, EDA, veri sözlüğü, rapor birleştirme (`§4, §5, §6, §10, §12`)
- **Ferhat Sayın** (`23040101070`) — Ağaç tabanlı önem (gömülü), Kukla / LR / Naive Bayes / HGB / Extra Trees, ilgili çalışmalar, rapor başı, sunum slaytları (`§1, §2, §3`)

## 1. Araştırma Sorusu ve Amaç
- **Araştırma Sorusu:** Bir Steam incelemesinde kayıtlı **"önermiyorum"** kararı; inceleme anında bilinen oynama süresi, edinme biçimi, zaman, dil ve yazım özelliklerinden ne ölçüde tahmin edilebilir?
- **Alt Analiz (Etik ve Adalet):** Model performansı dil pazarlarına göre nasıl değişiyor?
- **Rota ve Hedef:** Sınıflandırma — pozitif sınıf **`önermiyorum = 1`**, negatif sınıf **`öneriyorum = 0`** (orijinal `voted_up` sütunu azınlık sınıfı odaklı AP değerlendirmesi için ters çevrilmiştir).
- **Amaç:** Yalnızca tek bir yüksek skor üretmek değil; üç farklı öznitelik seçimi ve modelleme yolunu ortak veri, ortak bölme ve ortak ölçütlerle adil biçimde karşılaştırmak.

## 2. Veri Seti, Lisans ve Yeniden Üretilebilirlik
- **Kaynak:** Hugging Face — `adde023/steam-reviews` (Steam User Reviews API / Kaggle `kieranpoc/steam-reviews` türevi, ~114 milyon satır, 24 sütun).
- **Lisans:** `CC BY-NC 4.0` (akademik kullanıma açık).
- **Verinin Edinilmesi ve Örnekleme:**
  1. Ham veri Hugging Face üzerinden eşit aralıklı ~100 Parquet dosyasından çekilir (`EnesHamzaArslan_23040101032_HeadsDEV_FET445_1.ipynb`).
  2. Tekrar eden kayıtlar temizlenir, oyuncu başına rastgele tek inceleme bırakılır (`RANDOM_STATE = 42`), kimlik ve ham metin sütunları silinir.
  3. İnceleme sonrası / toplama anında oluşan sızıntı sütunları (`author_playtime_forever`, `author_playtime_last_two_weeks`, `author_last_played`, `author_num_games_owned`, `author_num_reviews`, `votes_up`, `votes_funny`, `weighted_vote_score`, `comment_count`, `timestamp_updated`) model dışı bırakılır; 16 yapısal öznitelik türetilir.
  4. Temizlenmiş ortak örneklem dosyası (100 MB altında) ve ortak bölme/5-katlı ÇD indeksleri `data/` klasöründe saklanmıştır; yeniden çalıştırma için 23 GB ham veriyi tekrar indirmek gerekmez.

**IEEE Atıflar:**
- `[1] adde023, "Steam Reviews Dataset," Hugging Face, 2026. [Çevrimiçi]. Erişim: https://huggingface.co/datasets/adde023/steam-reviews`
- `[2] kieranpoc, "Steam Reviews," Kaggle. [Çevrimiçi]. Erişim: https://www.kaggle.com/datasets/kieranpoc/steam-reviews`

## 3. Ortak Değerlendirme Protokolü
- **Bölme ve Tohum:** Sabit `RANDOM_STATE = 42` ile tek, ortak katmanlı `%80 eğitim / %20 test` bölmesi ve ortak 5-katlı katmanlı çapraz doğrulama (ÇD).
- **Ölçütler (Karar Eşiği = 0,5):** Birincil ölçüt **AP (PR-AUC)**; destekleyici ölçütler **Makro F1**, **Dengeli Doğruluk** ve **ROC-AUC** (tüm ÇD sonuçları `ortalama ± ss` olarak raporlanır).
- **Sızıntı ve Dengesizlik Önlemi:** Kodlama, ölçekleme, öznitelik seçimi (`memory` önbellekli) ve alt örnekleme yalnızca `scikit-learn Pipeline` içinde, eğitim katlarında öğrenilir. `LR`, `Karar Ağacı`, `RF`, `Extra Trees`, `HGB` ve `Bagging` içi ağaçlarda `class_weight="balanced"`; `k-NN` ve `Naive Bayes` için `src/metrics_utils.py` içindeki `UndersampledClassifier` ile fold-içi alt örnekleme uygulanır.
- **Test Kuralı:** Nihai test kümesi yalnızca üç bireysel defter tamamlandıktan sonra, üye başına seçilen tek model için **yalnızca bir kez** açılır.

## 4. Depo Yapısı
```text
.
├── data/                   # Ortak temizlenmiş veri örneklemi (<100 MB), bölme/ÇD indeksleri, veri sözlüğü
├── notebooks/              # Numaralı Jupyter Notebook dosyaları (Türkçe karaktersiz adlandırma)
├── reports/                # Proje önerisi, final raporu (PDF), PowerPoint sunumu (.pptx) ve video (.mp4)
├── src/
│   └── metrics_utils.py    # Ortak ölçütler, sızıntısız alt örnekleyici ve özet tablo modülü
├── README.md
└── requirements.txt
```

## 5. Kurulum (`fet445` Ortamı)
```bash
conda create -n fet445 python=3.11 -y
conda activate fet445
pip install -r requirements.txt
```

## 6. Notebook Çalıştırma Sırası
Tüm defterler göreli dosya yolları kullanır ve baştan sona (`Restart & Run All`) hatasız çalışacak biçimde yapılandırılmıştır:

1. `notebooks/EnesHamzaArslan_23040101032_HeadsDEV_FET445_1.ipynb` — Ortak veri örnekleme, temizleme, 16 öznitelik üretimi, 80/20 bölme, 5-katlı ÇD indeksleri ve öğrenme eğrisi (100 bin vs. 500 bin kararı).
2. `notebooks/EnesHamzaArslan_23040101032_HeadsDEV_FET445_2.ipynb` — Keşifsel Veri Analizi (EDA) ve veri sözlüğü.
3. **Bireysel Modelleme Defterleri** *(ortak veri ve `src/metrics_utils.py` ile birbirinden bağımsız çalıştırılabilir)*:
   - `notebooks/EnesHamzaArslan_23040101032_HeadsDEV_FET445_3.ipynb` — Karşılıklı bilgi filtresi + Kukla, LR, Karar Ağacı, HGB, Random Forest.
   - `notebooks/AtakanSahin_23040101062_HeadsDEV_FET445_1.ipynb` — RFE (sarmalayıcı) + Kukla, LR, k-NN, HGB, Bagging (50 ağaç, `max_depth<=12`).
   - `notebooks/FerhatSayin_23040101070_HeadsDEV_FET445_1.ipynb` — Ağaç tabanlı önem (gömülü) + Kukla, LR, Naive Bayes, HGB, Extra Trees.
4. `notebooks/AtakanSahin_23040101062_HeadsDEV_FET445_2.ipynb` — Ekip karşılaştırma tablosu, HGB ek kontrolleri (görülmemiş oyunlar, yıl/ay olmadan), karışıklık matrisi, hata analizi, permütasyon önemi ve dil pazarlarına göre başarı karşılaştırması.

## 7. Teslim Çıktıları ve Bağlantılar
- **Proje Önerisi:** `reports/AtakanSahin_23040101062_HeadsDEV_FET445_ProjectOutline.pdf`
- **Final Raporu (PDF):** `reports/AtakanSahin_23040101062_HeadsDEV_FET445_ProjectReport.pdf`
- **PowerPoint Sunumu:** `reports/[SunumDosyaAdi].pptx`
- **Sunum Videosu (MP4, <100 MB):** `reports/AtakanSahin_23040101062_HeadsDEV_FET445_Presentation.mp4`
- **YouTube Sunum Bağlantısı:** `[YouTube bağlantısı eklenecek]`
