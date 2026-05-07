"""
Pipeline : prétraitement, sélection, KMeans, Isolation Forest, combinaison.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.ensemble import IsolationForest
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler

from app.core.config import settings
from app.ml import FEATURE_COLUMNS, ID_COLUMN
from app.ml.rules import compute_rule_score, rule_hits


def _drop_correlated_features(df: pd.DataFrame, threshold: float = 0.92) -> list[str]:
    corr = df.corr(numeric_only=True).abs()
    upper = corr.where(np.triu(np.ones(corr.shape), k=1).astype(bool))
    drop: set[str] = set()
    for col in upper.columns:
        correlated = upper.index[upper[col] > threshold].tolist()
        for c in correlated:
            if c not in drop:
                drop.add(c)
    kept = [c for c in df.columns if c not in drop]
    return kept if kept else list(df.columns)


def _risk_tier(score: float, low: float = 0.35, high: float = 0.65) -> str:
    if score < low:
        return "low"
    if score < high:
        return "medium"
    return "high"


def _top_drivers_z(
    row: pd.Series, feature_names: list[str], population: pd.DataFrame, k: int = 4
) -> list[dict[str, Any]]:
    drivers: list[dict[str, Any]] = []
    for name in feature_names:
        mu = float(population[name].mean())
        sigma = float(population[name].std()) or 1.0
        z = (float(row[name]) - mu) / sigma
        drivers.append({"feature": name, "z_score": round(z, 3), "value": float(row[name])})
    drivers.sort(key=lambda x: abs(x["z_score"]), reverse=True)
    return drivers[:k]


@dataclass
class TrainArtifacts:
    feature_names: list[str]
    kmeans: KMeans
    isolation_forest: IsolationForest
    imputer: SimpleImputer
    scaler: StandardScaler
    cluster_risk_map: dict[int, float]
    anomaly_threshold: float


def fit_artifacts(df: pd.DataFrame, n_clusters: int = 4, random_state: int = 42) -> TrainArtifacts:
    X_full = df[FEATURE_COLUMNS].copy()
    imputer = SimpleImputer(strategy="median")
    X_imp = pd.DataFrame(imputer.fit_transform(X_full), columns=FEATURE_COLUMNS, index=df.index)

    selected = _drop_correlated_features(X_imp, threshold=0.92)
    if ID_COLUMN in selected:
        selected.remove(ID_COLUMN)
    X = X_imp[selected]

    scaler = StandardScaler()
    Xs = scaler.fit_transform(X)

    kmeans = KMeans(n_clusters=n_clusters, random_state=random_state, n_init=10)
    labels = kmeans.fit_predict(Xs)

    rule_per_cluster: dict[int, list[float]] = {i: [] for i in range(n_clusters)}
    rs = compute_rule_score(df)
    for i, lab in enumerate(labels):
        rule_per_cluster[int(lab)].append(float(rs.iloc[i]))

    cluster_risk_map: dict[int, float] = {}
    means = [(c, float(np.mean(v))) for c, v in rule_per_cluster.items()]
    max_m = max(m for _, m in means) or 1.0
    min_m = min(m for _, m in means)
    for c, m in means:
        cluster_risk_map[c] = float((m - min_m) / (max_m - min_m + 1e-9))

    iforest = IsolationForest(
        n_estimators=200,
        contamination=0.05,
        random_state=random_state,
    )
    iforest.fit(Xs)

    raw = -iforest.score_samples(Xs)
    anomaly_threshold = float(np.percentile(raw, 95))

    return TrainArtifacts(
        feature_names=selected,
        kmeans=kmeans,
        isolation_forest=iforest,
        imputer=imputer,
        scaler=scaler,
        cluster_risk_map=cluster_risk_map,
        anomaly_threshold=anomaly_threshold,
    )


def run_batch(
    df: pd.DataFrame,
    artifacts: TrainArtifacts | None = None,
    weights: tuple[float, float, float] = (0.45, 0.30, 0.25),
    computed_at: str | None = None,
) -> tuple[list[dict[str, Any]], TrainArtifacts]:
    """Retourne les lignes à persister + artefacts (fit si None)."""
    if artifacts is None:
        artifacts = fit_artifacts(df, random_state=settings.RANDOM_STATE)

    ts = computed_at or datetime.now(timezone.utc).replace(microsecond=0).isoformat()

    X_full = df[FEATURE_COLUMNS].copy()
    X_imp = pd.DataFrame(
        artifacts.imputer.transform(X_full),
        columns=FEATURE_COLUMNS,
        index=df.index,
    )
    X = X_imp[artifacts.feature_names]
    Xs = artifacts.scaler.transform(X)

    cluster_ids = artifacts.kmeans.predict(Xs)
    cluster_risk = np.array([artifacts.cluster_risk_map[int(c)] for c in cluster_ids])

    raw_anom = -artifacts.isolation_forest.score_samples(Xs)
    anomaly_norm = np.clip(raw_anom / (artifacts.anomaly_threshold + 1e-9), 0.0, 1.0)
    is_anomaly = raw_anom >= artifacts.anomaly_threshold

    score_rules = compute_rule_score(df).to_numpy(dtype=float)
    w1, w2, w3 = weights
    final = w1 * score_rules + w2 * cluster_risk + w3 * anomaly_norm

    rows: list[dict[str, Any]] = []
    for i in range(len(df)):
        msisdn = str(df[ID_COLUMN].iloc[i])
        tier = _risk_tier(float(final[i]))
        feats = {k: float(df[k].iloc[i]) for k in FEATURE_COLUMNS}
        drivers = _top_drivers_z(df.iloc[i], FEATURE_COLUMNS, df)
        hits = rule_hits(df, row_index=i)
        rows.append(
            {
                "msisdn": msisdn,
                "final_risk_score": float(final[i]),
                "risk_tier": tier,
                "cluster_id": int(cluster_ids[i]),
                "is_anomaly": bool(is_anomaly[i]),
                "score_rules": float(score_rules[i]),
                "score_cluster": float(cluster_risk[i]),
                "score_anomaly": float(anomaly_norm[i]),
                "top_drivers": drivers,
                "rule_hits": hits,
                "features": feats,
                "computed_at": ts,
            }
        )
    return rows, artifacts


def load_dataframe(path: str | Path) -> pd.DataFrame:
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"Dataset introuvable: {p}")
    suffix = p.suffix.lower()
    if suffix in {".xlsx", ".xls"}:
        df = pd.read_excel(p)
    elif suffix == ".parquet":
        df = pd.read_parquet(p)
    else:
        df = pd.read_csv(p)
    if ID_COLUMN in df.columns:
        df[ID_COLUMN] = df[ID_COLUMN].astype(str)
    missing = set(FEATURE_COLUMNS + [ID_COLUMN]) - set(df.columns)
    if missing:
        raise ValueError(f"Colonnes manquantes: {sorted(missing)}")
    return df


def save_artifacts(artifacts: TrainArtifacts, path: str | Path) -> None:
    import joblib

    Path(path).parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "feature_names": artifacts.feature_names,
        "kmeans": artifacts.kmeans,
        "isolation_forest": artifacts.isolation_forest,
        "imputer": artifacts.imputer,
        "scaler": artifacts.scaler,
        "cluster_risk_map": artifacts.cluster_risk_map,
        "anomaly_threshold": artifacts.anomaly_threshold,
    }
    joblib.dump(payload, path)


def load_artifacts(path: str | Path) -> TrainArtifacts:
    import joblib

    payload = joblib.load(path)
    return TrainArtifacts(
        feature_names=payload["feature_names"],
        kmeans=payload["kmeans"],
        isolation_forest=payload["isolation_forest"],
        imputer=payload["imputer"],
        scaler=payload["scaler"],
        cluster_risk_map=payload["cluster_risk_map"],
        anomaly_threshold=payload["anomaly_threshold"],
    )


def export_scores_jsonl(rows: list[dict[str, Any]], path: str | Path) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with Path(path).open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
