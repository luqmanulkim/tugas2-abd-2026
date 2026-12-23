"""Kios Piksel | Analitik penjualan Online Retail II, tim HaMaDi."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import streamlit as st

from src.cached_queries import cached_dashboard_queries, cached_filter_options
from src.demo_data import get_demo_parquet_path
from src.kios_charts import render_country_customers, render_overview, render_products
from src.kios_ui import (
    TITLE,
    apply_style,
    filter_title,
    footer,
    icon,
    masthead,
    number,
    scorecards,
    section,
    stats,
)

st.set_page_config(page_title=TITLE, page_icon="🏪", layout="wide", initial_sidebar_state="auto")

STATUS_OPTIONS = {
    "Penjualan valid": "valid",
    "Semua transaksi": "all",
    "Pembatalan": "cancelled",
    "Retur": "return",
    "Data tidak valid": "invalid",
}
PERIOD_OPTIONS = {"Harian": "day", "Mingguan": "week", "Bulanan": "month", "Kuartalan": "quarter"}


def resolve_data_source() -> tuple[Path, bool]:
    """Utamakan DATA_PATH dan data produksi sebelum membuat data demo lokal."""
    folder = Path(__file__).resolve().parent / "data" / "processed"
    configured = os.getenv("DATA_PATH")
    choices = [Path(configured).expanduser()] if configured else []
    choices += [folder / "online_retail_clean.parquet", folder / "online_retail.parquet"]
    for candidate in [*choices, *sorted(folder.glob("*.parquet"))]:
        if candidate.is_file():
            return candidate.resolve(), False
    return get_demo_parquet_path(), True


def reset_filters(first, last) -> None:
    """Perbarui nilai widget di browser dan di sesi Streamlit secara bersamaan."""
    st.session_state.update(
        {
            "dates": (first, last),
            "countries": [],
            "products": [],
            "status": "Penjualan valid",
            "period": "Bulanan",
            "limit": 10,
            "rows": 500,
        }
    )


def reload_data() -> None:
    cached_filter_options.clear()
    cached_dashboard_queries.clear()


def filters(options: dict[str, Any]) -> dict[str, Any]:
    filter_title()
    dates = st.date_input(
        "Rentang tanggal",
        value=(options["min_date"], options["max_date"]),
        min_value=options["min_date"],
        max_value=options["max_date"],
        format="DD/MM/YYYY",
        key="dates",
    )
    countries = st.multiselect(
        "Negara", options["countries"], placeholder="Semua negara", key="countries"
    )
    products = {p["stock_code"]: f"{p['stock_code']} — {p['description']}" for p in options["products"]}
    selected = st.multiselect(
        "Produk", list(products), format_func=products.get, placeholder="Semua produk", key="products"
    )
    status = st.selectbox("Status transaksi", list(STATUS_OPTIONS), key="status")
    st.html('<div class="display-heading">Tampilan</div>')
    period = st.selectbox("Interval grafik", list(PERIOD_OPTIONS), index=2, key="period")
    limit = st.slider("Batas peringkat", 5, 25, 10, key="limit")
    rows = st.select_slider("Baris tabel transaksi", [100, 250, 500, 1_000], value=500, key="rows")
    st.button(
        "Atur ulang filter",
        icon=":material/restart_alt:",
        type="primary",
        key="reset",
        on_click=reset_filters,
        args=(options["min_date"], options["max_date"]),
        width="stretch",
    )
    st.button(
        "Muat ulang data", icon=":material/refresh:", key="reload", on_click=reload_data, width="stretch"
    )
    st.html(f'<div class="lives" aria-hidden="true">{icon("heart") * 3}</div>')
    if not isinstance(dates, (list, tuple)) or len(dates) != 2:
        st.caption("Pilih tanggal awal dan tanggal akhir.")
        return {}
    return dict(
        start_date=dates[0],
        end_date=dates[1],
        countries=tuple(countries),
        products=tuple(selected),
        status=STATUS_OPTIONS[status],
        period=PERIOD_OPTIONS[period],
        product_limit=limit,
        country_limit=limit,
        customer_limit=limit,
        detail_limit=rows,
    )


def render_details(quality: Any, details: Any) -> None:
    q = quality.row(0, named=True)
    with st.container(key="panel_quality"):
        section("Kualitas data", "book")
        stats(
            [
                (label, number(q[field]))
                for label, field in [
                    ("Total baris", "total_rows"),
                    ("ID pelanggan kosong", "missing_customer_id"),
                    ("Pembatalan", "cancelled_rows"),
                    ("Retur", "return_rows"),
                    ("Harga tidak valid", "invalid_price_rows"),
                ]
            ]
        )
        st.caption(
            "Pemeriksaan mencakup semua status transaksi sesuai tanggal, negara, dan produk yang dipilih."
        )
    with st.container(key="panel_details"):
        section("Detail transaksi", "receipt")
        if details.is_empty():
            st.caption("Tidak ada transaksi yang sesuai dengan filter.")
            return
        st.dataframe(
            details.to_pandas(),
            width="stretch",
            hide_index=True,
            column_config={
                "invoice": "Faktur",
                "stock_code": "Kode",
                "description": "Produk",
                "quantity": "Unit",
                "invoice_date": "Waktu transaksi",
                "country": "Negara",
                "price": st.column_config.NumberColumn("Harga", format="£%.2f"),
                "sales": st.column_config.NumberColumn("Nilai", format="£%.2f"),
                "customer_id": "ID pelanggan",
            },
        )
        st.caption(
            f"Tabel dan CSV memuat {number(details.height)} baris terbaru sesuai filter dan batas baris."
        )
        st.download_button(
            "Unduh transaksi (CSV)",
            data=details.write_csv().encode("utf-8"),
            file_name="transaksi_terfilter.csv",
            mime="text/csv",
            icon=":material/download:",
        )


def main() -> None:
    apply_style()
    try:
        path, demo = resolve_data_source()
        info = path.stat()
        version = f"{path}:{info.st_mtime_ns}:{info.st_size}"
        options = cached_filter_options(str(path), version)
    except Exception as error:
        st.error(f"Dataset tidak dapat dibaca. {error}")
        st.info(
            "Periksa kolom invoice, stock_code, description, quantity, invoice_date, price, customer_id, dan country."
        )
        return
    if not options["min_date"] or not options["max_date"]:
        st.info("Data belum memiliki tanggal transaksi yang dapat ditampilkan.")
        return
    with st.sidebar:
        params = filters(options)
    if not params:
        st.info("Lengkapi rentang tanggal pada filter untuk menampilkan penjualan.")
        return

    start, end = params["start_date"], params["end_date"]
    masthead(demo, start, end)
    try:
        data = cached_dashboard_queries(str(path), **params, data_version=version)
    except Exception as error:
        st.error(f"Kueri dashboard gagal dijalankan. {error}")
        return

    kpi = data["kpi"].row(0, named=True)
    scorecards(kpi, params["status"] == "valid")
    overview, products, country, details = st.tabs(
        ["Ringkasan", "Produk", "Negara & pelanggan", "Detail transaksi"]
    )
    with overview:
        render_overview(data, params["period"], st.session_state.period, start, end)
    with products:
        render_products(data["products"], data["details"])
    with country:
        render_country_customers(data["countries"], data["customers"])
    with details:
        render_details(data["quality"], data["details"])
    footer(kpi, st.session_state.status, demo)


if __name__ == "__main__":
    main()
