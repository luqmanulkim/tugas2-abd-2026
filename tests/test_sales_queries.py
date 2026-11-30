from datetime import date

import duckdb
import pytest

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
    validate_schema,
)


@pytest.fixture()
def con():
    connection = duckdb.connect()
    connection.execute("""
        CREATE TABLE transaksi AS SELECT * FROM (VALUES
          ('100', 'A', 'Alpha', 2, TIMESTAMP '2010-01-01 10:00', 10.0, 'C1', 'UK'),
          ('100', 'B', 'Beta', 1, TIMESTAMP '2010-01-01 10:00', 5.0, 'C1', 'UK'),
          ('101', 'A', 'Alpha', 3, TIMESTAMP '2010-02-01 10:00', 10.0, 'C2', 'France'),
          ('C102', 'A', 'Alpha', -1, TIMESTAMP '2010-02-02 10:00', 10.0, 'C2', 'France'),
          ('103', 'C', NULL, 1, TIMESTAMP '2010-02-03 10:00', 0.0, NULL, 'UK')
        ) t(invoice, stock_code, description, quantity, invoice_date, price, customer_id, country)
    """)
    yield connection
    connection.close()


def test_kpi_only_counts_valid_sales(con):
    result = query_kpi(con).row(0, named=True)
    assert result["total_revenue"] == 55.0
    assert result["total_transactions"] == 2
    assert result["total_units"] == 6
    assert result["average_order_value"] == 27.5


def test_filters_are_applied_to_every_query(con):
    filters = SalesFilters(
        start_date=date(2010, 2, 1),
        end_date=date(2010, 2, 1),
        countries=("France",),
    )
    assert query_kpi(con, filters)["total_revenue"][0] == 30.0
    assert query_transaction_details(con, filters).height == 1


def test_analytic_queries_return_expected_leaders(con):
    assert query_top_products(con)["stock_code"][0] == "A"
    assert query_country_sales(con)["country"][0] == "France"
    assert query_top_customers(con)["customer_id"][0] == "C2"
    assert query_sales_trend(con, period="month").height == 2


def test_quality_includes_invalid_and_cancelled_rows(con):
    quality = query_data_quality(con).row(0, named=True)
    assert quality["total_rows"] == 5
    assert quality["cancelled_rows"] == 1
    assert quality["missing_customer_id"] == 1
    assert quality["invalid_price_rows"] == 1


def test_filter_options_include_product_labels(con):
    options = query_filter_options(con)
    assert options["countries"] == ["France", "UK"]
    assert {product["stock_code"] for product in options["products"]} == {"A", "B", "C"}


def test_validation_rejects_bad_schema_and_inputs(con):
    validate_schema(con)
    with pytest.raises(ValueError):
        query_sales_trend(con, period="hour; DROP TABLE transaksi")
    with pytest.raises(ValueError):
        query_top_products(con, limit=0)
