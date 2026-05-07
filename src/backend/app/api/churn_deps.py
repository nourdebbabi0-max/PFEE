from fastapi import Header, HTTPException

from app.core.config import settings


async def verify_churn_api_key(x_api_key: str | None = Header(default=None)) -> None:
    if not settings.CHURN_API_KEY:
        return
    if x_api_key != settings.CHURN_API_KEY:
        raise HTTPException(status_code=401, detail="Clé API churn invalide")
