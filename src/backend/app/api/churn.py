from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query

from app.agents.graph import run_agent_graph
from app.api.churn_deps import verify_churn_api_key
from app.core.config import settings
from app.db_churn import (
    fetch_actions_for_msisdn,
    fetch_client_latest,
    fetch_latest_scores_for_day,
    fetch_score_history,
    insert_action,
    metrics_summary,
    parse_date,
)
from app.schemas.churn_api import (
    ActionCreate,
    ActionCreateResponse,
    ActionItem,
    AgentRunResponse,
    AtRiskResponse,
    ChurnHealthResponse,
    ClientDetailResponse,
    DashboardLinkResponse,
    MetricsSummaryResponse,
    ScoreItem,
)

router = APIRouter(tags=["churn / ML"])


@router.get("", include_in_schema=False)
def churn_api_index():
    p = settings.CHURN_API_PREFIX.rstrip("/")
    return {
        "name": "PFE Churn-like API (montée dans TT Backend)",
        "endpoints": [
            f"{p}/health",
            f"{p}/metrics/summary",
            f"{p}/clients/at-risk",
            f"{p}/clients/{{msisdn}}",
            f"{p}/clients/{{msisdn}}/run-agents",
            f"{p}/actions",
            f"{p}/dashboard/link",
        ],
        "docs": "/docs",
    }


@router.get("/health", response_model=ChurnHealthResponse)
def churn_health():
    return ChurnHealthResponse()


@router.get("/dashboard/link", response_model=DashboardLinkResponse)
def churn_dashboard_link():
    return DashboardLinkResponse(url=settings.CHURN_DASHBOARD_URL)


@router.get("/metrics/summary", response_model=MetricsSummaryResponse)
def churn_metrics_summary(date: str | None = Query(default=None, description="YYYY-MM-DD")):
    d = parse_date(date)
    m = metrics_summary(d)
    return MetricsSummaryResponse(**m)


@router.get("/clients/at-risk", response_model=AtRiskResponse)
def churn_list_at_risk(
    tier: str | None = None,
    risk_label: str | None = Query(default=None, description="Filtre notebook (5 niveaux)"),
    cluster_name: str | None = Query(default=None, description="Filtre segment notebook"),
    date: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=50, ge=1, le=500),
):
    d = parse_date(date)
    offset = (page - 1) * page_size
    rows, total = fetch_latest_scores_for_day(
        target_date=d,
        tier=tier,
        risk_label=risk_label,
        cluster_name=cluster_name,
        limit=page_size,
        offset=offset,
    )
    items = [ScoreItem(**r) for r in rows]
    return AtRiskResponse(items=items, total=total, page=page, page_size=page_size)


@router.get("/clients/{msisdn}", response_model=ClientDetailResponse)
def churn_get_client(msisdn: str):
    latest = fetch_client_latest(msisdn)
    if not latest:
        raise HTTPException(status_code=404, detail="Client introuvable")
    hist = fetch_score_history(msisdn)
    acts = fetch_actions_for_msisdn(msisdn)
    return ClientDetailResponse(
        msisdn=msisdn,
        latest=ScoreItem(**latest),
        history=[ScoreItem(**h) for h in hist],
        actions=[ActionItem(**a) for a in acts],
    )


@router.post("/clients/{msisdn}/run-agents", response_model=AgentRunResponse, dependencies=[Depends(verify_churn_api_key)])
def churn_run_agents(msisdn: str):
    latest = fetch_client_latest(msisdn)
    if not latest:
        raise HTTPException(status_code=404, detail="Client introuvable")
    ml_outputs = {
        "final_risk_score": latest["final_risk_score"],
        "risk_tier": latest["risk_tier"],
        "cluster_id": latest["cluster_id"],
        "is_anomaly": latest["is_anomaly"],
        "top_drivers": latest["top_drivers"],
        "rule_hits": latest.get("rule_hits", []),
        "computed_at": latest["computed_at"],
        "cluster_name": latest.get("cluster_name"),
        "risk_label": latest.get("risk_label"),
        "risk_level": latest.get("risk_level"),
        "lifecycle_state": latest.get("lifecycle_state"),
        "risk_score_raw": latest.get("risk_score_raw"),
        "score_anomaly": latest.get("score_anomaly"),
    }
    out = run_agent_graph(msisdn=msisdn, features=latest["features"], ml_outputs=ml_outputs)
    return AgentRunResponse(**out)


@router.post("/actions", response_model=ActionCreateResponse, dependencies=[Depends(verify_churn_api_key)])
def churn_post_action(body: ActionCreate):
    aid = insert_action(body.msisdn, body.action_type, body.status, body.payload)
    return ActionCreateResponse(action_id=aid)
