"""Lapisan cache Streamlit untuk backend DuckDB.

Frontend sebaiknya mengirim ``data_version`` berupa waktu modifikasi file
Parquet agar cache otomatis invalid ketika pipeline menghasilkan data baru.
"""

from datetime import date
from typing import Any

import duckdb
import streamlit as st

from src.sales_queries import (
    SalesFilters,
    query_country_sales,
    query_data_quality,
    query_filter_options,
    query_kpi,
    query_sales_trend,
    query_top_customers,
    query_top_products,
    query_transaction_details,
    register_parquet_view,
)


@st.cache_data(ttl=900, show_spinner=False)
def cached_filter_options(parquet_path: str, data_version: str = "") -> dict[str, Any]:
    """Metadata filter ringan, di-cache selama 15 menit."""
    del data_version  # dipakai sebagai bagian cache key
    with duckdb.connect() as con:
        register_parquet_view(con, parquet_path)
        return query_filter_options(con)


@st.cache_data(ttl=900, show_spinner=False)
def cached_dashboard_queries(
    parquet_path: str,
    start_date: date | None = None,
    end_date: date | None = None,
    countries: tuple[str, ...] = (),
    products: tuple[str, ...] = (),
    status: str = "valid",
    period: str = "day",
    product_limit: int = 10,
    country_limit: int = 20,
    customer_limit: int = 20,
    detail_limit: int = 500,
    data_version: str = "",
) -> dict[str, Any]:
    """Jalankan seluruh kueri dashboard sekali untuk satu kombinasi filter."""
    del data_version  # nilainya tetap menjadi bagian cache key Streamlit
    filters = SalesFilters(start_date, end_date, countries, products, status)
    with duckdb.connect() as con:
        register_parquet_view(con, parquet_path)
        return {
            "kpi": query_kpi(con, filters),
            "trend": query_sales_trend(con, filters, period),
            "products": query_top_products(con, filters, product_limit),
            "countries": query_country_sales(con, filters, country_limit),
            "customers": query_top_customers(con, filters, customer_limit),
            "quality": query_data_quality(con, filters),
            "details": query_transaction_details(con, filters, detail_limit),
        }
