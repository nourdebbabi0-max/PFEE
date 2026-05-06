import oracledb
from app.core.config import settings

ALLOWED_TABLES = {
    "ARCHIVE_ADV_TMP",
    "ARCHIVE_REV_TMP",
    "PIPELINE_TASK_RUN",
}


def get_oracle_connection():
    return oracledb.connect(
        user=settings.ORACLE_USER,
        password=settings.ORACLE_PASSWORD,
        dsn=settings.ORACLE_CONNECT_STRING,
    )


def fetch_oracle_table(table_name: str, limit: int = 100):
    table_name = table_name.upper()

    if table_name not in ALLOWED_TABLES:
        raise ValueError("Table Oracle non autorisée.")

    connection = None
    cursor = None

    try:
        connection = get_oracle_connection()
        cursor = connection.cursor()

        query = f"""
            SELECT *
            FROM {table_name}
            FETCH FIRST :limit ROWS ONLY
        """

        cursor.execute(query, {"limit": limit})

        columns = [col[0] for col in cursor.description]
        rows = []

        for row in cursor.fetchall():
            rows.append(dict(zip(columns, row)))

        return {
            "table": table_name,
            "rows": rows,
        }

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()