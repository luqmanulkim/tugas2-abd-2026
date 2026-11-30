"""Kueri analitik DuckDB untuk dataset Online Retail II.

Kontrak kolom: invoice, stock_code, description, quantity, invoice_date,
price, customer_id, dan country. Modul tidak bergantung pada Streamlit agar
hasilnya mudah diuji dan cache dapat dikelola oleh lapisan UI.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
import re
from typing import Any, Sequence

import duckdb
import polars as pl


REQUIRED_COLUMNS = {"invoice", "stock_code", "description", "quantity", "invoice_date", "price", "customer_id", "country"}
_IDENTIFIER = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_PERIODS = {"day", "week", "month", "quarter", "year"}
_STATUSES = {"all", "valid", "cancelled", "return", "invalid"}


@dataclass(frozen=True)
class SalesFilters:
    start_date: date | datetime | None = None
    end_date: date | datetime | None = None
    countries: tuple[str, ...] = ()
    products: tuple[str, ...] = ()
    status: str = "valid"


def _id(name: str) -> str:
    if not _IDENTIFIER.fullmatch(name):
        raise ValueError(f"Identifier SQL tidak valid: {name!r}")
    return f'"{name}"'


def _run(con: duckdb.DuckDBPyConnection, sql: str, params: Sequence[Any] = ()) -> pl.DataFrame:
    result = con.sql(sql, params=list(params))
    if hasattr(result, "to_arrow_table"):
        return pl.from_arrow(result.to_arrow_table())
    return pl.from_arrow(result.fetch_arrow_table())


def register_parquet_view(con: duckdb.DuckDBPyConnection, parquet_path: str, view_name: str = "transaksi") -> None:
    """Baca Parquet secara lazy sebagai view, bukan memuat semua baris ke RAM."""
    _id(view_name)  # validasi sebelum nama diteruskan ke API DuckDB
    con.read_parquet(parquet_path, union_by_name=True).create_view(view_name, replace=True)
    validate_schema(con, view_name)


def validate_schema(con: duckdb.DuckDBPyConnection, table_name: str = "transaksi") -> None:
    columns = {row[0] for row in con.execute(f"DESCRIBE {_id(table_name)}").fetchall()}
    missing = REQUIRED_COLUMNS - columns
    if missing:
        raise ValueError("Kolom wajib belum tersedia: " + ", ".join(sorted(missing)))


def _where(filters: SalesFilters | None) -> tuple[str, list[Any]]:
    f = filters or SalesFilters()
    if f.status not in _STATUSES:
        raise ValueError(f"Status tidak valid: {f.status!r}")
    clauses, params = [], []
    if f.start_date is not None:
        clauses.append("t.invoice_date >= CAST(? AS TIMESTAMP)")
        params.append(f.start_date)
    if f.end_date is not None:
        clauses.append("t.invoice_date < CAST(? AS TIMESTAMP) + INTERVAL 1 DAY")
        params.append(f.end_date)
    if f.countries:
        clauses.append(f"t.country IN ({', '.join('?' for _ in f.countries)})")
        params.extend(f.countries)
    if f.products:
        marks = ", ".join("?" for _ in f.products)
        clauses.append(f"(t.stock_code IN ({marks}) OR t.description IN ({marks}))")
        params.extend(f.products)
        params.extend(f.products)
    valid = "t.quantity > 0 AND t.price > 0 AND NOT starts_with(upper(t.invoice), 'C')"
    if f.status == "valid": clauses.append(valid)
    elif f.status == "cancelled": clauses.append("starts_with(upper(t.invoice), 'C')")
    elif f.status == "return": clauses.append("t.quantity < 0")
    elif f.status == "invalid": clauses.append(f"NOT ({valid})")
    return ("WHERE " + " AND ".join(clauses) if clauses else ""), params


def query_kpi(con: duckdb.DuckDBPyConnection, filters: SalesFilters | None = None, table_name: str = "transaksi") -> pl.DataFrame:
    where, params = _where(filters)
    return _run(con, f"""
        WITH filtered AS (SELECT *, quantity * price AS sales FROM {_id(table_name)} t {where}),
        orders AS (SELECT invoice, SUM(sales) order_value FROM filtered GROUP BY invoice)
        SELECT COALESCE((SELECT SUM(sales) FROM filtered), 0)::DOUBLE total_revenue,
          (SELECT COUNT(DISTINCT invoice) FROM filtered)::BIGINT total_transactions,
          COALESCE((SELECT SUM(quantity) FROM filtered), 0)::BIGINT total_units,
          COALESCE((SELECT AVG(order_value) FROM orders), 0)::DOUBLE average_order_value,
          (SELECT COUNT(DISTINCT customer_id) FROM filtered WHERE customer_id IS NOT NULL)::BIGINT total_customers,
          (SELECT COUNT(DISTINCT stock_code) FROM filtered)::BIGINT total_products
    """, params)


def query_sales_trend(con: duckdb.DuckDBPyConnection, filters: SalesFilters | None = None, period: str = "day", table_name: str = "transaksi") -> pl.DataFrame:
    if period not in _PERIODS: raise ValueError(f"Periode tidak valid: {period!r}")
    where, params = _where(filters)
    return _run(con, f"""
        WITH totals AS (
          SELECT date_trunc('{period}', invoice_date) period, SUM(quantity*price)::DOUBLE revenue,
            COUNT(DISTINCT invoice)::BIGINT transactions, SUM(quantity)::BIGINT units_sold
          FROM {_id(table_name)} t {where} GROUP BY 1
        ), lagged AS (SELECT *, LAG(revenue) OVER (ORDER BY period) previous_revenue FROM totals)
        SELECT period, revenue, transactions, units_sold,
          CASE WHEN previous_revenue IS NULL OR previous_revenue=0 THEN NULL
          ELSE ROUND((revenue-previous_revenue)*100.0/previous_revenue, 2) END revenue_growth_pct
        FROM lagged ORDER BY period
    """, params)


def query_top_products(con: duckdb.DuckDBPyConnection, filters: SalesFilters | None = None, limit: int = 10, table_name: str = "transaksi") -> pl.DataFrame:
    if not 1 <= limit <= 1000: raise ValueError("limit harus 1 sampai 1000")
    where, params = _where(filters)
    return _run(con, f"""
        SELECT stock_code, COALESCE(NULLIF(MAX(description), ''), stock_code) description,
          SUM(quantity*price)::DOUBLE revenue, SUM(quantity)::BIGINT units_sold,
          COUNT(DISTINCT invoice)::BIGINT transactions
        FROM {_id(table_name)} t {where} GROUP BY stock_code
        ORDER BY revenue DESC, units_sold DESC LIMIT ?
    """, [*params, limit])


def query_country_sales(con: duckdb.DuckDBPyConnection, filters: SalesFilters | None = None, limit: int = 20, table_name: str = "transaksi") -> pl.DataFrame:
    if not 1 <= limit <= 250: raise ValueError("limit harus 1 sampai 250")
    where, params = _where(filters)
    return _run(con, f"""
        WITH countries AS (SELECT country, SUM(quantity*price)::DOUBLE revenue,
          SUM(quantity)::BIGINT units_sold, COUNT(DISTINCT invoice)::BIGINT transactions
          FROM {_id(table_name)} t {where} GROUP BY country)
        SELECT *, ROUND(revenue*100.0/NULLIF(SUM(revenue) OVER (),0),2) revenue_share_pct
        FROM countries ORDER BY revenue DESC LIMIT ?
    """, [*params, limit])


def query_top_customers(con: duckdb.DuckDBPyConnection, filters: SalesFilters | None = None, limit: int = 20, table_name: str = "transaksi") -> pl.DataFrame:
    if not 1 <= limit <= 1000: raise ValueError("limit harus 1 sampai 1000")
    where, params = _where(filters)
    connector = " AND " if where else "WHERE "
    return _run(con, f"""
        SELECT customer_id, MAX(country) country, SUM(quantity*price)::DOUBLE revenue,
          COUNT(DISTINCT invoice)::BIGINT transactions, SUM(quantity)::BIGINT units_bought,
          MAX(invoice_date) last_purchase
        FROM {_id(table_name)} t {where}{connector}customer_id IS NOT NULL
        GROUP BY customer_id ORDER BY revenue DESC LIMIT ?
    """, [*params, limit])


def query_data_quality(con: duckdb.DuckDBPyConnection, filters: SalesFilters | None = None, table_name: str = "transaksi") -> pl.DataFrame:
    f = filters or SalesFilters(status="all")
    all_rows = SalesFilters(f.start_date, f.end_date, f.countries, f.products, "all")
    where, params = _where(all_rows)
    return _run(con, f"""
        SELECT COUNT(*)::BIGINT total_rows,
          COUNT(*) FILTER (WHERE customer_id IS NULL)::BIGINT missing_customer_id,
          COUNT(*) FILTER (WHERE description IS NULL OR trim(description)='')::BIGINT missing_description,
          COUNT(*) FILTER (WHERE starts_with(upper(invoice),'C'))::BIGINT cancelled_rows,
          COUNT(*) FILTER (WHERE quantity<0)::BIGINT return_rows,
          COUNT(*) FILTER (WHERE quantity=0)::BIGINT zero_quantity_rows,
          COUNT(*) FILTER (WHERE price<=0)::BIGINT invalid_price_rows
        FROM {_id(table_name)} t {where}
    """, params)


def query_transaction_details(con: duckdb.DuckDBPyConnection, filters: SalesFilters | None = None, limit: int = 500, offset: int = 0, table_name: str = "transaksi") -> pl.DataFrame:
    if not 1 <= limit <= 10_000 or offset < 0: raise ValueError("limit/offset tidak valid")
    where, params = _where(filters)
    return _run(con, f"""
        SELECT invoice, stock_code, description, quantity, invoice_date, price,
          (quantity*price)::DOUBLE sales, customer_id, country
        FROM {_id(table_name)} t {where} ORDER BY invoice_date DESC, invoice DESC LIMIT ? OFFSET ?
    """, [*params, limit, offset])


def query_filter_options(con: duckdb.DuckDBPyConnection, table_name: str = "transaksi") -> dict[str, Any]:
    table = _id(table_name)
    min_date, max_date = con.execute(f"SELECT MIN(invoice_date)::DATE, MAX(invoice_date)::DATE FROM {table}").fetchone()
    countries = [x[0] for x in con.execute(f"SELECT DISTINCT country FROM {table} WHERE country IS NOT NULL ORDER BY country").fetchall()]
    product_rows = con.execute(f"""
        SELECT stock_code, COALESCE(NULLIF(MAX(description), ''), stock_code) AS description
        FROM {table}
        WHERE stock_code IS NOT NULL
        GROUP BY stock_code
        ORDER BY COUNT(*) DESC, stock_code
        LIMIT 500
    """).fetchall()
    products = [{"stock_code": row[0], "description": row[1]} for row in product_rows]
    return {
        "min_date": min_date,
        "max_date": max_date,
        "countries": countries,
        "products": products,
    }
