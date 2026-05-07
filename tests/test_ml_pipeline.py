from __future__ import annotations

import numpy as np
import pandas as pd

from app.ml import FEATURE_COLUMNS, ID_COLUMN
from app.ml.pipeline import fit_artifacts, run_batch


def _tiny_df(n: int = 80, seed: int = 0) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    return pd.DataFrame(
        {
            ID_COLUMN: [f"216{i:07d}" for i in range(n)],
            "AVG_CREDIT_AMOUNT": rng.lognormal(6, 0.3, n),
            "AVG_CREDIT_FEE": rng.lognormal(3, 0.3, n),
            "AVG_REIMBURSED_AMOUNT": rng.lognormal(5.5, 0.3, n),
            "AVG_FEE_REIMBURSED": rng.lognormal(2.5, 0.3, n),
            "AVG_REIMBURSE_RATIO": rng.uniform(0.1, 0.95, n),
            "AVG_DAYS_SINCE_CREDIT": rng.integers(1, 120, n),
            "TOTAL_OUTSTANDING_AMOUNT": rng.lognormal(5, 0.4, n),
            "TOTAL_OUTSTANDING_FEE": rng.lognormal(2, 0.4, n),
            "NB_SOS": rng.poisson(0.5, n),
        }
    )[[ID_COLUMN] + FEATURE_COLUMNS]


def test_run_batch_shapes_and_tiers():
    df = _tiny_df()
    art = fit_artifacts(df, n_clusters=3, random_state=42)
    rows, art2 = run_batch(df, artifacts=art, computed_at="2026-01-01T00:00:00+00:00")
    assert len(rows) == len(df)
    assert art2 is art
    tiers = {r["risk_tier"] for r in rows}
    assert tiers <= {"low", "medium", "high"}
    assert all(0.0 <= r["final_risk_score"] <= 1.0 for r in rows)
    assert all("rule_hits" in r and r["rule_hits"] for r in rows)
