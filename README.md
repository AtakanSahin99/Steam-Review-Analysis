# Steam Oyun Değerlendirmelerinde Bölgesel Oynama Profillerine Göre Oyuncu Memnuniyeti Tahmini

**Ders:** Veri Madenciliği (FET445) — Final Projesi  
**Öğretim Üyesi:** Dr. Yıldız Karadayı  
**Ekip:** HeadsDEV — Atakan Şahin (`23040101062`), Enes Hamza Arslan (`23040101032`), Ferhat Sayın (`23040101070`)

## Araştırma Sorusu
> **Steam Oyun Değerlendirmelerinde Bölgesel Oynama Profillerine Göre Oyuncu Memnuniyeti Nasıl Tahmin Edilebilir?**

## Projenin Amacı
Steam üzerinde farklı dil ve bölge pazarlarındaki oyuncuların oyun oynama alışkanlıkları, satın alma tercihleri ve inceleme davranışları önemli ölçüde farklılık gösterir. Bu projenin temel amacı, bölgesel oynama profillerinden yola çıkarak bir oyuncunun bir oyundan memnun kalıp kalmayacağını tahmin etmek ve **oyuncuların gerçekten sevebileceği oyunları önerebilmek** için veriye dayalı karar desteği sunmaktır.

Elde edilen bulgular:
- **Oyuncular için:** Oynama profiline ve bölgesel eğilimlere uygun, beğenilme olasılığı yüksek oyunların öne çıkarılmasına,
- **Oyun geliştiricileri ve yayıncılar için:** Bölgesel pazar yerelleştirmesi, erken erişim stratejileri ve memnuniyetsizlik yaratan dönemlerin önceden tespit edilmesine katkı sağlar.

## Veri Seti ve Atıf
- **Veri Seti:** Steam Reviews (`adde023/steam-reviews`, Hugging Face — yaklaşık 114 milyon inceleme, 24 sütun).
- **Lisans:** `CC BY-NC 4.0` (akademik kullanıma açık).
- **Veri Erişimi:** Çalışmada kullanılan temizlenmiş ve örneklenmiş ortak veri seti ile bölme indeksleri `data/ortak/` klasöründe (100 MB altında) yer almaktadır. Ham veri setine aşağıdaki kaynaklardan ulaşılabilir:
  - `[1] adde023, "Steam Reviews Dataset," Hugging Face, 2026. [Çevrimiçi]. Erişim: https://huggingface.co/datasets/adde023/steam-reviews`
  - `[2] kieranpoc, "Steam Reviews," Kaggle. [Çevrimiçi]. Erişim: https://www.kaggle.com/datasets/kieranpoc/steam-reviews`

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
conda create -n fet445 python=3.11 -y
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
4. `notebooks/AtakanSahin_23040101062_HeadsDEV_FET445_2.ipynb` — Ekip karşılaştırması, hata ve bölgesel/dil bazlı analiz

## Teslim Dosyaları ve Bağlantılar
- **Proje Önerisi:** `docs/AtakanSahin_23040101062_HeadsDEV_FET445_ProjectOutline.pdf`
- **Final Raporu (PDF):** `docs/AtakanSahin_23040101062_HeadsDEV_FET445_ProjectReport.pdf`
- **PowerPoint Sunumu:** `docs/[SunumDosyaAdi].pptx`
- **Sunum Videosu (MP4):** `docs/AtakanSahin_23040101062_HeadsDEV_FET445_Presentation.mp4`
- **YouTube Sunum Bağlantısı:** `[YouTube bağlantısı eklenecek]`
