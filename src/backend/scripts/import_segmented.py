"""Importe `data/clients_segmented.csv` (export notebook section 12) vers SQLite churn."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.core.config import settings
from app.core.ml_paths import resolve_ml_path
from app.db_churn import init_db, insert_scores_batch
from app.io.notebook_segmented import segmented_csv_to_score_rows


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Charge l'export notebook vers la table scores (source des agents)."
    )
    parser.add_argument(
        "--csv",
        type=Path,
        default=None,
        help="Chemin vers clients_segmented.csv (défaut: NOTEBOOK_SEGMENTED_CSV)",
    )
    parser.add_argument(
        "--computed-at",
        type=str,
        default=None,
        help="Horodatage ISO unique pour ce batch (défaut: maintenant UTC)",
    )
    args = parser.parse_args()

    path = args.csv or resolve_ml_path(settings.NOTEBOOK_SEGMENTED_CSV)
    init_db()
    rows = segmented_csv_to_score_rows(path, computed_at=args.computed_at)
    insert_scores_batch(rows)
    print(f"Import notebook OK: {len(rows)} lignes depuis {path}")
    print(f"  computed_at={rows[0]['computed_at']}")


if __name__ == "__main__":
    main()
