"""Ortak değerlendirme ölçütleri ve raporlama yardımcıları (HeadsDEV — FET445).

Tüm ekip üyelerinin modelleme ve karşılaştırma defterlerinde aynı ölçütleri,
aynı karar eşiğini (0,5) ve aynı özet tablo şemasını kullanması için hazırlanmıştır.
Hazırlayan: Atakan Şahin (23040101062).
"""

from __future__ import annotations

from typing import Any, Mapping

import numpy as np
import pandas as pd
from sklearn.metrics import (
    average_precision_score,
    balanced_accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)

TOHUM: int = 42
ESIK: float = 0.5
BIRINCIL_OLCUT: str = "AP"

OLCUTLER: dict[str, str] = {
    "AP": "average_precision",
    "makro_F1": "f1_macro",
    "dengeli_dogruluk": "balanced_accuracy",
    "ROC_AUC": "roc_auc",
}


def olcutleri_hesapla(
    y_true: np.ndarray | pd.Series,
    y_proba: np.ndarray | pd.Series,
    esik: float = ESIK,
) -> dict[str, float]:
    """Olasılık tahminlerinden projenin 4 ortak değerlendirme ölçütünü hesaplar.

    Parameters
    ----------
    y_true : array-like
        Gerçek sınıf etiketleri (1 = önermiyorum, 0 = öneriyorum).
    y_proba : array-like
        Pozitif sınıf (1 = önermiyorum) olasılık tahminleri.
    esik : float, default=0.5
        İkili sınıf karar eşiği.

    Returns
    -------
    dict[str, float]
        ``AP``, ``makro_F1``, ``dengeli_dogruluk`` ve ``ROC_AUC`` skorları.
    """
    y_true_arr = np.asarray(y_true, dtype=int)
    y_proba_arr = np.asarray(y_proba, dtype=float)
    y_pred = (y_proba_arr >= esik).astype(int)

    return {
        "AP": float(average_precision_score(y_true_arr, y_proba_arr)),
        "makro_F1": float(f1_score(y_true_arr, y_pred, average="macro", zero_division=0)),
        "dengeli_dogruluk": float(balanced_accuracy_score(y_true_arr, y_pred)),
        "ROC_AUC": float(roc_auc_score(y_true_arr, y_proba_arr)),
    }


def cd_ozet_satiri(
    model_adi: str,
    en_iyi_satir: Mapping[str, Any] | pd.Series,
    oznitelik_sayisi: int,
    olcutler: Mapping[str, str] = OLCUTLER,
) -> dict[str, Any]:
    """GridSearchCV sonucunun en iyi satırını ortak CSV/tablo şemasına dönüştürür."""
    satir: dict[str, Any] = {
        "model": model_adi,
        "öznitelik sayısı": int(oznitelik_sayisi),
    }
    for olcut in olcutler:
        satir[olcut] = float(en_iyi_satir[f"mean_test_{olcut}"])
        satir[f"{olcut}_ss"] = float(en_iyi_satir[f"std_test_{olcut}"])

    egitim_ap = float(en_iyi_satir["mean_train_AP"])
    satir["egitim_AP"] = egitim_ap
    satir["fark_AP"] = egitim_ap - satir["AP"]
    satir["sure_sn"] = float(en_iyi_satir["mean_fit_time"])
    satir["ayar"] = str(en_iyi_satir["params"])
    return satir


def hedef_kontrol(
    secilen_ap: float,
    kukla_ap: float,
    secilen_makro_f1: float,
    kukla_makro_f1: float,
) -> dict[str, float | bool]:
    """Kılavuzdaki başarı hedeflerini (AP >= 2x kukla, makro F1 >= kukla + 0,10) kontrol eder."""
    ap_kati = float(secilen_ap / kukla_ap) if kukla_ap > 0 else float("nan")
    makro_f1_farki = float(secilen_makro_f1 - kukla_makro_f1)
    ap_hedef_saglandi = bool(ap_kati >= 2.0)
    f1_hedef_saglandi = bool(makro_f1_farki >= 0.10)
    return {
        "ap_kati": ap_kati,
        "makro_f1_farki": makro_f1_farki,
        "ap_hedef_saglandi": ap_hedef_saglandi,
        "f1_hedef_saglandi": f1_hedef_saglandi,
        "tum_hedefler_saglandi": ap_hedef_saglandi and f1_hedef_saglandi,
    }


def tablo_bicimlendir(
    tablo: pd.DataFrame,
    secilen_model: str | None = None,
    olcutler: Mapping[str, str] = OLCUTLER,
) -> pd.DataFrame:
    """Çapraz doğrulama özet tablosunu raporlama biçimine (virgüllü, ort ± ss) çevirir."""
    gor = pd.DataFrame(index=tablo.index)
    gor["Öznitelik"] = tablo["öznitelik sayısı"]
    for olcut in olcutler:
        gor[f"{olcut} (ÇD)"] = [
            f"{ort:.3f} ± {ss:.3f}".replace(".", ",")
            for ort, ss in zip(tablo[olcut], tablo[f"{olcut}_ss"])
        ]
    gor["Eğitim AP"] = tablo["egitim_AP"].map("{:.3f}".format).str.replace(".", ",", regex=False)
    gor["Eğitim süresi (sn/kat)"] = (
        tablo["sure_sn"].map("{:.1f}".format).str.replace(".", ",", regex=False)
    )
    if secilen_model is not None:
        gor["Test AP"] = [
            "final testinde" if ad == secilen_model else "–" for ad in gor.index
        ]
    return gor


def karisiklik_matrisi_ozeti(
    y_true: np.ndarray | pd.Series,
    y_proba: np.ndarray | pd.Series,
    esik: float = ESIK,
) -> dict[str, int | float]:
    """Karışıklık matrisi sayılarını (TN, FP, FN, TP) ve pozitif sınıf kesinlik/duyarlılığını döndürür."""
    y_true_arr = np.asarray(y_true, dtype=int)
    y_pred = (np.asarray(y_proba, dtype=float) >= esik).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_true_arr, y_pred, labels=[0, 1]).ravel()
    return {
        "TN": int(tn),
        "FP": int(fp),
        "FN": int(fn),
        "TP": int(tp),
        "kesinlik": float(precision_score(y_true_arr, y_pred, zero_division=0)),
        "duyarlilik": float(recall_score(y_true_arr, y_pred, zero_division=0)),
    }


def dil_bazli_olcutler(
    df: pd.DataFrame,
    y_proba: np.ndarray | pd.Series,
    dil_sutunu: str = "dil",
    hedef_sutunu: str = "hedef",
    esik: float = ESIK,
    min_ornek: int = 100,
) -> pd.DataFrame:
    """Her inceleme dili için ortak değerlendirme ölçütlerini hesaplar."""
    calisma = pd.DataFrame(
        {
            "dil": df[dil_sutunu].to_numpy(),
            "hedef": np.asarray(df[hedef_sutunu], dtype=int),
            "olasilik": np.asarray(y_proba, dtype=float),
        }
    )

    satirlar: list[dict[str, Any]] = []
    for dil, grup in calisma.groupby("dil", observed=True):
        n = len(grup)
        if n < min_ornek or grup["hedef"].nunique() < 2:
            continue
        skorlar = olcutleri_hesapla(grup["hedef"], grup["olasilik"], esik=esik)
        satirlar.append(
            {
                "dil": dil,
                "ornek_sayisi": n,
                "onerilmeme_orani": float(grup["hedef"].mean()),
                **skorlar,
            }
        )

    if not satirlar:
        return pd.DataFrame(
            columns=["dil", "ornek_sayisi", "onerilmeme_orani", *OLCUTLER.keys()]
        )
    return (
        pd.DataFrame(satirlar)
        .sort_values("ornek_sayisi", ascending=False)
        .reset_index(drop=True)
    )
