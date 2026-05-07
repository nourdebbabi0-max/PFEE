"""Stockage churn / scores / agents — SQLite dédiée (CHURN_DATABASE_URL), indépendante de PostgreSQL métier."""

import json
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import date, datetime
from pathlib import Path
from typing import Any, Generator

from app.core.config import settings


def _db_path() -> Path:
    url = settings.CHURN_DATABASE_URL
    if url.startswith("sqlite:///"):
        raw = url.replace("sqlite:///", "", 1)
        p = Path(raw)
        if not p.is_absolute():
            backend_root = Path(__file__).resolve().parent.parent
            p = backend_root / raw
        return p
    raise ValueError("CHURN_DATABASE_URL doit être au format sqlite:///… pour ce module.")


@contextmanager
def get_connection() -> Generator[sqlite3.Connection, None, None]:
    path = _db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    with get_connection() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS scores (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                msisdn TEXT NOT NULL,
                final_risk_score REAL NOT NULL,
                risk_tier TEXT NOT NULL,
                cluster_id INTEGER,
                is_anomaly INTEGER NOT NULL,
                score_rules REAL,
                score_cluster REAL,
                score_anomaly REAL,
                top_drivers TEXT,
                rule_hits TEXT,
                notebook_extras TEXT,
                features_json TEXT,
                computed_at TEXT NOT NULL,
                UNIQUE(msisdn, computed_at)
            );
            CREATE INDEX IF NOT EXISTS idx_scores_msisdn ON scores(msisdn);
            CREATE INDEX IF NOT EXISTS idx_scores_computed ON scores(computed_at);

            CREATE TABLE IF NOT EXISTS actions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                action_id TEXT NOT NULL UNIQUE,
                msisdn TEXT NOT NULL,
                action_type TEXT NOT NULL,
                status TEXT NOT NULL,
                payload TEXT,
                created_at TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_actions_created ON actions(created_at);

            CREATE TABLE IF NOT EXISTS agent_runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id TEXT NOT NULL UNIQUE,
                msisdn TEXT NOT NULL,
                status TEXT NOT NULL,
                payload TEXT,
                error TEXT,
                started_at TEXT NOT NULL,
                finished_at TEXT
            );
            """
        )
        cols = {row["name"] for row in conn.execute("PRAGMA table_info(scores)").fetchall()}
        if "rule_hits" not in cols:
            conn.execute("ALTER TABLE scores ADD COLUMN rule_hits TEXT")
        if "notebook_extras" not in cols:
            conn.execute("ALTER TABLE scores ADD COLUMN notebook_extras TEXT")


def insert_scores_batch(rows: list[dict[str, Any]]) -> None:
    with get_connection() as conn:
        for r in rows:
            conn.execute(
                """
                INSERT INTO scores (
                    msisdn, final_risk_score, risk_tier, cluster_id, is_anomaly,
                    score_rules, score_cluster, score_anomaly,
                    top_drivers, rule_hits, notebook_extras, features_json, computed_at
                ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)
                ON CONFLICT(msisdn, computed_at) DO UPDATE SET
                    final_risk_score=excluded.final_risk_score,
                    risk_tier=excluded.risk_tier,
                    cluster_id=excluded.cluster_id,
                    is_anomaly=excluded.is_anomaly,
                    score_rules=excluded.score_rules,
                    score_cluster=excluded.score_cluster,
                    score_anomaly=excluded.score_anomaly,
                    top_drivers=excluded.top_drivers,
                    rule_hits=excluded.rule_hits,
                    notebook_extras=excluded.notebook_extras,
                    features_json=excluded.features_json
                """,
                (
                    r["msisdn"],
                    r["final_risk_score"],
                    r["risk_tier"],
                    r["cluster_id"],
                    1 if r["is_anomaly"] else 0,
                    r.get("score_rules"),
                    r.get("score_cluster"),
                    r.get("score_anomaly"),
                    json.dumps(r.get("top_drivers", []), ensure_ascii=False),
                    json.dumps(r.get("rule_hits", []), ensure_ascii=False),
                    (
                        json.dumps(r["notebook_extras"], ensure_ascii=False)
                        if r.get("notebook_extras") is not None
                        else None
                    ),
                    json.dumps(r.get("features", {}), ensure_ascii=False),
                    r["computed_at"],
                ),
            )


def insert_action(
    msisdn: str,
    action_type: str,
    status: str,
    payload: dict[str, Any] | None = None,
) -> str:
    action_id = str(uuid.uuid4())
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO actions (action_id, msisdn, action_type, status, payload, created_at)
            VALUES (?,?,?,?,?,?)
            """,
            (
                action_id,
                msisdn,
                action_type,
                status,
                json.dumps(payload or {}, ensure_ascii=False),
                datetime.utcnow().isoformat() + "Z",
            ),
        )
    return action_id


def insert_agent_run(
    run_id: str,
    msisdn: str,
    status: str,
    payload: dict[str, Any] | None = None,
    error: str | None = None,
) -> None:
    now = datetime.utcnow().isoformat() + "Z"
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO agent_runs (run_id, msisdn, status, payload, error, started_at, finished_at)
            VALUES (?,?,?,?,?,?,?)
            """,
            (run_id, msisdn, status, json.dumps(payload or {}, ensure_ascii=False), error, now, now),
        )


def parse_date(d: str | None) -> date | None:
    if not d:
        return None
    try:
        return date.fromisoformat(d[:10])
    except ValueError:
        return None


def _row_to_score_dict(row: sqlite3.Row) -> dict[str, Any]:
    nb_raw = row["notebook_extras"] if "notebook_extras" in row.keys() else None
    nb: dict[str, Any] = json.loads(nb_raw) if nb_raw else {}
    return {
        "msisdn": row["msisdn"],
        "final_risk_score": row["final_risk_score"],
        "risk_tier": row["risk_tier"],
        "cluster_id": row["cluster_id"],
        "is_anomaly": bool(row["is_anomaly"]),
        "score_rules": row["score_rules"],
        "score_cluster": row["score_cluster"],
        "score_anomaly": row["score_anomaly"],
        "top_drivers": json.loads(row["top_drivers"]) if row["top_drivers"] else [],
        "rule_hits": json.loads(row["rule_hits"]) if row["rule_hits"] else [],
        "features": json.loads(row["features_json"]) if row["features_json"] else {},
        "computed_at": row["computed_at"],
        "cluster_name": nb.get("cluster_name"),
        "risk_label": nb.get("risk_label"),
        "risk_level": nb.get("risk_level"),
        "lifecycle_state": nb.get("lifecycle_state"),
        "risk_score_raw": nb.get("risk_score_raw"),
    }


def fetch_latest_scores_for_day(
    target_date: date | None = None,
    tier: str | None = None,
    risk_label: str | None = None,
    cluster_name: str | None = None,
    limit: int = 100,
    offset: int = 0,
) -> tuple[list[dict[str, Any]], int]:
    with get_connection() as conn:
        if target_date is None:
            row_max = conn.execute("SELECT MAX(computed_at) AS d FROM scores").fetchone()
            if not row_max or not row_max["d"]:
                return [], 0
            day_prefix = row_max["d"][:10]
        else:
            day_prefix = target_date.isoformat()

        tier_filter = ""
        params: list[Any] = [day_prefix + "%"]
        if tier:
            tier_filter = " AND s.risk_tier = ?"
            params.append(tier)

        nb_filters = ""
        if risk_label:
            nb_filters += " AND json_extract(s.notebook_extras, '$.risk_label') = ?"
            params.append(risk_label)
        if cluster_name:
            nb_filters += " AND json_extract(s.notebook_extras, '$.cluster_name') = ?"
            params.append(cluster_name)

        sub = f"""
            SELECT s.* FROM scores s
            INNER JOIN (
                SELECT msisdn, MAX(computed_at) AS mx
                FROM scores
                WHERE computed_at LIKE ?
                GROUP BY msisdn
            ) t ON s.msisdn = t.msisdn AND s.computed_at = t.mx
            WHERE 1=1 {tier_filter}{nb_filters}
        """

        count_row = conn.execute(f"SELECT COUNT(*) AS c FROM ({sub}) x", params).fetchone()
        total = int(count_row["c"]) if count_row else 0

        rows = conn.execute(
            f"{sub} ORDER BY s.final_risk_score DESC LIMIT ? OFFSET ?",
            params + [limit, offset],
        ).fetchall()
        return [_row_to_score_dict(r) for r in rows], total


def fetch_client_latest(msisdn: str) -> dict[str, Any] | None:
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT * FROM scores
            WHERE msisdn = ?
            ORDER BY computed_at DESC
            LIMIT 1
            """,
            (msisdn,),
        ).fetchone()
        if not row:
            return None
        return _row_to_score_dict(row)


def fetch_score_history(msisdn: str, limit: int = 20) -> list[dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT * FROM scores WHERE msisdn = ?
            ORDER BY computed_at DESC
            LIMIT ?
            """,
            (msisdn, limit),
        ).fetchall()
        return [_row_to_score_dict(r) for r in rows]


def fetch_actions_for_msisdn(msisdn: str, limit: int = 50) -> list[dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT action_id, msisdn, action_type, status, payload, created_at
            FROM actions WHERE msisdn = ?
            ORDER BY created_at DESC
            LIMIT ?
            """,
            (msisdn, limit),
        ).fetchall()
        out = []
        for r in rows:
            out.append(
                {
                    "action_id": r["action_id"],
                    "msisdn": r["msisdn"],
                    "action_type": r["action_type"],
                    "status": r["status"],
                    "payload": json.loads(r["payload"]) if r["payload"] else {},
                    "created_at": r["created_at"],
                }
            )
        return out


def metrics_summary(target_date: date | None = None) -> dict[str, Any]:
    with get_connection() as conn:
        if target_date is None:
            row_max = conn.execute("SELECT MAX(computed_at) AS d FROM scores").fetchone()
            day_prefix = row_max["d"][:10] if row_max and row_max["d"] else None
        else:
            day_prefix = target_date.isoformat()

        if not day_prefix:
            return {
                "date": None,
                "at_risk_count": 0,
                "messages_sent": 0,
                "by_tier": {"low": 0, "medium": 0, "high": 0},
                "anomaly_count": 0,
                "total_clients_scored": 0,
                "by_risk_label": {},
                "by_cluster_name": {},
            }

        sub_clients = """
            SELECT s.msisdn, s.risk_tier, s.is_anomaly, s.notebook_extras
            FROM scores s
            INNER JOIN (
                SELECT msisdn, MAX(computed_at) AS mx
                FROM scores
                WHERE computed_at LIKE ?
                GROUP BY msisdn
            ) t ON s.msisdn = t.msisdn AND s.computed_at = t.mx
        """
        params = [day_prefix + "%"]
        rows = conn.execute(sub_clients, params).fetchall()
        by_tier: dict[str, int] = {"low": 0, "medium": 0, "high": 0}
        by_risk_label: dict[str, int] = {}
        by_cluster_name: dict[str, int] = {}
        anomaly_count = 0
        for r in rows:
            rt = r["risk_tier"]
            by_tier[rt] = by_tier.get(rt, 0) + 1
            if r["is_anomaly"]:
                anomaly_count += 1
            raw_nb = r["notebook_extras"] if "notebook_extras" in r.keys() else None
            if raw_nb:
                try:
                    nb = json.loads(raw_nb)
                except json.JSONDecodeError:
                    nb = {}
                rl = nb.get("risk_label")
                if rl:
                    by_risk_label[str(rl)] = by_risk_label.get(str(rl), 0) + 1
                cn = nb.get("cluster_name")
                if cn:
                    by_cluster_name[str(cn)] = by_cluster_name.get(str(cn), 0) + 1

        at_risk = sum(1 for r in rows if r["risk_tier"] in ("medium", "high"))

        msg_row = conn.execute(
            """
            SELECT COUNT(*) AS c FROM actions
            WHERE created_at LIKE ? AND action_type = 'message_sent'
            """,
            (day_prefix + "%",),
        ).fetchone()
        messages_sent = int(msg_row["c"]) if msg_row else 0

        return {
            "date": day_prefix,
            "at_risk_count": at_risk,
            "messages_sent": messages_sent,
            "by_tier": by_tier,
            "anomaly_count": anomaly_count,
            "total_clients_scored": len(rows),
            "by_risk_label": by_risk_label,
            "by_cluster_name": by_cluster_name,
        }
