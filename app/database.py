import json
import os
import sqlite3
from pathlib import Path
from typing import Any


INPUT_FIELDS = [
    "N_mg_kg",
    "P_mg_kg",
    "K_mg_kg",
    "temperature_C",
    "humidity_pct",
    "pH",
    "rainfall_mm_growing_season",
    "soil_moisture_pct",
    "organic_carbon_pct",
    "electrical_conductivity_dS_m",
    "soil_type",
    "irrigation",
    "season",
]

ROOT = Path(__file__).resolve().parents[1]


def mysql_configured() -> bool:
    """Use MySQL when DB_PASSWORD is set; otherwise use local SQLite."""
    return bool(os.getenv("DB_PASSWORD"))


def get_connection():
    """Return a configured MySQL connection."""
    import mysql.connector

    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"),
        password=os.environ["DB_PASSWORD"],
        database=os.getenv("DB_NAME", "crop_project"),
    )


def _sqlite_path() -> Path:
    return Path(os.getenv("SQLITE_PATH", str(ROOT / "predictions.db")))


def _sqlite_connection():
    path = _sqlite_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(str(path))
    connection.row_factory = sqlite3.Row
    return connection


def _ensure_sqlite_table(connection) -> None:
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            inputs_json TEXT NOT NULL,
            recommendations_json TEXT NOT NULL
        )
        """
    )


def _ensure_mysql_table(connection) -> None:
    cursor = connection.cursor()
    try:
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS predictions (
                id BIGINT AUTO_INCREMENT PRIMARY KEY,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                inputs_json JSON NOT NULL,
                recommendations_json JSON NOT NULL
            )
            """
        )
        connection.commit()
    finally:
        cursor.close()


def _saved_inputs(inputs: dict) -> dict:
    return {
        field: inputs[field]
        for field in INPUT_FIELDS
        if field in inputs
    }


def _decode_json(value: Any) -> Any:
    if isinstance(value, (bytes, bytearray)):
        value = value.decode("utf-8")
    if isinstance(value, str):
        return json.loads(value)
    return value


def _record(row: dict) -> dict:
    return {
        "id": row["id"],
        "created_at": row["created_at"],
        "inputs": _decode_json(row["inputs_json"]),
        "recommendations": _decode_json(row["recommendations_json"]),
    }


def save_prediction(inputs: dict, recommendations: list) -> int:
    """Create a prediction record and return its ID."""
    values = _saved_inputs(inputs)
    inputs_json = json.dumps(values)
    recommendations_json = json.dumps(recommendations)

    if mysql_configured():
        connection = get_connection()
        cursor = connection.cursor()
        try:
            _ensure_mysql_table(connection)
            cursor.execute(
                """
                INSERT INTO predictions (inputs_json, recommendations_json)
                VALUES (%s, %s)
                """,
                (inputs_json, recommendations_json),
            )
            connection.commit()
            return int(cursor.lastrowid)
        finally:
            cursor.close()
            connection.close()

    connection = _sqlite_connection()
    try:
        _ensure_sqlite_table(connection)
        cursor = connection.execute(
            """
            INSERT INTO predictions (inputs_json, recommendations_json)
            VALUES (?, ?)
            """,
            (inputs_json, recommendations_json),
        )
        connection.commit()
        return int(cursor.lastrowid)
    finally:
        connection.close()


def list_predictions(limit: int = 50, offset: int = 0) -> list[dict]:
    """Return a page of saved predictions, newest first."""
    limit = max(1, min(int(limit), 100))
    offset = max(0, int(offset))

    if mysql_configured():
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)
        try:
            _ensure_mysql_table(connection)
            cursor.execute(
                """
                SELECT id, created_at, inputs_json, recommendations_json
                FROM predictions
                ORDER BY id DESC
                LIMIT %s OFFSET %s
                """,
                (limit, offset),
            )
            return [_record(row) for row in cursor.fetchall()]
        finally:
            cursor.close()
            connection.close()

    connection = _sqlite_connection()
    try:
        _ensure_sqlite_table(connection)
        rows = connection.execute(
            """
            SELECT id, created_at, inputs_json, recommendations_json
            FROM predictions
            ORDER BY id DESC
            LIMIT ? OFFSET ?
            """,
            (limit, offset),
        ).fetchall()
        return [_record(dict(row)) for row in rows]
    finally:
        connection.close()


def get_prediction(prediction_id: int) -> dict | None:
    """Return one saved prediction, or None if its ID does not exist."""
    if mysql_configured():
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)
        try:
            _ensure_mysql_table(connection)
            cursor.execute(
                """
                SELECT id, created_at, inputs_json, recommendations_json
                FROM predictions
                WHERE id = %s
                """,
                (prediction_id,),
            )
            row = cursor.fetchone()
            return _record(row) if row else None
        finally:
            cursor.close()
            connection.close()

    connection = _sqlite_connection()
    try:
        _ensure_sqlite_table(connection)
        row = connection.execute(
            """
            SELECT id, created_at, inputs_json, recommendations_json
            FROM predictions
            WHERE id = ?
            """,
            (prediction_id,),
        ).fetchone()
        return _record(dict(row)) if row else None
    finally:
        connection.close()


def update_prediction(
    prediction_id: int,
    inputs: dict,
    recommendations: list,
) -> bool:
    """Update a prediction; return True if that ID exists."""
    values = _saved_inputs(inputs)
    inputs_json = json.dumps(values)
    recommendations_json = json.dumps(recommendations)

    if mysql_configured():
        connection = get_connection()
        cursor = connection.cursor()
        try:
            _ensure_mysql_table(connection)
            cursor.execute(
                """
                UPDATE predictions
                SET inputs_json = %s, recommendations_json = %s
                WHERE id = %s
                """,
                (inputs_json, recommendations_json, prediction_id),
            )
            exists = cursor.rowcount > 0

            if not exists:
                cursor.execute(
                    "SELECT id FROM predictions WHERE id = %s",
                    (prediction_id,),
                )
                exists = cursor.fetchone() is not None

            connection.commit()
            return exists
        finally:
            cursor.close()
            connection.close()

    connection = _sqlite_connection()
    try:
        _ensure_sqlite_table(connection)
        cursor = connection.execute(
            """
            UPDATE predictions
            SET inputs_json = ?, recommendations_json = ?
            WHERE id = ?
            """,
            (inputs_json, recommendations_json, prediction_id),
        )
        exists = cursor.rowcount > 0

        if not exists:
            row = connection.execute(
                "SELECT id FROM predictions WHERE id = ?",
                (prediction_id,),
            ).fetchone()
            exists = row is not None

        connection.commit()
        return exists
    finally:
        connection.close()


def delete_prediction(prediction_id: int) -> bool:
    """Delete a prediction by ID; return True if a row was deleted."""
    if mysql_configured():
        connection = get_connection()
        cursor = connection.cursor()
        try:
            _ensure_mysql_table(connection)
            cursor.execute(
                "DELETE FROM predictions WHERE id = %s",
                (prediction_id,),
            )
            connection.commit()
            return cursor.rowcount > 0
        finally:
            cursor.close()
            connection.close()

    connection = _sqlite_connection()
    try:
        _ensure_sqlite_table(connection)
        cursor = connection.execute(
            "DELETE FROM predictions WHERE id = ?",
            (prediction_id,),
        )
        connection.commit()
        return cursor.rowcount > 0
    finally:
        connection.close()
