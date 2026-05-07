"""Racine du dépôt PFEE (_pfee_remote) : même logique que le monolithe (zeinebMLfinal).

Le notebook utilise ``ROOT / "merged_dataset_inner.csv"`` et exporte ``ROOT / "data" / "clients_segmented.csv"``.
Les scripts d'import résolvent ``NOTEBOOK_SEGMENTED_CSV`` et ``DATA_CSV_PATH`` relativement à cette racine.
"""

from __future__ import annotations

from pathlib import Path


def pfee_repo_root() -> Path:
    """``.../_pfee_remote`` : ``src/backend/app/core/ml_paths.py`` → 4 parents au-dessus de ``core``."""
    return Path(__file__).resolve().parents[4]


def resolve_ml_path(setting_value: str) -> Path:
    """Chemin absolu pour une valeur de config (relative à la racine PFEE ou déjà absolue)."""
    p = Path(setting_value)
    if p.is_absolute():
        return p
    return pfee_repo_root() / p
