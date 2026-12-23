"""Uji interaksi dengan Parquet kecil, tanpa memerlukan dataset produksi."""

from datetime import date, datetime
from pathlib import Path

import polars as pl
import pytest
from streamlit.testing.v1 import AppTest


@pytest.fixture()
def dashboard(tmp_path, monkeypatch):
    path = tmp_path / "toko.parquet"
    pl.DataFrame(
        {
            "invoice": ["1001", "1002", "C1003"],
            "stock_code": ["A", "B", "B"],
            "description": ["Buku", "Lampu", "Lampu"],
            "quantity": [2, 5, -2],
            "price": [12.0, 4.0, 4.0],
            "customer_id": ["101", "202", "202"],
            "country": ["Belgium", "France", "France"],
            "invoice_date": [datetime(2011, 1, d, 10) for d in (1, 2, 3)],
        }
    ).write_parquet(path)
    monkeypatch.setenv("DATA_PATH", str(path))
    app = Path(__file__).resolve().parents[1] / "app.py"
    return AppTest.from_file(str(app), default_timeout=25).run()


def assert_healthy(app):
    assert not app.exception
    assert not app.error


def test_tabs_and_filtered_returns(dashboard):
    app = dashboard
    assert_healthy(app)
    assert len(app.tabs) == 4
    assert len(app.get("plotly_chart")) == 5
    assert app.dataframe[0].value.sales.sum() == 44
    app.multiselect(key="countries").select("France")
    app.selectbox(key="status").select("Retur")
    app.selectbox(key="period").select("Kuartalan").run()
    assert_healthy(app)
    assert app.dataframe[0].value.sales.tolist() == [-8.0]
    assert len(app.get("download_button")) == 1
    app.button(key="reset").click().run()
    app.button(key="reload").click().run()
    assert_healthy(app)
    assert app.multiselect(key="countries").value == []
    assert app.selectbox(key="period").value == "Bulanan"
    assert app.dataframe[0].value.sales.sum() == 44


def test_incomplete_and_empty_dates(dashboard):
    app = dashboard
    day = date(2011, 1, 3)
    app.date_input(key="dates").set_value([day]).run()
    assert_healthy(app)
    assert "Lengkapi rentang" in app.info[0].value
    app.date_input(key="dates").set_value([day, day]).run()
    assert_healthy(app)
    assert "Tidak ada transaksi" in app.info[0].value
    assert len(app.get("download_button")) == 0


def test_single_product_and_daily_chart(dashboard):
    app = dashboard
    app.multiselect(key="products").select("A")
    app.selectbox(key="period").select("Harian").run()
    assert_healthy(app)
    assert app.dataframe[0].value.stock_code.tolist() == ["A"]
    assert len(app.get("plotly_chart")) == 5
