"""
Scores métier normalisés (0–1) pour ancrage interprétable sans label churn.
Les seuils sont indicatifs : à calibrer sur données réelles.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def _norm_inverse_linear(x: np.ndarray, low: float, high: float) -> np.ndarray:
    """Plus x est grand dans [low, high], plus le score monte (risque)."""
    t = (x - low) / (high - low + 1e-9)
    return np.clip(t, 0.0, 1.0)


def _norm_low_is_risk(x: np.ndarray, low: float, high: float) -> np.ndarray:
    """Plus x est petit, plus le risque (ex. ratio de remboursement)."""
    t = (high - x) / (high - low + 1e-9)
    return np.clip(t, 0.0, 1.0)


def compute_rule_score(df: pd.DataFrame) -> pd.Series:
    """
    Combine plusieurs signaux en score 0–1 (moyenne pondérée de sous-scores).
    """
    reimburse_ratio = df["AVG_REIMBURSE_RATIO"].to_numpy(dtype=float)
    outstanding = df["TOTAL_OUTSTANDING_AMOUNT"].to_numpy(dtype=float)
    outstanding_fee = df["TOTAL_OUTSTANDING_FEE"].to_numpy(dtype=float)
    nb_sos = df["NB_SOS"].to_numpy(dtype=float)
    days_since = df["AVG_DAYS_SINCE_CREDIT"].to_numpy(dtype=float)
    avg_fee = df["AVG_CREDIT_FEE"].to_numpy(dtype=float)

    s_ratio = _norm_low_is_risk(reimburse_ratio, low=0.15, high=0.85)
    s_out = _norm_inverse_linear(outstanding, low=np.percentile(outstanding, 10), high=np.percentile(outstanding, 90))
    s_fee_out = _norm_inverse_linear(
        outstanding_fee, low=np.percentile(outstanding_fee, 10), high=np.percentile(outstanding_fee, 90)
    )
    s_sos = _norm_inverse_linear(nb_sos, low=0.0, high=max(5.0, float(np.percentile(nb_sos, 95))))
    s_days = _norm_inverse_linear(days_since, low=0.0, high=max(60.0, float(np.percentile(days_since, 90))))
    s_credit_fee = _norm_inverse_linear(avg_fee, low=np.percentile(avg_fee, 10), high=np.percentile(avg_fee, 90))

    weights = np.array([0.28, 0.22, 0.12, 0.15, 0.13, 0.10])
    parts = np.vstack([s_ratio, s_out, s_fee_out, s_sos, s_days, s_credit_fee])
    score = (parts.T * weights).sum(axis=1)
    return pd.Series(np.clip(score, 0.0, 1.0), index=df.index)


def rule_hits(df: pd.DataFrame, row_index: int = 0) -> list[dict]:
    """Résumé pour explainability : quelles règles sont actives (bool + contribution).

    `row_index` : ligne du client dans `df` (le batch complet sert aux médianes / percentiles).
    """
    hits: list[dict] = []
    r = compute_rule_score(df)
    hits.append({"rule": "composite_rule_score", "value": float(r.iloc[row_index])})
    row = df.iloc[row_index]
    if float(row["AVG_REIMBURSE_RATIO"]) < 0.35:
        hits.append({"rule": "low_reimburse_ratio", "detail": "AVG_REIMBURSE_RATIO sous seuil"})
    if float(row["TOTAL_OUTSTANDING_AMOUNT"]) > float(df["TOTAL_OUTSTANDING_AMOUNT"].median()) * 1.5:
        hits.append({"rule": "high_outstanding", "detail": "encours supérieur à la médiane +50%"})
    if float(row["NB_SOS"]) >= 2:
        hits.append({"rule": "frequent_sos", "detail": "NB_SOS élevé"})
    return hits
