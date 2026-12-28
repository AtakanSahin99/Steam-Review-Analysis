"""Loss, doğruluk/F1 ve ROC grafikleri (HeadsDEV, FET445).

Üç üyenin model defterindeki "Ek" bölümü bu dosyayı kullanır; böylece grafikler aynı kurallarla çizilir.
Yalnızca eğitim verisi ve ortak 5 kat kullanılır, test satırlarına dokunulmaz.
Hesap uzun sürdüğü için sonuç sonuclar/egriler.json dosyasında saklanır. Baştan hesaplamak için
grafik_ciz(..., yeniden=True) yazılır.
"""

import json

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, roc_auc_score, roc_curve

TOHUM = 42
SATIR = [10_000, 25_000, 50_000, 100_000, 200_000]   # son nokta, eğitim katının tamamıdır (320 bin satır)
FPR = np.linspace(0, 1, 201)


def agirlikli_loss(y, p, oran):
    """Sınıf ağırlıklı log-loss. Hiçbir bilgi taşımayan tahminin (0,5) değeri ln 2 = 0,693 olur."""
    p = np.clip(p, 1e-7, 1 - 1e-7)
    return float(np.average(-np.where(y == 1, np.log(p), np.log(1 - p)), weights=np.where(y == 1, 0.5 / oran, 0.5 / (1 - oran))))


def ozetle(y, katlar, p, ara_loss):
    """Kat dışı tahminlerden 5 kat ortalamalarını ve ROC eğrisini çıkarır."""
    t = (p >= 0.5).astype(int)
    kat = [(a, b) for a, b in katlar.split()]
    ort = lambda f: float(np.mean([f(b) for _, b in kat]))
    x, z, _ = roc_curve(y, p)
    return {
        "satir": [*SATIR, len(kat[0][0])],
        "loss": [*map(float, ara_loss), float(np.mean([agirlikli_loss(y[b], p[b], y[a].mean()) for a, b in kat]))],
        "dogruluk": ort(lambda b: accuracy_score(y[b], t[b])),
        "makro_F1": ort(lambda b: f1_score(y[b], t[b], average="macro", zero_division=0)),
        "F1_onermiyorum": ort(lambda b: f1_score(y[b], t[b], zero_division=0)),
        "kesinlik": ort(lambda b: precision_score(y[b], t[b], zero_division=0)),
        "duyarlilik": ort(lambda b: recall_score(y[b], t[b])),
        "ROC_AUC": ort(lambda b: roc_auc_score(y[b], p[b])),
        "roc_tpr": np.interp(FPR, x, z).round(5).tolist(),
    }


def model_egrisi(ad, model, X, y, katlar):
    """Modeli her katta artan satır sayılarıyla eğitir ve doğrulama katında ölçer."""
    p, ara = np.zeros(len(y)), np.zeros((5, len(SATIR)))
    for k, (a, b) in enumerate(katlar.split()):
        sira = np.random.default_rng(TOHUM + k).permutation(a)
        # k-NN'in tahmini yavaş olduğu için ara noktalarda doğrulama katından 20 bin satır kullanılır
        d = np.random.default_rng(TOHUM).choice(b, 20_000, replace=False) if ad == "k-NN" else b
        for j, n in enumerate(SATIR):
            i = np.sort(sira[:n])
            ara[k, j] = agirlikli_loss(y[d], model.fit(X.iloc[i], y[i]).predict_proba(X.iloc[d])[:, 1], y[a].mean())
        p[b] = model.fit(X.iloc[a], y[a]).predict_proba(X.iloc[b])[:, 1]
    return ozetle(y, katlar, p, ara.mean(0))


def grafik_ciz(uye, modeller, X, y, katlar, kok, dosya=None, yeniden=False):
    """Loss, doğruluk/F1 ve ROC grafiklerini yan yana çizer; özet tabloyu döndürür.

    modeller: {kısa ad: ayarları verilmiş Pipeline}. Sıra: HGB, üyenin iki modeli, LR.
    """
    yol = kok / "sonuclar/egriler.json"
    kayit = json.loads(yol.read_text(encoding="utf-8")) if yol.exists() else {}
    for ad, model in modeller.items():
        if yeniden or ad not in kayit:
            kayit[ad] = model_egrisi(ad, model, X, y, katlar)
            yol.write_text(json.dumps(kayit, ensure_ascii=False), encoding="utf-8")

    v = lambda s, n=3: f"{s:.{n}f}".replace(".", ",")
    bicim = dict(zip(modeller, [("#2a78d6", 2.4, "-", "o"), ("#c2500a", 2, "-", "s"), ("#1b8a63", 2, "-", "^"), ("#7b8591", 1.8, "--", "D")]))
    T = pd.DataFrame({ad: {k: kayit[ad][k] for k in ("dogruluk", "makro_F1", "F1_onermiyorum", "kesinlik", "duyarlilik", "ROC_AUC")} | {"loss": kayit[ad]["loss"][-1]} for ad in modeller}).T
    T.loc["Kukla"] = {"dogruluk": 1 - y.mean(), "makro_F1": f1_score(y, np.zeros_like(y), average="macro"), "ROC_AUC": 0.5}
    T.loc["Kukla", ["F1_onermiyorum", "kesinlik", "duyarlilik"]] = 0

    with plt.rc_context({"font.size": 10.5, "axes.spines.top": False, "axes.spines.right": False, "font.family": ["Segoe UI", "DejaVu Sans"], "axes.axisbelow": True}):
        fig, (a, b, c) = plt.subplots(1, 3, figsize=(15, 4.9), facecolor="white", gridspec_kw={"width_ratios": [1.1, 1.15, 1]})
        for ad, (renk, kalinlik, cizgi, isaret) in bicim.items():
            e = kayit[ad]
            sigmaz = min(e["loss"]) > 0.80
            a.plot([] if sigmaz else np.array(e["satir"]) / 1000, [] if sigmaz else e["loss"], color=renk, lw=kalinlik, ls=cizgi, marker=isaret, ms=5,
                   label=f"{ad}: {v(e['loss'][-1])}" + (" (ölçek dışında)" if sigmaz else ""))
            c.plot(FPR, e["roc_tpr"], color=renk, lw=kalinlik, ls=cizgi, label=f"{ad}: {v(e['ROC_AUC'])}")
        a.axhline(np.log(2), color="#1b2430", lw=1, ls=":")
        a.text(322, np.log(2) + 0.003, "bilgi taşımayan tahmin: 0,693", ha="right", fontsize=9.5)
        a.set(ylim=(0.57, 0.80), xlabel="Eğitim satırı (bin)", xticks=[10, 50, 100, 200, 320])
        a.set_title("Loss (düşük olan iyi)", loc="left", fontsize=12)
        a.legend(frameon=False, title="320 bin satırla", loc="upper right")
        k = np.arange(len(T))
        for kayma, sutun, renk, ad in ((-0.2, "dogruluk", "#5b6b7d", "Doğruluk"), (0.2, "F1_onermiyorum", "#2a78d6", "F1 (önermiyorum)")):
            b.bar(k + kayma, T[sutun], 0.37, color=renk, label=ad)
            for i, s in enumerate(T[sutun]):
                b.text(i + kayma, s + 0.012, v(s, 2), ha="center", fontsize=9.5)
        b.set_xticks(k, [ad.replace(" ", "\n") for ad in T.index])
        b.set_ylim(0, 1.08)
        b.set_title("Doğruluk ve F1 (yüksek olan iyi)", loc="left", fontsize=12)
        b.legend(frameon=False, loc="upper left", ncol=2)
        c.plot([0, 1], [0, 1], color="#b9c1ca", lw=1, label="Rastgele: 0,500")
        c.set(xlim=(0, 1), ylim=(0, 1.01), xlabel="Yanlış alarm oranı", ylabel="Duyarlılık")
        c.set_title("ROC eğrisi", loc="left", fontsize=12)
        c.legend(frameon=False, title="AUC", loc="lower right")
        for ax in (a, b, c):
            ax.grid(color="#e8ebef", lw=0.7, axis="y" if ax is b else "both")
        fig.suptitle(f"{uye}: model karşılaştırması (5 katlı doğrulama)", x=0.01, ha="left", fontsize=14, fontweight="bold")
        fig.tight_layout()
        if dosya:
            fig.savefig(kok / "docs/sekiller" / dosya, dpi=160)
        plt.show()
    T.columns = ["Doğruluk", "Makro F1", "F1 (önermiyorum)", "Kesinlik", "Duyarlılık", "ROC-AUC", "Loss"]
    return T.astype(float).round(3)


def tum_roc_ciz(kok, dosya=None):
    """Sekiz modelin ROC eğrisini tek grafikte çizer (kayıtlı sonuçlardan)."""
    kayit = json.loads((kok / "sonuclar/egriler.json").read_text(encoding="utf-8"))
    ozel = {"HGB": ("#2a78d6", 2.6, "-"), "LR": ("#c2500a", 2, "--"), "Naive Bayes": ("#1b2430", 1.6, ":")}
    with plt.rc_context({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False, "font.family": ["Segoe UI", "DejaVu Sans"], "axes.axisbelow": True}):
        fig, ax = plt.subplots(figsize=(8, 6.2), facecolor="white")
        for ad, e in sorted(kayit.items(), key=lambda o: -o[1]["ROC_AUC"]):
            renk, kalinlik, cizgi = ozel.get(ad, ("#8a94a0", 1.1, "-"))
            ax.plot(FPR, e["roc_tpr"], color=renk, lw=kalinlik, ls=cizgi, zorder=3 if ad in ozel else 2, label=f"{ad}: {e['ROC_AUC']:.3f}".replace(".", ","))
        ax.plot([0, 1], [0, 1], color="#b9c1ca", lw=1, label="Rastgele: 0,500")
        ax.set(xlim=(0, 1), ylim=(0, 1.01), xlabel="Yanlış alarm oranı", ylabel="Yakalanan olumsuzların oranı (duyarlılık)")
        ax.set_title("ROC eğrileri: çapraz doğrulama, 400 bin eğitim satırı", loc="left", fontsize=12)
        ax.legend(frameon=False, title="AUC (5 kat ortalaması)", loc="lower right")
        ax.grid(color="#e8ebef", lw=0.7)
        fig.tight_layout()
        if dosya:
            fig.savefig(kok / "docs/sekiller" / dosya, dpi=170)
        plt.show()
