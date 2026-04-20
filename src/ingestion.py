"""
SAP Data Analytics - Batch Ingestion Pipeline
src/ingestion.py

Handles CSV validation, transformation, and loading into SQLite warehouse.
"""

import os
import sqlite3
import pandas as pd
import logging
from datetime import datetime
from pathlib import Path

# ── Logging ──────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)

# ── Constants ─────────────────────────────────────────────────────────────────
REQUIRED_COLUMNS = [
    "order_id", "order_date", "customer_id", "customer_name",
    "region", "material_code", "material_desc", "quantity",
    "unit_price", "currency", "sales_org", "distribution_channel",
    "plant", "delivery_status", "billing_status",
]

VALID_REGIONS = {"North", "South", "East", "West"}
VALID_CURRENCIES = {"INR", "USD", "EUR"}
VALID_DELIVERY_STATUS = {"Delivered", "In Transit", "Pending", "Cancelled"}
VALID_BILLING_STATUS = {"Billed", "Pending", "Cancelled"}


def get_db_connection(db_path: str) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database(db_path: str):
    """Create warehouse tables if they don't exist."""
    conn = get_db_connection(db_path)
    cursor = conn.cursor()

    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS sales_orders_fact (
            order_id            TEXT PRIMARY KEY,
            order_date          TEXT,
            order_year          INTEGER,
            order_month         INTEGER,
            order_quarter       TEXT,
            customer_id         TEXT,
            customer_name       TEXT,
            region              TEXT,
            material_code       TEXT,
            material_desc       TEXT,
            quantity            REAL,
            unit_price          REAL,
            total_amount        REAL,
            currency            TEXT,
            sales_org           TEXT,
            distribution_channel TEXT,
            plant               TEXT,
            delivery_status     TEXT,
            billing_status      TEXT,
            loaded_at           TEXT,
            batch_name          TEXT
        );

        CREATE TABLE IF NOT EXISTS batch_runs (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            batch_name      TEXT,
            file_name       TEXT,
            run_timestamp   TEXT,
            total_rows      INTEGER,
            valid_rows      INTEGER,
            rejected_rows   INTEGER,
            total_revenue   REAL,
            status          TEXT,
            notes           TEXT
        );

        CREATE TABLE IF NOT EXISTS rejected_records (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            batch_name      TEXT,
            order_id        TEXT,
            rejection_reason TEXT,
            raw_data        TEXT,
            rejected_at     TEXT
        );
    """)
    conn.commit()
    conn.close()
    logger.info("Database initialized at %s", db_path)


def validate_row(row: pd.Series) -> tuple[bool, str]:
    """Return (is_valid, reason). Checks all business rules."""
    # 1. Required fields
    for col in ["order_id", "order_date", "customer_id", "quantity", "unit_price", "region"]:
        if pd.isna(row.get(col)) or str(row.get(col, "")).strip() == "":
            return False, f"Missing required field: {col}"

    # 2. Date format
    try:
        datetime.strptime(str(row["order_date"]).strip(), "%Y-%m-%d")
    except ValueError:
        return False, f"Invalid date format: {row['order_date']}"

    # 3. Numeric fields
    try:
        qty = float(row["quantity"])
        if qty <= 0:
            return False, "Quantity must be > 0"
    except (ValueError, TypeError):
        return False, f"Non-numeric quantity: {row['quantity']}"

    try:
        price = float(row["unit_price"])
        if price <= 0:
            return False, "Unit price must be > 0"
    except (ValueError, TypeError):
        return False, f"Non-numeric unit_price: {row['unit_price']}"

    # 4. Controlled vocabularies
    if str(row.get("region", "")).strip() not in VALID_REGIONS:
        return False, f"Invalid region: {row.get('region')}"

    if str(row.get("currency", "")).strip() not in VALID_CURRENCIES:
        return False, f"Invalid currency: {row.get('currency')}"

    return True, ""


def transform_row(row: pd.Series, batch_name: str) -> dict:
    """Apply transformations and derive new fields."""
    order_date = datetime.strptime(str(row["order_date"]).strip(), "%Y-%m-%d")
    qty = float(row["quantity"])
    price = float(row["unit_price"])
    quarter = f"Q{((order_date.month - 1) // 3) + 1}"

    return {
        "order_id":             str(row["order_id"]).strip(),
        "order_date":           str(row["order_date"]).strip(),
        "order_year":           order_date.year,
        "order_month":          order_date.month,
        "order_quarter":        quarter,
        "customer_id":          str(row["customer_id"]).strip(),
        "customer_name":        str(row["customer_name"]).strip(),
        "region":               str(row["region"]).strip(),
        "material_code":        str(row["material_code"]).strip(),
        "material_desc":        str(row["material_desc"]).strip(),
        "quantity":             qty,
        "unit_price":           price,
        "total_amount":         round(qty * price, 2),
        "currency":             str(row["currency"]).strip(),
        "sales_org":            str(row.get("sales_org", "")).strip(),
        "distribution_channel": str(row.get("distribution_channel", "")).strip(),
        "plant":                str(row.get("plant", "")).strip(),
        "delivery_status":      str(row.get("delivery_status", "")).strip(),
        "billing_status":       str(row.get("billing_status", "")).strip(),
        "loaded_at":            datetime.now().isoformat(),
        "batch_name":           batch_name,
    }


def ingest_file(csv_path: str, db_path: str) -> dict:
    """
    Main ingestion entry point for a single CSV file.
    Returns a summary dict.
    """
    file_name = Path(csv_path).name
    batch_name = Path(csv_path).stem
    run_timestamp = datetime.now().isoformat()

    logger.info("Starting ingestion: %s", file_name)

    # Read CSV
    try:
        df = pd.read_csv(csv_path, dtype=str)
    except Exception as e:
        logger.error("Failed to read CSV: %s", e)
        return {"status": "ERROR", "notes": str(e)}

    # Normalize column names
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]

    # Check required columns
    missing_cols = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing_cols:
        msg = f"Missing columns: {missing_cols}"
        logger.error(msg)
        return {"status": "ERROR", "notes": msg}

    total_rows = len(df)
    valid_records = []
    rejected_records = []

    for _, row in df.iterrows():
        is_valid, reason = validate_row(row)
        if is_valid:
            valid_records.append(transform_row(row, batch_name))
        else:
            rejected_records.append({
                "batch_name":       batch_name,
                "order_id":         str(row.get("order_id", "UNKNOWN")),
                "rejection_reason": reason,
                "raw_data":         row.to_json(),
                "rejected_at":      run_timestamp,
            })

    # Load to warehouse
    conn = get_db_connection(db_path)
    cursor = conn.cursor()

    inserted = 0
    for rec in valid_records:
        try:
            cursor.execute("""
                INSERT OR REPLACE INTO sales_orders_fact VALUES (
                    :order_id, :order_date, :order_year, :order_month, :order_quarter,
                    :customer_id, :customer_name, :region, :material_code, :material_desc,
                    :quantity, :unit_price, :total_amount, :currency, :sales_org,
                    :distribution_channel, :plant, :delivery_status, :billing_status,
                    :loaded_at, :batch_name
                )
            """, rec)
            inserted += 1
        except sqlite3.Error as e:
            logger.warning("Insert failed for %s: %s", rec["order_id"], e)

    for rej in rejected_records:
        cursor.execute("""
            INSERT INTO rejected_records
            (batch_name, order_id, rejection_reason, raw_data, rejected_at)
            VALUES (:batch_name, :order_id, :rejection_reason, :raw_data, :rejected_at)
        """, rej)

    total_revenue = sum(r["total_amount"] for r in valid_records)

    # Audit log
    cursor.execute("""
        INSERT INTO batch_runs
        (batch_name, file_name, run_timestamp, total_rows, valid_rows, rejected_rows, total_revenue, status, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (batch_name, file_name, run_timestamp, total_rows, inserted,
          len(rejected_records), total_revenue, "SUCCESS", ""))

    conn.commit()
    conn.close()

    summary = {
        "batch_name":   batch_name,
        "file_name":    file_name,
        "total_rows":   total_rows,
        "valid_rows":   inserted,
        "rejected_rows": len(rejected_records),
        "total_revenue": total_revenue,
        "status":       "SUCCESS",
    }
    logger.info("Ingestion complete: %s", summary)
    return summary


def run_all_batches(raw_dir: str, db_path: str) -> list[dict]:
    """Ingest all CSV files in the raw directory."""
    summaries = []
    csv_files = sorted(Path(raw_dir).glob("*.csv"))
    if not csv_files:
        logger.warning("No CSV files found in %s", raw_dir)
        return summaries
    for f in csv_files:
        summary = ingest_file(str(f), db_path)
        summaries.append(summary)
    return summaries
