from __future__ import annotations

import logging
import uuid
from typing import Any

from app.agents.state import AgentState
from app.core.config import settings

logger = logging.getLogger(__name__)


def effective_risk_tier(ml: dict[str, Any] | None) -> str:
    """Tier ML ajusté : une anomalie Isolation Forest fait monter d'un cran (low→medium, medium→high)."""
    m = ml or {}
    tier = m.get("risk_tier", "low")
    if bool(m.get("is_anomaly")) and tier == "medium":
        return "high"
    if bool(m.get("is_anomaly")) and tier == "low":
        return "medium"
    return str(tier)


def profiling_node(state: AgentState) -> dict[str, Any]:
    feats = state.get("features", {})
    ml = state.get("ml_outputs", {})
    cluster = ml.get("cluster_id")
    tier = ml.get("risk_tier", "unknown")
    cname = ml.get("cluster_name")
    seg = f"« {cname} » (cluster {cluster})" if cname else f"cluster {cluster}"
    summary_parts = [
        f"Client {state.get('msisdn')} — segment {seg}, risque {tier}.",
    ]
    rlab = ml.get("risk_label")
    if rlab:
        summary_parts.append(f"Libellé notebook (5 niveaux): {rlab}.")
    if ml.get("is_anomaly"):
        summary_parts.append("Comportement atypique (anomalie modèle).")
    if feats:
        summary_parts.append(
            f"Encours total {feats.get('TOTAL_OUTSTANDING_AMOUNT', 0):.2f}, "
            f"ratio remb. {feats.get('AVG_REIMBURSE_RATIO', 0):.3f}, "
            f"SOS {int(feats.get('NB_SOS', 0))}."
        )
    return {
        "profile": {
            "profile_summary": " ".join(summary_parts),
            "segment_label": str(cname) if cname else f"cluster_{cluster}",
            "risk_tier": tier,
        }
    }


def explainability_node(state: AgentState) -> dict[str, Any]:
    ml = state.get("ml_outputs", {})
    drivers: list[dict[str, Any]] = list(ml.get("top_drivers") or [])
    rule_hit_list: list[dict[str, Any]] = list(ml.get("rule_hits") or [])
    reasons: list[str] = []
    for d in drivers[:4]:
        reasons.append(
            f"{d.get('feature')}: valeur {d.get('value')} (écart-type pop. z={d.get('z_score')})"
        )
    for h in rule_hit_list:
        name = h.get("rule", "")
        if h.get("detail"):
            reasons.append(f"Règle {name}: {h['detail']}")
        elif name == "composite_rule_score" and "value" in h:
            reasons.append(f"Score règles agrégé: {float(h['value']):.3f}")
    score = float(ml.get("final_risk_score", 0.0))
    rlab = ml.get("risk_label")
    if rlab:
        reasons.insert(0, f"Niveau détaillé (notebook): {rlab}")
    return {
        "explanations": {
            "primary_factors": drivers[:3],
            "rule_hits": rule_hit_list,
            "reasons": reasons,
            "final_risk_score": score,
            "risk_label": rlab,
            "disclaimer": "Explications descriptives (corrélation), pas causales.",
        }
    }


def decision_node(state: AgentState) -> dict[str, Any]:
    ml = state.get("ml_outputs", {})
    tier = ml.get("risk_tier", "low")
    is_anom = bool(ml.get("is_anomaly"))
    profile = state.get("profile", {})

    effective = effective_risk_tier(ml)

    if effective == "high":
        action = "call_center_priority"
        priority = 1
        nba = "Proposer plan d'apurement / offre de restructuration"
    elif effective == "medium":
        action = "sms_retention_offer"
        priority = 2
        nba = "Envoyer rappel personnalisé + lien selfcare"
    else:
        action = "monitor_only"
        priority = 4
        nba = "Aucune action immédiate — suivi routine"

    return {
        "decision": {
            "recommended_action": action,
            "priority": priority,
            "next_best_action": nba,
            "based_on": profile.get("profile_summary", ""),
            "raw_risk_tier": tier,
            "effective_tier": effective,
            "anomaly_escalated": is_anom and effective != tier,
        }
    }


def _llm_message(decision: dict[str, Any], tier: str) -> str:
    text = (
        f"Action recommandée: {decision.get('recommended_action')}. "
        f"Détail: {decision.get('next_best_action')}"
    )
    if settings.OPENAI_API_KEY:
        try:
            from langchain_openai import ChatOpenAI
            from langchain_core.messages import HumanMessage, SystemMessage

            llm = ChatOpenAI(
                api_key=settings.OPENAI_API_KEY,
                model=settings.OPENAI_MODEL,
                temperature=0.2,
            )
            sys = SystemMessage(
                content=(
                    "Tu es un assistant télécom. Rédige un SMS court (max 300 car.), "
                    "ton professionnel et empathique, sans promettre des montants précis."
                )
            )
            hum = HumanMessage(
                content=f"Niveau risque: {tier}. {text} Réponds uniquement avec le texte du SMS."
            )
            resp = llm.invoke([sys, hum])
            return str(resp.content).strip()
        except Exception as exc:  # noqa: BLE001
            logger.warning("LLM fallback template: %s", exc)
    return (
        f"[Auto] Bonjour, nous vous contactons concernant votre ligne. "
        f"{decision.get('next_best_action', '')} "
        f"Répondez AIDE pour être rappelé."
    )


def message_generation_node(state: AgentState) -> dict[str, Any]:
    decision = state.get("decision") or {}
    tier = state.get("ml_outputs", {}).get("risk_tier", "low")
    body = _llm_message(decision, tier)
    return {
        "message": {
            "message_text": body,
            "channel": "sms",
        }
    }


def monitoring_node(state: AgentState) -> dict[str, Any]:
    """Persiste un résumé d'exécution pour audit (Monitoring Agent)."""
    from app.db_churn import insert_agent_run

    payload = {
        "profile": state.get("profile"),
        "explanations": state.get("explanations"),
        "decision": state.get("decision"),
        "message": state.get("message"),
    }
    err = state.get("errors") or []
    status = "failed" if err else "ok"
    insert_agent_run(
        run_id=state.get("run_id") or str(uuid.uuid4()),
        msisdn=state.get("msisdn", ""),
        status=status,
        payload=payload,
        error="; ".join(err) if err else None,
    )
    return {}
