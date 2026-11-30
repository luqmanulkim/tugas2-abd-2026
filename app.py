"""Dashboard interaktif penjualan Online Retail II untuk Phase 3."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.cached_queries import cached_dashboard_queries, cached_filter_options
from src.demo_data import get_demo_parquet_path


st.set_page_config(
    page_title="E-Commerce Sales Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)


STATUS_OPTIONS = {
    "Penjualan valid": "valid",
    "Semua transaksi": "all",
    "Pembatalan": "cancelled",
    "Retur": "return",
    "Data tidak valid": "invalid",
}
PERIOD_OPTIONS = {
    "Harian": "day",
    "Mingguan": "week",
    "Bulanan": "month",
    "Kuartalan": "quarter",
}


def resolve_data_source() -> tuple[Path, str]:
    """Pilih data produksi bila tersedia atau gunakan data demo lokal."""
    project_root = Path(__file__).resolve().parent
    configured_path = os.getenv("DATA_PATH")
    candidates = [
        Path(configured_path).expanduser() if configured_path else None,
        project_root / "data" / "processed" / "online_retail_clean.parquet",
        project_root / "data" / "processed" / "online_retail.parquet",
    ]
    candidates.extend(sorted((project_root / "data" / "processed").glob("*.parquet")))

    for candidate in candidates:
        if candidate and candidate.is_file():
            return candidate.resolve(), "Dataset Parquet"

    return get_demo_parquet_path(), "Data demo bawaan"


def data_version(path: Path) -> str:
    """Buat cache key yang berubah ketika Parquet diperbarui."""
    stat = path.stat()
    return f"{path}:{stat.st_mtime_ns}:{stat.st_size}"


def currency(value: float | int | None) -> str:
    return f"£{(value or 0):,.2f}"


def number(value: float | int | None) -> str:
    return f"{(value or 0):,.0f}"


def frame_to_pandas(frame: Any):
    return frame.to_pandas()


def display_empty_chart(message: str) -> None:
    st.info(message, icon="ℹ️")


def render_overview(trend: Any) -> None:
    st.subheader("Perkembangan pendapatan")
    if trend.is_empty():
        display_empty_chart("Belum ada transaksi yang sesuai dengan filter.")
        return

    chart_data = frame_to_pandas(trend)
    figure = go.Figure()
    figure.add_trace(
        go.Scatter(
            x=chart_data["period"],
            y=chart_data["revenue"],
            mode="lines+markers",
            name="Pendapatan",
            line={"color": "#2563eb", "width": 3},
            fill="tozeroy",
            fillcolor="rgba(37, 99, 235, 0.12)",
            hovertemplate="%{x|%d %b %Y}<br>Pendapatan: £%{y:,.2f}<extra></extra>",
        )
    )
    figure.add_trace(
        go.Bar(
            x=chart_data["period"],
            y=chart_data["transactions"],
            name="Transaksi",
            yaxis="y2",
            marker_color="#10b981",
            opacity=0.55,
            hovertemplate="%{x|%d %b %Y}<br>Transaksi: %{y:,}<extra></extra>",
        )
    )
    figure.update_layout(
        template="plotly_white",
        hovermode="x unified",
        margin={"l": 0, "r": 0, "t": 20, "b": 0},
        legend={"orientation": "h", "y": 1.12},
        yaxis={"title": "Pendapatan (GBP)", "tickprefix": "£"},
        yaxis2={"title": "Transaksi", "overlaying": "y", "side": "right"},
        xaxis={"rangeslider": {"visible": True}},
    )
    st.plotly_chart(figure, width="stretch")

    latest = chart_data.iloc[-1]
    growth = latest["revenue_growth_pct"]
    growth_text = "—" if growth is None or growth != growth else f"{growth:+.2f}%"
    metric_a, metric_b, metric_c = st.columns(3)
    metric_a.metric("Pendapatan periode terakhir", currency(latest["revenue"]))
    metric_b.metric("Pertumbuhan pendapatan", growth_text)
    metric_c.metric("Unit pada periode terakhir", number(latest["units_sold"]))


def render_products(products: Any, details: Any) -> None:
    left, right = st.columns((1.15, 0.85), gap="large")
    with left:
        st.subheader("Produk dengan pendapatan tertinggi")
        if products.is_empty():
            display_empty_chart("Tidak ada data produk untuk ditampilkan.")
        else:
            chart_data = frame_to_pandas(products).sort_values("revenue")
            chart_data["product"] = (
                chart_data["stock_code"].astype(str) + " — " + chart_data["description"].astype(str)
            )
            figure = px.bar(
                chart_data,
                x="revenue",
                y="product",
                orientation="h",
                color="revenue",
                color_continuous_scale="Blues",
                labels={"revenue": "Pendapatan (GBP)", "product": "Produk"},
                hover_data={"units_sold": ":,", "transactions": ":,"},
            )
            figure.update_layout(
                template="plotly_white",
                coloraxis_showscale=False,
                margin={"l": 0, "r": 0, "t": 20, "b": 0},
                xaxis_tickprefix="£",
            )
            st.plotly_chart(figure, width="stretch")

    with right:
        st.subheader("Distribusi nilai baris transaksi")
        if details.is_empty():
            display_empty_chart("Tidak ada transaksi untuk dianalisis.")
        else:
            chart_data = frame_to_pandas(details)
            country_count = chart_data["country"].nunique()
            color_column = "country" if country_count <= 8 else None
            figure = px.box(
                chart_data,
                x="country",
                y="sales",
                color=color_column,
                points=False,
                labels={"country": "Negara", "sales": "Nilai transaksi (GBP)"},
            )
            figure.update_layout(
                template="plotly_white",
                showlegend=False,
                margin={"l": 0, "r": 0, "t": 20, "b": 0},
                yaxis_tickprefix="£",
            )
            st.plotly_chart(figure, width="stretch")


def render_country_customers(countries: Any, customers: Any) -> None:
    left, right = st.columns(2, gap="large")
    with left:
        st.subheader("Kontribusi pendapatan per negara")
        if countries.is_empty():
            display_empty_chart("Tidak ada data negara untuk ditampilkan.")
        else:
            chart_data = frame_to_pandas(countries).sort_values("revenue")
            figure = px.bar(
                chart_data,
                x="revenue",
                y="country",
                orientation="h",
                text="revenue_share_pct",
                color="revenue_share_pct",
                color_continuous_scale="Teal",
                labels={"revenue": "Pendapatan (GBP)", "country": "Negara"},
                hover_data={"transactions": ":,", "units_sold": ":,"},
            )
            figure.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
            figure.update_layout(
                template="plotly_white",
                coloraxis_showscale=False,
                margin={"l": 0, "r": 20, "t": 20, "b": 0},
                xaxis_tickprefix="£",
            )
            st.plotly_chart(figure, width="stretch")

    with right:
        st.subheader("Pelanggan bernilai tinggi")
        if customers.is_empty():
            display_empty_chart("Tidak ada pelanggan dengan ID yang tersedia.")
        else:
            chart_data = frame_to_pandas(customers)
            figure = px.scatter(
                chart_data,
                x="transactions",
                y="revenue",
                size="units_bought",
                color="country",
                hover_name="customer_id",
                size_max=42,
                labels={"transactions": "Jumlah transaksi", "revenue": "Pendapatan (GBP)"},
                hover_data={"units_bought": ":,", "last_purchase": True},
            )
            figure.update_layout(
                template="plotly_white",
                legend_title="Negara",
                margin={"l": 0, "r": 0, "t": 20, "b": 0},
                yaxis_tickprefix="£",
            )
            st.plotly_chart(figure, width="stretch")


def render_quality_and_details(quality: Any, details: Any) -> None:
    st.subheader("Kualitas data pada ruang lingkup filter")
    quality_row = quality.row(0, named=True)
    metrics = st.columns(5)
    metrics[0].metric("Total baris", number(quality_row["total_rows"]))
    metrics[1].metric("Customer ID kosong", number(quality_row["missing_customer_id"]))
    metrics[2].metric("Pembatalan", number(quality_row["cancelled_rows"]))
    metrics[3].metric("Retur", number(quality_row["return_rows"]))
    metrics[4].metric("Harga tidak valid", number(quality_row["invalid_price_rows"]))

    st.subheader("Detail transaksi")
    st.caption("Tabel dibatasi sesuai pilihan jumlah baris di sidebar agar dashboard tetap responsif.")
    details_table = details.to_pandas()
    st.dataframe(details_table, width="stretch", hide_index=True)
    st.download_button(
        "Unduh transaksi terfilter (CSV)",
        data=details.write_csv().encode("utf-8"),
        file_name="transaksi_terfilter.csv",
        mime="text/csv",
    )


def main() -> None:
    st.markdown(
        """
        <style>
        .block-container {padding-top: 2rem; padding-bottom: 2rem;}
        [data-testid="stMetricValue"] {font-size: 1.65rem;}
        </style>
        """,
        unsafe_allow_html=True,
    )

    parquet_path, source_label = resolve_data_source()
    version = data_version(parquet_path)

    try:
        options = cached_filter_options(str(parquet_path), version)
    except Exception as error:
        st.error(f"Dataset tidak dapat dibaca: {error}")
        st.info(
            "Pastikan Parquet memiliki kolom invoice, stock_code, description, quantity, "
            "invoice_date, price, customer_id, dan country."
        )
        st.stop()

    st.title("📊 E-Commerce Sales Analytics")
    st.caption(
        "Eksplorasi transaksi Online Retail II dengan DuckDB, Polars, Streamlit, dan Plotly."
    )

    with st.sidebar:
        st.header("Filter analisis")
        st.caption(f"Sumber aktif: **{source_label}**")
        selected_dates = st.date_input(
            "Rentang tanggal",
            value=(options["min_date"], options["max_date"]),
            min_value=options["min_date"],
            max_value=options["max_date"],
        )
        if isinstance(selected_dates, tuple) and len(selected_dates) == 2:
            start_date, end_date = selected_dates
        else:
            start_date = end_date = selected_dates

        selected_countries = st.multiselect(
            "Negara",
            options=options["countries"],
            placeholder="Kosongkan untuk semua negara",
        )
        product_labels = {
            product["stock_code"]: f"{product['stock_code']} — {product['description']}"
            for product in options["products"]
        }
        selected_products = st.multiselect(
            "Produk",
            options=list(product_labels),
            format_func=product_labels.get,
            placeholder="Kosongkan untuk semua produk",
        )
        selected_status_label = st.selectbox("Status transaksi", options=list(STATUS_OPTIONS))
        selected_period_label = st.selectbox("Agregasi tren", options=list(PERIOD_OPTIONS), index=2)
        top_limit = st.slider("Jumlah entitas pada grafik", min_value=5, max_value=25, value=10)
        detail_limit = st.select_slider("Baris tabel transaksi", options=[100, 250, 500, 1_000], value=500)
        if st.button("Muat ulang data", width="stretch"):
            cached_filter_options.clear()
            cached_dashboard_queries.clear()
            st.rerun()

    try:
        dashboard = cached_dashboard_queries(
            str(parquet_path),
            start_date=start_date,
            end_date=end_date,
            countries=tuple(selected_countries),
            products=tuple(selected_products),
            status=STATUS_OPTIONS[selected_status_label],
            period=PERIOD_OPTIONS[selected_period_label],
            product_limit=top_limit,
            country_limit=top_limit,
            customer_limit=top_limit,
            detail_limit=detail_limit,
            data_version=version,
        )
    except Exception as error:
        st.error(f"Kueri dashboard gagal dijalankan: {error}")
        st.stop()

    kpi = dashboard["kpi"].row(0, named=True)
    kpi_columns = st.columns(4)
    kpi_columns[0].metric("Total pendapatan", currency(kpi["total_revenue"]))
    kpi_columns[1].metric("Total transaksi", number(kpi["total_transactions"]))
    kpi_columns[2].metric("Total unit terjual", number(kpi["total_units"]))
    kpi_columns[3].metric("Average order value", currency(kpi["average_order_value"]))
    st.caption(
        f"{number(kpi['total_customers'])} pelanggan teridentifikasi · "
        f"{number(kpi['total_products'])} produk · Pembaruan cache maksimal setiap 15 menit."
    )

    tab_overview, tab_products, tab_country, tab_details = st.tabs(
        [
            "📈 Ringkasan penjualan",
            "📦 Performa produk",
            "🌍 Negara & pelanggan",
            "🔎 Detail & kualitas data",
        ]
    )
    with tab_overview:
        render_overview(dashboard["trend"])
    with tab_products:
        render_products(dashboard["products"], dashboard["details"])
    with tab_country:
        render_country_customers(dashboard["countries"], dashboard["customers"])
    with tab_details:
        render_quality_and_details(dashboard["quality"], dashboard["details"])


if __name__ == "__main__":
    main()
