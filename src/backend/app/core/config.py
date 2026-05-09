from pathlib import Path

from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict

# Forcer le .env du backend (évite user=test:5432 hérité du shell / CI au lieu du .env local).
_BACKEND_ROOT = Path(__file__).resolve().parent.parent.parent
load_dotenv(_BACKEND_ROOT / ".env", override=True)


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(_BACKEND_ROOT / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )
    DATABASE_URL: str
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    SESSION_INACTIVITY_EXPIRE_MINUTES: int = 10

    SMTP_HOST: str
    SMTP_PORT: int
    SMTP_USER: str
    SMTP_PASSWORD: str
    SMTP_FROM: str

    PASSWORD_RESET_TOKEN_EXPIRE_MINUTES: int = 15

    FRONTEND_BASE_URL: str = "http://localhost:5179"
    FRONTEND_ACTIVATION_URL: str = "http://localhost:5179/activate-account"
    FRONTEND_RESET_URL: str = "http://localhost:5179/reset-password"
    FRONTEND_SECURE_VALIDATE_URL: str = "http://localhost:5179/recuperation-securisee/validate"
    FRONTEND_SECURE_RESET_URL: str = "http://localhost:5179/recuperation-securisee/reset"

    ORACLE_USER: str
    ORACLE_PASSWORD: str
    ORACLE_CONNECT_STRING: str
    # Si les tables ELT sont dans un autre schéma que l'utilisateur de connexion :
    # ex. ORACLE_TABLE_SCHEMA=RAPRD → SELECT ... FROM RAPRD.ARCHIVE_ADV_TMP
    ORACLE_TABLE_SCHEMA: str = ""

    # Couche ML churn (SQLite séparée de la DB métier PostgreSQL)
    CHURN_DATABASE_URL: str = "sqlite:///./data/churn.db"
    CHURN_API_PREFIX: str = "/api/v1"
    CHURN_DASHBOARD_URL: str = "http://localhost:8501"
    CHURN_API_KEY: str = ""
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o-mini"
    RANDOM_STATE: int = 42
    # Dataset fusionné (notebook + run_batch) à la racine du dépôt _pfee_remote
    DATA_CSV_PATH: str = "merged_dataset_inner.csv"
    NOTEBOOK_SEGMENTED_CSV: str = "data/clients_segmented.csv"


settings = Settings()