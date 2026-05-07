from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class ChurnHealthResponse(BaseModel):
    status: str = "ok"


class ScoreItem(BaseModel):
    msisdn: str
    final_risk_score: float
    risk_tier: str
    cluster_id: int | None
    is_anomaly: bool
    score_rules: float | None = None
    score_cluster: float | None = None
    score_anomaly: float | None = None
    top_drivers: list[dict[str, Any]] = Field(default_factory=list)
    rule_hits: list[dict[str, Any]] = Field(default_factory=list)
    features: dict[str, float] = Field(default_factory=dict)
    computed_at: str
    cluster_name: str | None = None
    risk_label: str | None = None
    risk_level: int | None = None
    lifecycle_state: str | None = None
    risk_score_raw: float | None = None


class AtRiskResponse(BaseModel):
    items: list[ScoreItem]
    total: int
    page: int
    page_size: int


class ActionItem(BaseModel):
    action_id: str
    msisdn: str
    action_type: str
    status: str
    payload: dict[str, Any] = Field(default_factory=dict)
    created_at: str


class ClientDetailResponse(BaseModel):
    msisdn: str
    latest: ScoreItem | None
    history: list[ScoreItem]
    actions: list[ActionItem]


class ActionCreate(BaseModel):
    msisdn: str
    action_type: str
    status: str = "completed"
    payload: dict[str, Any] = Field(default_factory=dict)


class ActionCreateResponse(BaseModel):
    action_id: str
    stored: bool = True


class MetricsSummaryResponse(BaseModel):
    date: str | None
    at_risk_count: int
    messages_sent: int
    by_tier: dict[str, int]
    anomaly_count: int
    total_clients_scored: int
    by_risk_label: dict[str, int] = Field(default_factory=dict)
    by_cluster_name: dict[str, int] = Field(default_factory=dict)


class DashboardLinkResponse(BaseModel):
    url: str


class AgentRunResponse(BaseModel):
    run_id: str
    profile: dict[str, Any]
    explanations: dict[str, Any]
    decision: dict[str, Any]
    message: dict[str, Any] | None
    errors: list[str] = Field(default_factory=list)
