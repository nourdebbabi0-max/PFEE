"""Export CSV des derniers scores présents dans la BDD churn (SQLite)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

import pandas as pd

from app.db_churn import get_connection


def main() -> None:
    with get_connection() as conn:
        df = pd.read_sql_query(
            """
            SELECT s.msisdn, s.final_risk_score, s.risk_tier, s.cluster_id,
                   s.is_anomaly, s.score_rules, s.score_cluster, s.score_anomaly,
                   s.top_drivers, s.features_json, s.computed_at
            FROM scores s
            INNER JOIN (
                SELECT msisdn, MAX(computed_at) AS mx
                FROM scores GROUP BY msisdn
            ) t ON s.msisdn = t.msisdn AND s.computed_at = t.mx
            ORDER BY s.final_risk_score DESC
            """,
            conn,
        )

    if df.empty:
        print(
            "Aucune prédiction en base. Lance d'abord: python scripts/import_segmented.py ou scripts/run_batch.py --fit"
        )
        return

    df["top_feature"] = df["top_drivers"].apply(
        lambda s: (json.loads(s)[0]["feature"] if s and json.loads(s) else None)
    )
    df["is_anomaly"] = df["is_anomaly"].astype(bool)
    for c in ["final_risk_score", "score_rules", "score_cluster", "score_anomaly"]:
        df[c] = df[c].round(4)

    out = BACKEND_ROOT / "data" / "predictions.csv"
    out_high = BACKEND_ROOT / "data" / "predictions_high.csv"
    cols = [
        "msisdn",
        "final_risk_score",
        "risk_tier",
        "cluster_id",
        "is_anomaly",
        "score_rules",
        "score_cluster",
        "score_anomaly",
        "top_feature",
        "computed_at",
    ]
    df[cols].to_csv(out, index=False)
    df[df["risk_tier"] == "high"][cols].to_csv(out_high, index=False)

    print(f"Total clients: {len(df)}")
    print(f"Date batch  : {df['computed_at'].iloc[0]}")
    print("Répartition par tier:")
    print(df["risk_tier"].value_counts().to_string())
    print(f"Anomalies (IsolationForest): {int(df['is_anomaly'].sum())}")
    print()
    print("Top 10 clients à risque:")
    print(
        df.head(10)[
            ["msisdn", "final_risk_score", "risk_tier", "cluster_id", "is_anomaly", "top_feature"]
        ].to_string(index=False)
    )
    print()
    print(f"Export complet : {out}")
    print(f"Export high    : {out_high}")


if __name__ == "__main__":
    main()
