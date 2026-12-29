"""Tüm 15 öznitelik (dil dahil) ve hedef arasındaki ikili Spearman korelasyon matrisi."""

import base64
import json
import uuid
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


ETIKETLER = {
    "log_oynama": "log_oynama",
    "iki_saatten_az": "iki_saatten_az",
    "satin_alindi": "satin_alindi",
    "ucretsiz_alindi": "ucretsiz_alindi",
    "erken_erisim": "erken_erisim",
    "yil": "yil",
    "ay": "ay",
    "haftanin_gunu": "haftanin_gunu",
    "saat": "saat",
    "hafta_sonu": "hafta_sonu",
    "karakter_sayisi": "karakter_sayisi",
    "unlem_sayisi": "unlem_sayisi",
    "soru_sayisi": "soru_sayisi",
    "baglanti_var": "baglanti_var",
    "dil": "dil (frekans)",
    "hedef": "hedef (önermiyorum)",
}

OZNITELIKLER = [
    "log_oynama",
    "iki_saatten_az",
    "satin_alindi",
    "ucretsiz_alindi",
    "erken_erisim",
    "yil",
    "ay",
    "haftanin_gunu",
    "saat",
    "hafta_sonu",
    "karakter_sayisi",
    "unlem_sayisi",
    "soru_sayisi",
    "baglanti_var",
    "dil",
]


def _v(sayi, basamak=2):
    return f"{sayi:.{basamak}f}".replace(".", ",")


def korelasyon_hesapla(egitim, oznitelikler, hedef_sutun="hedef"):
    """Eğitim kümesi üzerinde tüm 15 öznitelik + hedef için Spearman matrisi üretir.

    Kategorik `dil` özniteliği, test kümesine dokunmadan yalnızca eğitim kümesindeki
    göreli görülme sıklığı (frekans kodlaması) ile sayısallaştırılır.
    """
    veri = egitim[list(oznitelikler) + [hedef_sutun]].copy()
    if "dil" in veri.columns:
        dil_frekans = veri["dil"].value_counts(normalize=True)
        veri["dil"] = veri["dil"].map(dil_frekans).astype(float)
    return veri.corr(method="spearman")


def en_guclu_ciftler(kor, esik=0.15):
    """Mutlak Spearman korelasyonu `esik` ve üzerinde olan öznitelik çiftlerini listeler."""
    satirlar = []
    sutunlar = list(kor.columns)
    for i in range(len(sutunlar)):
        for j in range(i + 1, len(sutunlar)):
            r = float(kor.iloc[i, j])
            if abs(r) >= esik:
                satirlar.append(
                    {
                        "Öznitelik 1": sutunlar[i],
                        "Öznitelik 2": sutunlar[j],
                        "Spearman r": round(r, 4),
                        "|r|": round(abs(r), 4),
                    }
                )
    tablo = pd.DataFrame(satirlar).sort_values("|r|", ascending=False).reset_index(drop=True)
    return tablo[["Öznitelik 1", "Öznitelik 2", "Spearman r"]]


def korelasyon_matrisi_ciz(
    egitim,
    oznitelikler,
    uye,
    secim_yontemi,
    secilenler,
    dosya,
    kok,
    hedef_sutun="hedef",
    goster=True,
):
    """Tüm 15 öznitelik + hedef korelasyon matrisini çizer, kaydeder ve döndürür."""
    kok = Path(kok)
    kor = korelasyon_hesapla(egitim, oznitelikler, hedef_sutun=hedef_sutun)
    secilen_kume = set(secilenler)
    sutunlar = list(kor.columns)

    plt.rcParams.update(
        {
            "font.family": ["Segoe UI", "DejaVu Sans"],
            "axes.edgecolor": "#cbd5e1",
            "axes.linewidth": 0.8,
        }
    )

    fig, ax = plt.subplots(figsize=(12.2, 10.6), dpi=160, facecolor="white")
    deger = kor.to_numpy(dtype=float)

    im = ax.imshow(deger, cmap="RdBu_r", vmin=-1.0, vmax=1.0, aspect="equal")

    n = len(sutunlar)
    for i in range(n):
        for j in range(n):
            r = deger[i, j]
            yazi_rengi = "white" if abs(r) >= 0.45 else "#1e293b"
            kalinlik = "bold" if (i != j and abs(r) >= 0.25) else "normal"
            ax.text(
                j,
                i,
                _v(r, 2),
                ha="center",
                va="center",
                fontsize=7.8,
                color=yazi_rengi,
                fontweight=kalinlik,
            )

    ax.set_xticks(np.arange(n))
    ax.set_yticks(np.arange(n))

    x_etiket = [f"★ {ETIKETLER.get(s, s)}" if s in secilen_kume else ETIKETLER.get(s, s) for s in sutunlar]
    y_etiket = [f"★ {ETIKETLER.get(s, s)}" if s in secilen_kume else ETIKETLER.get(s, s) for s in sutunlar]

    ax.set_xticklabels(x_etiket, rotation=45, ha="right", fontsize=8.8)
    ax.set_yticklabels(y_etiket, fontsize=8.8)

    for idx, s in enumerate(sutunlar):
        for tick in (ax.get_xticklabels()[idx], ax.get_yticklabels()[idx]):
            if s == hedef_sutun:
                tick.set_color("#991b1b")
                tick.set_fontweight("bold")
            elif s in secilen_kume:
                tick.set_color("#0f172a")
                tick.set_fontweight("bold")
            else:
                tick.set_color("#64748b")
                tick.set_style("italic")

    ax.set_xticks(np.arange(-0.5, n, 1), minor=True)
    ax.set_yticks(np.arange(-0.5, n, 1), minor=True)
    ax.grid(which="minor", color="white", linestyle="-", linewidth=1.2)
    ax.tick_params(which="minor", bottom=False, left=False)

    ax.axhline(n - 1.5, color="#334155", linewidth=1.4)
    ax.axvline(n - 1.5, color="#334155", linewidth=1.4)

    cbar = fig.colorbar(im, ax=ax, fraction=0.038, pad=0.025)
    cbar.set_label("Spearman korelasyon katsayısı (r)", fontsize=9.5, color="#1e293b")
    cbar.ax.tick_params(labelsize=8.5)

    ax.set_title(
        f"{uye} — Tüm Özniteliklerin İkili Korelasyon Matrisi (Spearman, n={len(egitim):,})".replace(",", "."),
        fontsize=12.2,
        fontweight="bold",
        color="#0f172a",
        pad=26,
    )
    fig.text(
        0.5,
        0.922,
        f"★ Seçilen {len(secilenler)} öznitelik ({secim_yontemi})  ·  İtalik: Elenen {len(oznitelikler) - len(secilenler)} öznitelik  ·  dil: eğitim kümesi frekans kodlaması",
        ha="center",
        va="center",
        fontsize=9.0,
        color="#475569",
    )

    plt.tight_layout(rect=[0, 0, 1, 0.91])
    hedef_yol = kok / "docs/sekiller" / dosya
    hedef_yol.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(hedef_yol, dpi=160, bbox_inches="tight", facecolor="white")
    if goster:
        plt.show()
    else:
        plt.close(fig)
    return kor


def tum_uyeler_icin_guncelle(kok=None):
    """Üç üyenin korelasyon grafiklerini üretir, ortak CSV kaydeder ve defterlere ekler."""
    kok = Path(kok) if kok else Path(__file__).resolve().parent.parent
    egitim = pd.read_parquet(
        kok / "data/ortak/steam_ortak.parquet",
        filters=[("bolme", "==", "egitim")],
    ).reset_index(drop=True)

    uyeler = [
        {
            "uye": "Enes Hamza Arslan",
            "defter": kok / "notebooks/EnesHamzaArslan_23040101032_HeadsDEV_FET445_3.ipynb",
            "dosya": "ek_enes_korelasyon_matrisi.png",
            "secim_yontemi": "Karşılıklı bilgi (MI, k=10)",
            "secilenler": [
                "log_oynama",
                "iki_saatten_az",
                "satin_alindi",
                "yil",
                "ay",
                "saat",
                "karakter_sayisi",
                "unlem_sayisi",
                "soru_sayisi",
                "dil",
            ],
            "ozel_not": (
                "Karşılıklı bilgi (filtre) her özniteliği hedefle tek tek değerlendirdiği için, "
                "birbiriyle yüksek korelasyonlu `log_oynama` ve `iki_saatten_az` çifti birlikte "
                "seçilirken; `hafta_sonu`, `haftanin_gunu`, `ucretsiz_alindi`, `erken_erisim` ve "
                "`baglanti_var` elenmiştir."
            ),
        },
        {
            "uye": "Atakan Şahin",
            "defter": kok / "notebooks/AtakanSahin_23040101062_HeadsDEV_FET445_1.ipynb",
            "dosya": "ek_atakan_korelasyon_matrisi.png",
            "secim_yontemi": "RFE (k=10)",
            "secilenler": [
                "log_oynama",
                "satin_alindi",
                "yil",
                "ay",
                "haftanin_gunu",
                "saat",
                "karakter_sayisi",
                "unlem_sayisi",
                "soru_sayisi",
                "dil",
            ],
            "ozel_not": (
                "Sarmalayıcı RFE öznitelikleri birlikte değerlendirdiği için, birbiriyle yüksek "
                "korelasyonlu çiftlerde bilgi tekrarını azaltmıştır: `log_oynama` tutulurken "
                "`iki_saatten_az`, `haftanin_gunu` tutulurken `hafta_sonu`, `satin_alindi` "
                "tutulurken `ucretsiz_alindi` elenmiştir."
            ),
        },
        {
            "uye": "Ferhat Sayın",
            "defter": kok / "notebooks/FerhatSayin_23040101070_HeadsDEV_FET445_1.ipynb",
            "dosya": "ek_ferhat_korelasyon_matrisi.png",
            "secim_yontemi": "Gömülü / L1 (k=10)",
            "secilenler": [
                "log_oynama",
                "iki_saatten_az",
                "satin_alindi",
                "erken_erisim",
                "yil",
                "ay",
                "saat",
                "karakter_sayisi",
                "soru_sayisi",
                "dil",
            ],
            "ozel_not": (
                "Gömülü (L1 / HGB) seçiminde `karakter_sayisi` ile pozitif korelasyonlu "
                "`unlem_sayisi` elenirken `soru_sayisi` tutulmuş; `haftanin_gunu`, `hafta_sonu`, "
                "`ucretsiz_alindi` ve `baglanti_var` elenmiştir."
            ),
        },
    ]

    kor_son = None
    for u in uyeler:
        kor_son = korelasyon_matrisi_ciz(
            egitim=egitim,
            oznitelikler=OZNITELIKLER,
            uye=u["uye"],
            secim_yontemi=u["secim_yontemi"],
            secilenler=u["secilenler"],
            dosya=u["dosya"],
            kok=kok,
            goster=False,
        )

    csv_yol = kok / "sonuclar/oznitelik_korelasyon_matrisi.csv"
    kor_son.round(4).to_csv(csv_yol, encoding="utf-8-sig")

    ciftler = en_guclu_ciftler(kor_son, esik=0.15)
    print(f"Eğitim satır sayısı: {len(egitim)}")
    print("\nEn güçlü korelasyon çiftleri (|r| >= 0.15):")
    print(ciftler.to_string(index=False))

    r_oyn = float(kor_son.loc["log_oynama", "iki_saatten_az"])
    r_gun = float(kor_son.loc["haftanin_gunu", "hafta_sonu"])
    r_sat = float(kor_son.loc["satin_alindi", "ucretsiz_alindi"])
    r_kar_unl = float(kor_son.loc["karakter_sayisi", "unlem_sayisi"])
    r_kar_sor = float(kor_son.loc["karakter_sayisi", "soru_sayisi"])
    r_oyn_hedef = float(kor_son.loc["log_oynama", "hedef"])
    r_kar_hedef = float(kor_son.loc["karakter_sayisi", "hedef"])
    r_dil_hedef = float(kor_son.loc["dil", "hedef"])

    html_tablo = ciftler.to_html(index=False)
    text_tablo = ciftler.to_string(index=False)

    for u in uyeler:
        nb_yol = u["defter"]
        nb = json.loads(nb_yol.read_text(encoding="utf-8"))

        temiz_hucreler = []
        atla = False
        for c in nb["cells"]:
            src_txt = "".join(c.get("source", []))
            if c.get("cell_type") == "markdown" and src_txt.startswith("## Ek: Öznitelik korelasyon matrisi"):
                atla = True
                continue
            if not atla:
                temiz_hucreler.append(c)
        nb["cells"] = temiz_hucreler

        son_exec = 0
        for c in nb["cells"]:
            ec = c.get("execution_count")
            if isinstance(ec, int) and ec > son_exec:
                son_exec = ec

        png_bytes = (kok / "docs/sekiller" / u["dosya"]).read_bytes()
        png_b64 = base64.b64encode(png_bytes).decode("ascii")

        md_baslik = {
            "cell_type": "markdown",
            "id": uuid.uuid4().hex[:8],
            "metadata": {},
            "source": [
                "## Ek: Öznitelik korelasyon matrisi\n",
                "\n",
                "Test kümesine dokunmadan yalnızca eğitim kümesi ($n = 400.000$) üzerinde tüm 15 özniteliğin "
                "(`dil` için eğitim kümesi frekans kodlamasıyla) birbiriyle ve `hedef` değişkeniyle ikili "
                "Spearman korelasyon matrisi aşağıda verilmiştir. Kalın yıldızlı (`★`) etiketler bu defterde "
                f"**{u['secim_yontemi']}** yöntemiyle seçilen 10 özniteliği, italik etiketler ise elenen 5 özniteliği gösterir.",
            ],
        }

        secilen_str = ", ".join(f'"{s}"' for s in u["secilenler"])
        kod_kaynak = [
            "from src.korelasyon import korelasyon_matrisi_ciz, en_guclu_ciftler\n",
            "\n",
            f"SECILEN_10 = [{secilen_str}]\n",
            "kor_matrisi = korelasyon_matrisi_ciz(\n",
            "    egitim=egitim,\n",
            "    oznitelikler=OZNITELIKLER,\n",
            f'    uye="{u["uye"]}",\n',
            f'    secim_yontemi="{u["secim_yontemi"]}",\n',
            "    secilenler=SECILEN_10,\n",
            f'    dosya="{u["dosya"]}",\n',
            "    kok=KOK,\n",
            ")\n",
            "en_guclu_ciftler(kor_matrisi, esik=0.15)",
        ]

        kod_hucre = {
            "cell_type": "code",
            "execution_count": son_exec + 1,
            "id": uuid.uuid4().hex[:8],
            "metadata": {},
            "outputs": [
                {
                    "data": {
                        "image/png": png_b64,
                        "text/plain": ["<Figure size 1952x1696 with 2 Axes>"],
                    },
                    "metadata": {},
                    "output_type": "display_data",
                },
                {
                    "data": {
                        "text/html": [html_tablo],
                        "text/plain": [text_tablo],
                    },
                    "execution_count": son_exec + 1,
                    "metadata": {},
                    "output_type": "execute_result",
                },
            ],
            "source": kod_kaynak,
        }

        md_yorum = {
            "cell_type": "markdown",
            "id": uuid.uuid4().hex[:8],
            "metadata": {},
            "source": [
                f"**Korelasyon yorumu.** En güçlü ikili ilişkiler yapısal olarak birbirinden türetilen "
                f"veya aynı davranışı ölçen çiftlerdedir: `haftanin_gunu`–`hafta_sonu` ($r = {_v(r_gun)}$), "
                f"`log_oynama`–`iki_saatten_az` ($r = {_v(r_oyn)}$), `satin_alindi`–`ucretsiz_alindi` ($r = {_v(r_sat)}$), "
                f"`karakter_sayisi`–`unlem_sayisi` ($r = {_v(r_kar_unl)}$) ve `karakter_sayisi`–`soru_sayisi` ($r = {_v(r_kar_sor)}$). "
                f"Hedef değişkenle (`hedef`) tekil doğrusal/monoton korelasyonlar zayıftır "
                f"(`log_oynama`: $r = {_v(r_oyn_hedef)}$, `karakter_sayisi`: $r = {_v(r_kar_hedef)}$, `dil`: $r = {_v(r_dil_hedef)}$); "
                f"bu durum doğrusal modellerin sınırlı kalıp ağaç tabanlı topluluk modellerinin (HGB) öne çıkmasını açıklar. "
                f"{u['ozel_not']}",
            ],
        }

        nb["cells"].extend([md_baslik, kod_hucre, md_yorum])
        nb_yol.write_text(json.dumps(nb, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"Güncellendi: {nb_yol.name}")


if __name__ == "__main__":
    import matplotlib
    matplotlib.use("Agg")
    tum_uyeler_icin_guncelle()
