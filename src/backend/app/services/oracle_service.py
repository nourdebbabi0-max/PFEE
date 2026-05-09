import datetime
import decimal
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


def serialize_value(value):
    if isinstance(value, (datetime.date, datetime.datetime)):
        return value.isoformat()

    if isinstance(value, decimal.Decimal):
        return float(value)

    if isinstance(value, oracledb.LOB):
        return value.read()

    return value


def _qualified_table(table_name: str) -> str:
    schema = (settings.ORACLE_TABLE_SCHEMA or "").strip()
    if schema:
        return f"{schema.upper()}.{table_name}"
    return table_name


def fetch_oracle_table(table_name: str, limit: int = 100):
    table_name = table_name.upper()

    if table_name not in ALLOWED_TABLES:
        raise ValueError("Table Oracle non autorisée.")

    from_clause = _qualified_table(table_name)

    connection = None
    cursor = None

    try:
        connection = get_oracle_connection()
        cursor = connection.cursor()

        query = f"""
            SELECT *
            FROM {from_clause}
            WHERE ROWNUM <= :limit
        """

        cursor.execute(query, {"limit": limit})

        columns = [col[0] for col in cursor.description]
        rows = []

        for row in cursor.fetchall():
            clean_row = [
                serialize_value(value)
                for value in row
            ]
            rows.append(dict(zip(columns, clean_row)))

        return {
            "table": table_name,
            "rows": rows,
        }

    except Exception as e:
        print("ERREUR ORACLE =", repr(e))
        raise

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()