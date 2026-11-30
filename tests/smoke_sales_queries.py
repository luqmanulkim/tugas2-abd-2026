"""Smoke test tanpa dependency test tambahan: jalankan dengan python file ini."""

from datetime import date

import duckdb

from src.sales_queries import *  # noqa: F403


con = duckdb.connect()
con.execute("""
    CREATE TABLE transaksi AS SELECT * FROM (VALUES
      ('100','A','Alpha',2,TIMESTAMP '2010-01-01 10:00',10.0,'C1','UK'),
      ('100','B','Beta',1,TIMESTAMP '2010-01-01 10:00',5.0,'C1','UK'),
      ('101','A','Alpha',3,TIMESTAMP '2010-02-01 10:00',10.0,'C2','France'),
      ('C102','A','Alpha',-1,TIMESTAMP '2010-02-02 10:00',10.0,'C2','France'),
      ('103','C',NULL,1,TIMESTAMP '2010-02-03 10:00',0.0,NULL,'UK')
    ) t(invoice,stock_code,description,quantity,invoice_date,price,customer_id,country)
""")
validate_schema(con)  # noqa: F405
kpi = query_kpi(con).row(0, named=True)  # noqa: F405
assert kpi["total_revenue"] == 55 and kpi["average_order_value"] == 27.5
filters = SalesFilters(date(2010, 2, 1), date(2010, 2, 1), ("France",))  # noqa: F405
assert query_kpi(con, filters)["total_revenue"][0] == 30  # noqa: F405
assert query_sales_trend(con, period="month").height == 2  # noqa: F405
assert query_top_products(con)["stock_code"][0] == "A"  # noqa: F405
assert query_country_sales(con)["country"][0] == "France"  # noqa: F405
assert query_top_customers(con)["customer_id"][0] == "C2"  # noqa: F405
assert query_transaction_details(con, filters).height == 1  # noqa: F405
quality = query_data_quality(con).row(0, named=True)  # noqa: F405
assert quality["total_rows"] == 5 and quality["cancelled_rows"] == 1
print("Semua smoke test backend lulus.")
