from fastapi import APIRouter, HTTPException
from app.services.oracle_service import fetch_oracle_table

router = APIRouter(prefix="/api/oracle", tags=["Oracle"])


@router.get("/tables/{table_name}")
def get_oracle_table(table_name: str):
    try:
        return fetch_oracle_table(table_name)

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    except Exception as error:
        print("Erreur Oracle :", error)
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors de la lecture Oracle : {str(error)}"
        )