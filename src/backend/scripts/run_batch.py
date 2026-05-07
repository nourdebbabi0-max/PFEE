"""Pipeline ML embarqué (règles + KMeans + IF) → SQLite churn.

Chaîne officielle notebook → agents : préférer `import_segmented.py` après section 12 du notebook.
"""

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
from app.ml.pipeline import load_artifacts, load_dataframe, run_batch, save_artifacts


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, default=None)
    parser.add_argument("--artifacts", type=Path, default=Path("data/artifacts.joblib"))
    parser.add_argument("--fit", action="store_true", help="Ré-entraîner KMeans/IF et sauver artifacts")
    args = parser.parse_args()

    data_path = args.data or resolve_ml_path(settings.DATA_CSV_PATH)
    init_db()

    df = load_dataframe(data_path)
    if args.fit or not args.artifacts.exists():
        rows, art = run_batch(df)
        save_artifacts(art, args.artifacts)
    else:
        art = load_artifacts(args.artifacts)
        rows, _ = run_batch(df, artifacts=art)

    insert_scores_batch(rows)
    print(f"Scores insérés: {len(rows)} (computed_at={rows[0]['computed_at']})")


if __name__ == "__main__":
    main()
