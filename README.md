# Steam Oyun Değerlendirmelerinde Dil Pazarı ve Oynama Özelliklerine Göre Oyuncu Memnuniyetinin Tahmini

**Ders:** Veri Madenciliği (FET445) — Final Projesi  
**Öğretim Üyesi:** Dr. Yıldız Karadayı  
**Ekip:** HeadsDEV — Atakan Şahin (`23040101062`), Enes Hamza Arslan (`23040101032`), Ferhat Sayın (`23040101070`)

## Araştırma Sorusu
> **Bir Steam incelemesinde kayıtlı "önermiyorum" kararı; oynama süresi, edinme biçimi, zaman, dil ve yazım özelliklerinden ne ölçüde tahmin edilebilir?**

## Projenin Amacı
Farklı dil pazarlarındaki Steam oyuncularının oynama süreleri, oyunu edinme biçimleri ve inceleme davranışları birbirinden ayrışır. Bu proje, bu özelliklerden yola çıkarak bir oyuncunun oyundan memnun kalıp kalmadığını (incelemedeki tavsiye kararını) tahmin eder ve üç farklı öznitelik seçimi yolunu aynı veri, aynı katlar ve aynı ölçütlerle karşılaştırır.

Elde edilen bulgular, oyun geliştiricileri ve yayıncılar için memnuniyetsizliğin hangi dil pazarlarında, oynama sürelerinde ve dönemlerde yoğunlaştığını gösterir.

**Not:** Veri setinde ülke bilgisi yoktur; pazarlar inceleme diliyle temsil edilir. Dil, oyuncunun yaşadığı ülkeyi göstermez. Proje önerisindeki K-Means ile bölgesel profil çıkarma adımı, tek araştırma sorusuna odaklanmak için kapsam dışında bırakılmıştır.

## Veri Seti ve Atıf
- **Veri Seti:** [Steam Reviews (`adde023/steam-reviews`)](https://huggingface.co/datasets/adde023/steam-reviews) — Hugging Face (yaklaşık 114 milyon inceleme, 24 sütun).
- **Lisans:** `CC BY-NC 4.0` (akademik kullanıma açık).
- **Veri Erişimi:** Çalışmada kullanılan temizlenmiş ve örneklenmiş ortak veri seti ile bölme indeksleri `data/ortak/` klasöründe (100 MB altında) yer almaktadır. Ham veri setine aşağıdaki kaynaklardan ulaşılabilir:
  - `[V1]` adde023, "Steam Reviews Dataset," Hugging Face, 2026. [Çevrimiçi]. Erişim: [https://huggingface.co/datasets/adde023/steam-reviews](https://huggingface.co/datasets/adde023/steam-reviews)
  - `[V2]` kieranpoc, "Steam Reviews," Kaggle. [Çevrimiçi]. Erişim: [https://www.kaggle.com/datasets/kieranpoc/steam-reviews](https://www.kaggle.com/datasets/kieranpoc/steam-reviews)

## Depo Yapısı
```text
.
├── data/
│   └── ortak/              # Ortak temizlenmiş veri örneklemi, bölme indeksleri ve veri sözlüğü
├── docs/                   # Proje önerisi, final raporu (PDF), sunum slaytları (.pptx) ve video (.mp4)
├── notebooks/              # Çalıştırma sırasına göre numaralandırılmış Jupyter Notebook dosyaları
├── src/                    # Ortak değerlendirme ölçütleri modülü (metrics_utils.py)
├── .gitignore
├── README.md
└── requirements.txt
```

## Kurulum (`fet445` Ortamı)
```bash
conda create -n fet445 python=3.12 -y
conda activate fet445
pip install -r requirements.txt
```

## Çalıştırma Sırası
Tüm defterler göreli dosya yolları ve sabit tohum değeri (`42`) ile baştan sona yeniden üretilebilir biçimde hazırlanmıştır:

1. `notebooks/EnesHamzaArslan_23040101032_HeadsDEV_FET445_1.ipynb` — Ortak veri hazırlama ve bölme
2. `notebooks/EnesHamzaArslan_23040101032_HeadsDEV_FET445_2.ipynb` — Keşifsel veri analizi (EDA) ve veri sözlüğü
3. Bireysel modelleme defterleri *(aynı veri üzerinde paralel çalıştırılabilir)*:
   - `notebooks/EnesHamzaArslan_23040101032_HeadsDEV_FET445_3.ipynb`
   - `notebooks/AtakanSahin_23040101062_HeadsDEV_FET445_1.ipynb`
   - `notebooks/FerhatSayin_23040101070_HeadsDEV_FET445_1.ipynb`
4. `notebooks/AtakanSahin_23040101062_HeadsDEV_FET445_2.ipynb` — Ekip karşılaştırması, hata ve dil bazlı analiz

## Teslim Dosyaları ve Bağlantılar
- **GitHub Deposu:** [https://github.com/AtakanSahin99/Steam-Review-Analysis](https://github.com/AtakanSahin99/Steam-Review-Analysis)
- **YouTube Sunum Bağlantısı:** [https://youtu.be/qBHL6_yuldo](https://youtu.be/qBHL6_yuldo)
- **Veri Seti (Hugging Face):** [https://huggingface.co/datasets/adde023/steam-reviews](https://huggingface.co/datasets/adde023/steam-reviews)
- **Final Raporu (PDF):** `docs/HeadsDEV_FET445_ProjectReport.pdf`
- **PowerPoint Sunumu (PPTX & PDF):** `docs/HeadsDEV_FET445_Sunum.pptx` · `docs/HeadsDEV_FET445_Sunum.pdf`
- **Sunum Videosu (MP4):** `docs/HeadsDEV_FET445_Sunum_Sesli.mp4`
