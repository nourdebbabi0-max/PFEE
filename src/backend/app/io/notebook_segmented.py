"""
Charge `data/clients_segmented.csv` produit par le notebook (section 12)
et le convertit en lignes compatibles `insert_scores_batch` / agents LangGraph.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd

REQUIRED_SEGMENTED_COLUMNS = frozenset(
    {
        "msisdn",
        "STATE",
        "cluster_id",
        "cluster_name",
        "risk_level",
        "risk_label",
        "risk_tier",
        "final_risk_score",
        "risk_score_raw",
        "is_anomaly",
        "anomaly_score",
        "top_drivers",
    }
)

FEATURE_COLUMNS_SEGMENTED: list[str] = [
    "AVG_CREDIT_AMOUNT",
    "AVG_REIMBURSE_RATIO",
    "AVG_DAYS_SINCE_CREDIT",
    "TOTAL_OUTSTANDING_AMOUNT",
    "NB_SOS",
    "debt_to_credit",
    "credit_intensity",
    "tenure_days",
    "has_debt",
    "uses_sos",
    "never_repaid",
    "full_repayer",
    "is_dormant_like",
]

VALID_TIERS = frozenset({"low", "medium", "high"})


def _parse_bool(v: Any) -> bool:
    if isinstance(v, bool):
        return v
    if isinstance(v, str):
        return v.strip().lower() in ("true", "1", "yes")
    return bool(v)


def _parse_top_drivers(raw: Any) -> list[dict[str, Any]]:
    if raw is None:
        return []
    if isinstance(raw, list):
        return raw
    if isinstance(raw, str):
        s = raw.strip()
        if not s:
            return []
        return json.loads(s)
    try:
        if pd.isna(raw):
            return []
    except TypeError:
        pass
    raise TypeError(f"top_drivers inattendu: {type(raw)}")


def segmented_csv_to_score_rows(
    path: str | Path,
    computed_at: str | None = None,
) -> list[dict[str, Any]]:
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Export notebook introuvable: {path}")

    df = pd.read_csv(path, dtype={"msisdn": str})
    missing = REQUIRED_SEGMENTED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Colonnes manquantes dans l'export notebook: {sorted(missing)}")

    ts = computed_at or datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    rows: list[dict[str, Any]] = []

    for _, row in df.iterrows():
        tier = str(row["risk_tier"]).strip().lower()
        if tier not in VALID_TIERS:
            raise ValueError(f"risk_tier invalide pour msisdn={row['msisdn']!r}: {tier!r}")

        top_drivers = _parse_top_drivers(row["top_drivers"])
        cid = row["cluster_id"]
        feats: dict[str, float] = {}
        for k in FEATURE_COLUMNS_SEGMENTED:
            if k not in df.columns:
                continue
            val = row[k]
            if pd.isna(val):
                continue
            feats[k] = float(val)

        notebook_extras = {
            "cluster_name": str(row["cluster_name"]),
            "risk_label": str(row["risk_label"]),
            "risk_level": int(row["risk_level"]),
            "lifecycle_state": str(row["STATE"]),
            "risk_score_raw": float(row["risk_score_raw"]),
        }
        ascore = row["anomaly_score"]
        rows.append(
            {
                "msisdn": str(row["msisdn"]).strip(),
                "final_risk_score": float(row["final_risk_score"]),
                "risk_tier": tier,
                "cluster_id": int(cid) if not pd.isna(cid) else None,
                "is_anomaly": _parse_bool(row["is_anomaly"]),
                "score_rules": None,
                "score_cluster": None,
                "score_anomaly": float(ascore) if not pd.isna(ascore) else None,
                "top_drivers": top_drivers,
                "rule_hits": [],
                "features": feats,
                "computed_at": ts,
                "notebook_extras": notebook_extras,
            }
        )

    return rows
