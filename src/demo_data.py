"""Data demo kecil untuk menjalankan dashboard tanpa dataset produksi."""

from __future__ import annotations

from datetime import datetime, timedelta
from pathlib import Path
import tempfile

import numpy as np
import polars as pl


DEMO_FILE_NAME = "online_retail_demo.parquet"


def get_demo_parquet_path() -> Path:
    """Buat Parquet demo di direktori temporary, hanya jika belum ada."""
    demo_path = Path(tempfile.gettempdir()) / DEMO_FILE_NAME
    if not demo_path.exists():
        _build_demo_dataset().write_parquet(demo_path, compression="zstd")
    return demo_path


def _build_demo_dataset(row_count: int = 24_000) -> pl.DataFrame:
    """Buat transaksi sintetis deterministik dengan bentuk Online Retail II."""
    generator = np.random.default_rng(2026)
    products = [
        ("85123A", "WHITE HANGING HEART T-LIGHT HOLDER", 2.95),
        ("22423", "REGENCY CAKESTAND 3 TIER", 12.75),
        ("85099B", "JUMBO BAG RED RETROSPOT", 1.95),
        ("47566", "PARTY BUNTING", 4.95),
        ("84879", "ASSORTED COLOUR BIRD ORNAMENT", 1.69),
        ("20725", "LUNCH BAG RED RETROSPOT", 1.65),
        ("POST", "POSTAGE", 18.0),
        ("22386", "JUMBO BAG PINK POLKADOT", 1.95),
        ("22720", "SET OF 3 CAKE TINS PANTRY DESIGN", 4.25),
        ("23298", "SPOTTY BUNTING", 4.95),
    ]
    countries = ["United Kingdom", "France", "Germany", "Netherlands", "EIRE", "Spain", "Belgium"]
    product_index = generator.integers(0, len(products), size=row_count)
    order_index = np.arange(row_count) // 3
    start = datetime(2010, 12, 1, 8, 0)
    day_offsets = generator.integers(0, 374, size=row_count)
    hour_offsets = generator.integers(0, 10, size=row_count)
    timestamps = [
        start + timedelta(days=int(day), hours=int(hour))
        for day, hour in zip(day_offsets, hour_offsets, strict=True)
    ]

    invoice = [f"{100000 + order}" for order in order_index]
    quantity = generator.integers(1, 15, size=row_count).tolist()
    price = [round(products[index][2] * generator.uniform(0.9, 1.25), 2) for index in product_index]
    description = [products[index][1] for index in product_index]
    customer_id = [f"{12000 + customer}" for customer in generator.integers(0, 1_600, size=row_count)]

    cancelled_index = generator.choice(row_count, size=row_count // 80, replace=False)
    returned_index = generator.choice(row_count, size=row_count // 60, replace=False)
    invalid_index = generator.choice(row_count, size=row_count // 100, replace=False)
    missing_customer_index = generator.choice(row_count, size=row_count // 45, replace=False)
    missing_description_index = generator.choice(row_count, size=row_count // 120, replace=False)
    for index in cancelled_index:
        invoice[index] = f"C{invoice[index]}"
        quantity[index] = -quantity[index]
    for index in returned_index:
        quantity[index] = -quantity[index]
    for index in invalid_index:
        price[index] = 0.0
    for index in missing_customer_index:
        customer_id[index] = None
    for index in missing_description_index:
        description[index] = None

    return pl.DataFrame(
        {
            "invoice": invoice,
            "stock_code": [products[index][0] for index in product_index],
            "description": description,
            "quantity": quantity,
            "invoice_date": timestamps,
            "price": price,
            "customer_id": customer_id,
            "country": [countries[index] for index in generator.integers(0, len(countries), size=row_count)],
        }
    )
