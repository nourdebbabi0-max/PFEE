from __future__ import annotations

from pathlib import Path

import pytest

from app.io.notebook_segmented import segmented_csv_to_score_rows

ROOT = Path(__file__).resolve().parents[1]
CSV = ROOT / "data" / "clients_segmented.csv"


@pytest.mark.skipif(not CSV.exists(), reason="clients_segmented.csv absent (lancer le notebook section 12)")
def test_segmented_csv_loads_and_matches_agent_contract():
    rows = segmented_csv_to_score_rows(CSV, computed_at="2026-04-26T12:00:00+00:00")
    assert len(rows) >= 1
    r0 = rows[0]
    assert r0["msisdn"]
    assert r0["risk_tier"] in {"low", "medium", "high"}
    assert "top_drivers" in r0 and isinstance(r0["top_drivers"], list)
    assert r0["notebook_extras"]["cluster_name"]
    assert r0["notebook_extras"]["lifecycle_state"]
    assert "AVG_REIMBURSE_RATIO" in r0["features"] or "TOTAL_OUTSTANDING_AMOUNT" in r0["features"]
