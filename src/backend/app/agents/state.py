from __future__ import annotations

from typing import Annotated, Any, TypedDict

import operator


class AgentState(TypedDict, total=False):
    msisdn: str
    features: dict[str, float]
    ml_outputs: dict[str, Any]
    profile: dict[str, Any]
    explanations: dict[str, Any]
    decision: dict[str, Any]
    message: dict[str, Any] | None
    run_id: str
    errors: Annotated[list[str], operator.add]
