"""
tests/test_ingestion.py
Unit tests for the SAP Data Analytics ingestion pipeline.
"""

import os
import sys
import sqlite3
import tempfile
import pandas as pd
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from src.ingestion import validate_row, transform_row, initialize_database, ingest_file


def make_row(**overrides):
    """Return a valid row Series with optional overrides."""
    base = {
        "order_id": "SO-TEST-01",
        "order_date": "2024-03-15",
        "customer_id": "CUST-001",
        "customer_name": "Test Corp",
        "region": "North",
        "material_code": "MAT-001",
        "material_desc": "Test Material",
        "quantity": "10",
        "unit_price": "1000.00",
        "currency": "INR",
        "sales_org": "1000",
        "distribution_channel": "10",
        "plant": "PL01",
        "delivery_status": "Delivered",
        "billing_status": "Billed",
    }
    base.update(overrides)
    return pd.Series(base)


class TestValidateRow:
    def test_valid_row(self):
        is_valid, reason = validate_row(make_row())
        assert is_valid is True
        assert reason == ""

    def test_missing_order_date(self):
        is_valid, reason = validate_row(make_row(order_date=""))
        assert is_valid is False
        assert "order_date" in reason

    def test_invalid_date_format(self):
        is_valid, reason = validate_row(make_row(order_date="15-03-2024"))
        assert is_valid is False
        assert "date" in reason.lower()

    def test_zero_quantity(self):
        is_valid, reason = validate_row(make_row(quantity="0"))
        assert is_valid is False
        assert "Quantity" in reason

    def test_negative_price(self):
        is_valid, reason = validate_row(make_row(unit_price="-500"))
        assert is_valid is False
        assert "price" in reason.lower()

    def test_non_numeric_quantity(self):
        is_valid, reason = validate_row(make_row(quantity="abc"))
        assert is_valid is False

    def test_invalid_region(self):
        is_valid, reason = validate_row(make_row(region="Central"))
        assert is_valid is False
        assert "region" in reason.lower()

    def test_invalid_currency(self):
        is_valid, reason = validate_row(make_row(currency="JPY"))
        assert is_valid is False
        assert "currency" in reason.lower()


class TestTransformRow:
    def test_total_amount_calculation(self):
        row = make_row(quantity="5", unit_price="2000")
        result = transform_row(row, "test_batch")
        assert result["total_amount"] == 10000.0

    def test_quarter_derivation(self):
        row = make_row(order_date="2024-04-10")
        result = transform_row(row, "test_batch")
        assert result["order_quarter"] == "Q2"
        assert result["order_month"] == 4

    def test_q1_detection(self):
        row = make_row(order_date="2024-01-01")
        result = transform_row(row, "test_batch")
        assert result["order_quarter"] == "Q1"

    def test_batch_name_stored(self):
        row = make_row()
        result = transform_row(row, "my_batch")
        assert result["batch_name"] == "my_batch"


class TestDatabaseAndIngestion:
    def test_initialize_database(self):
        with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
            db_path = f.name
        try:
            initialize_database(db_path)
            conn = sqlite3.connect(db_path)
            tables = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
            table_names = [t[0] for t in tables]
            assert "sales_orders_fact" in table_names
            assert "batch_runs" in table_names
            assert "rejected_records" in table_names
            conn.close()
        finally:
            os.unlink(db_path)

    def test_ingest_file_with_mixed_data(self, tmp_path):
        csv_content = """order_id,order_date,customer_id,customer_name,region,material_code,material_desc,quantity,unit_price,currency,sales_org,distribution_channel,plant,delivery_status,billing_status
SO-A01,2024-02-10,CUST-A,Alpha Corp,South,MAT-A,Product A,10,5000,INR,1000,10,PL01,Delivered,Billed
SO-BAD,,CUST-B,Beta Corp,North,MAT-B,Product B,abc,5000,INR,1000,10,PL01,Delivered,Billed
SO-A02,2024-03-01,CUST-C,Gamma Ltd,East,MAT-C,Product C,5,8000,INR,1000,10,PL02,In Transit,Pending
"""
        csv_file = tmp_path / "test_batch.csv"
        csv_file.write_text(csv_content)
        db_path = str(tmp_path / "test.db")

        initialize_database(db_path)
        result = ingest_file(str(csv_file), db_path)

        assert result["status"] == "SUCCESS"
        assert result["valid_rows"] == 2
        assert result["rejected_rows"] == 1
        assert result["total_revenue"] == 90000.0  # 10*5000 + 5*8000
