import json
import os
import sqlite3
from pathlib import Path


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


def mysql_configured():
    # MySQL is used only when a password is provided (local run or cloud MySQL).
    return bool(os.getenv("DB_PASSWORD"))


def get_connection():
    import mysql.connector

    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"),
        password=os.environ["DB_PASSWORD"],
        database=os.getenv("DB_NAME", "crop_project"),
    )


def save_prediction(inputs, recommendations):
    saved_inputs = {
        field: inputs[field]
        for field in INPUT_FIELDS
        if field in inputs
    }

    if mysql_configured():
        _save_mysql(saved_inputs, recommendations)
    else:
        _save_sqlite(saved_inputs, recommendations)


def _save_mysql(saved_inputs, recommendations):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS predictions (
                id BIGINT AUTO_INCREMENT PRIMARY KEY,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                inputs_json JSON NOT NULL,
                recommendations_json JSON NOT NULL
            )
        """)

        cursor.execute(
            """
            INSERT INTO predictions (inputs_json, recommendations_json)
            VALUES (%s, %s)
            """,
            (
                json.dumps(saved_inputs),
                json.dumps(recommendations),
            ),
        )

        connection.commit()
    finally:
        cursor.close()
        connection.close()


def _save_sqlite(saved_inputs, recommendations):
    # Used when no MySQL password is configured (for example a free cloud
    # host without a database). Stored in a local file.
    path = os.getenv("SQLITE_PATH", str(ROOT / "predictions.db"))
    connection = sqlite3.connect(path)

    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS predictions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                inputs_json TEXT NOT NULL,
                recommendations_json TEXT NOT NULL
            )
        """)
        connection.execute(
            "INSERT INTO predictions (inputs_json, recommendations_json) "
            "VALUES (?, ?)",
            (json.dumps(saved_inputs), json.dumps(recommendations)),
        )
        connection.commit()
    finally:
        connection.close()
