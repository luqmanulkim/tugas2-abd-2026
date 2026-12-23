"""Visualisasi interaktif untuk tab penjualan, produk dan pelanggan."""

from __future__ import annotations

from datetime import date, timedelta
from html import escape
from math import ceil, floor, log10
from typing import Any

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.kios_ui import BULAN, currency, leaderboard, number, periode, section, stats, tanggal

INK = "#28223c"
BLUE = "#305cd9"
MINT = "#61d6b0"
PALETTE = [BLUE, "#f36d53", "#11a779", "#9661c9", "#e49c13", "#298dc1", "#d7558d", "#5f923c"]


def _plot(fig: go.Figure, height: int, key: str) -> None:
    fig.update_layout(
        template="plotly_white",
        autosize=True,
        height=height,
        font=dict(family="Nunito, sans-serif", size=12, color=INK),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=4, r=10, t=10, b=4),
        hoverlabel=dict(
            bgcolor="#fff8e2",
            bordercolor=INK,
            font=dict(family="Nunito, sans-serif", color=INK, size=13),
        ),
    )
    for axis in (fig.update_xaxes, fig.update_yaxes):
        axis(
            automargin=True,
            zerolinecolor="#a99787",
            tickfont_color="#564e62",
            gridcolor="#ded7c8",
            griddash="dot",
            title_font_size=13,
        )
    st.plotly_chart(
        fig,
        theme=None,
        key=key,
        width="stretch",
        config={
            "displaylogo": False,
            "scrollZoom": False,
            "responsive": True,
            "modeBarButtonsToRemove": ["lasso2d", "select2d"],
        },
    )


def _step(max_count: int) -> int:
    """Pilih jarak penanda yang bulat pada sumbu jumlah transaksi."""
    base = 10 ** max(0, floor(log10(max(max_count / 4, 1))))
    return next(ceil(n * base) for n in (1, 2, 2.5, 5, 10) if n * base >= max_count / 4)


def _as_date(value: Any) -> date:
    return value.date() if hasattr(value, "date") else value


def _tick(day: date, period: str) -> str:
    if period == "quarter":
        return f"Q{(day.month - 1) // 3 + 1} {day.year}"
    if period == "month":
        return f"{BULAN[day.month - 1]} '{day.year % 100:02d}"
    return f"{day.day} {BULAN[day.month - 1]}"


def render_overview(
    data: dict[str, Any], period: str, label: str, start_date: date, end_date: date
) -> None:
    trend = data["trend"]
    if trend.is_empty():
        st.info("Tidak ada transaksi yang sesuai. Coba perluas rentang tanggal atau atur ulang filter.")
        return
    dates = [_as_date(day) for day in trend["period"]]
    labels = [tanggal(max(day, start_date)) for day in dates]
    left, right = st.columns([1.88, 1], gap="small")
    with left, st.container(key="panel_trend"):
        section("Tren penjualan", "bars", label)
        fig = go.Figure()
        fig.add_trace(
            go.Bar(
                x=dates,
                y=trend["transactions"].to_list(),
                name="Transaksi",
                marker=dict(color=MINT, line=dict(width=1.3, color="#217c68")),
                yaxis="y2",
                customdata=labels,
                hovertemplate="%{customdata}<br>Transaksi · %{y:,.0f}<extra></extra>",
            )
        )
        fig.add_trace(
            go.Scatter(
                x=dates,
                y=trend["revenue"].to_list(),
                name="Pendapatan",
                mode="lines+markers" if len(dates) <= 60 else "lines",
                line=dict(color=BLUE, width=3),
                customdata=labels,
                zorder=5,
                marker=dict(symbol="square", size=8, color="#fffef7", line=dict(width=2.5, color=BLUE)),
                hovertemplate="%{customdata}<br>Pendapatan · £%{y:,.2f}<extra></extra>",
            )
        )
        # Plot the bars behind the line. Use a single grid for the two scales.
        fig.update_layout(
            hovermode="x",
            bargap=0.43,
            dragmode="zoom",
            legend=dict(
                orientation="h",
                x=0,
                y=1.04,
                yanchor="bottom",
                traceorder="reversed",
                font_size=13,
                bgcolor="rgba(0,0,0,0)",
            ),
            yaxis=dict(tickprefix="£", rangemode="tozero", nticks=6, side="left"),
            yaxis2=dict(
                side="right",
                overlaying="y",
                showgrid=False,
                rangemode="tozero",
                tickmode="linear",
                tick0=0,
                dtick=_step(trend["transactions"].max()),
            ),
        )
        stride = max(1, (len(dates) + 6) // 7)
        # A single period has no time interval to infer for the width of its bar.
        if len(dates) == 1:
            fig.data[0].width = 12 * 60 * 60 * 1000
        fig.update_xaxes(
            type="date",
            showgrid=False,
            tickvals=dates[::stride],
            ticktext=[_tick(day, period) for day in dates[::stride]],
            rangeslider=dict(
                visible=len(dates) > 1,
                thickness=0.082,
                bgcolor="#fff0c9",
                bordercolor="#b5a78f",
                borderwidth=1,
            ),
        )
        _plot(fig, 307, "tren")
    with right, st.container(key="panel_leaders"):
        leaderboard(data["products"])

    latest = trend.row(-1, named=True)
    growth = latest["revenue_growth_pct"]
    last_start = max(dates[-1], start_date)
    # Do not label the last available month with a later, empty month.
    if period in ("day", "week"):
        next_start = dates[-1] + timedelta(days=1 if period == "day" else 7)
    else:
        index = dates[-1].month - 1 + (1 if period == "month" else 3)
        next_start = date(dates[-1].year + index // 12, index % 12 + 1, 1)
    last_end = min(end_date, next_start - timedelta(days=1))
    partial = (
        " · periode belum penuh"
        if last_start > dates[-1] or last_end < next_start - timedelta(days=1)
        else ""
    )
    stats(
        [
            ("Pendapatan", currency(latest["revenue"])),
            ("Perubahan dari periode sebelumnya", "—" if growth is None else f"{growth:+.2f}%"),
            ("Jumlah unit", number(latest["units_sold"])),
        ],
        f"Periode terakhir · {periode(last_start, last_end)}{partial}",
    )


def _ranked(frame: Any, products: bool) -> None:
    if frame.is_empty():
        st.caption("Tidak ada data untuk pilihan ini.")
        return
    rows = frame.to_dicts()[::-1]
    values, labels, titles = [], [], []
    for row in rows:
        code = row["stock_code"] if products else row["country"]
        name = str(row["description"] if products else row["country"] or "Tanpa negara")
        name = name or "Tanpa nama"
        titles.append(escape(f"{code} · {name}" if products else name))
        short = name[:16].rstrip() + "…" if len(name) > 17 else name
        labels.append(escape(short.title() if products else short))
        values.append(row["revenue"])
    fig = go.Figure(
        go.Bar(
            x=values,
            y=list(range(len(rows))),
            orientation="h",
            marker_line_width=1.5,
            marker_line_color="#29478d" if products else "#24765e",
            marker_color="#729cf5" if products else MINT,
            customdata=[
                [title, number(r["transactions"]), number(r["units_sold"])]
                for title, r in zip(titles, rows)
            ],
            text=None
            if products
            else [
                f"{r['revenue_share_pct']:.1f}%" if r["revenue_share_pct"] is not None else "—"
                for r in rows
            ],
            textposition="auto",
            textfont_size=12,
            hovertemplate=(
                "%{customdata[0]}<br>Pendapatan · £%{x:,.2f}<br>Transaksi · %{customdata[1]}"
                "<br>Unit · %{customdata[2]}<extra></extra>"
            ),
        )
    )
    fig.update_layout(bargap=0.36)
    fig.update_yaxes(showgrid=False, zeroline=False, tickvals=list(range(len(rows))), ticktext=labels)
    fig.update_xaxes(tickprefix="£", nticks=5)
    _plot(fig, max(318, len(rows) * 32 + 40), "peringkat_produk" if products else "peringkat_negara")


def render_products(products: Any, details: Any) -> None:
    left, right = st.columns(2, gap="small")
    with left, st.container(key="panel_products"):
        section("Pendapatan per produk", "box")
        _ranked(products, True)
    with right, st.container(key="panel_distribution"):
        section("Sebaran nilai transaksi", "receipt")
        if details.is_empty():
            st.caption("Tidak ada transaksi untuk pilihan ini.")
            return
        frame = details.to_pandas()
        fig = px.box(
            frame,
            x="country",
            y="sales",
            points=False,
            color="country",
            labels={"country": "Negara", "sales": "Nilai baris (GBP)"},
            color_discrete_sequence=PALETTE,
        )
        fig.update_layout(showlegend=False)
        fig.update_yaxes(tickprefix="£", title=None)
        fig.update_xaxes(title=None, showgrid=False)
        _plot(fig, 330, "distribusi")
        st.caption(f"Nilai per baris dari {number(details.height)} baris terbaru di tabel transaksi.")


def render_country_customers(countries: Any, customers: Any) -> None:
    left, right = st.columns(2, gap="small")
    with left, st.container(key="panel_countries"):
        section("Kontribusi negara", "globe")
        _ranked(countries, False)
    with right, st.container(key="panel_customers"):
        section("Pelanggan teratas", "bag")
        if customers.is_empty():
            st.caption("Tidak ada ID pelanggan untuk pilihan ini.")
            return
        frame = customers.to_pandas()
        frame["country"] = frame["country"].fillna("Tanpa negara")
        frame["volume"] = frame["units_bought"].fillna(0).abs().clip(lower=1)
        fig = px.scatter(
            frame,
            x="transactions",
            y="revenue",
            size="volume",
            color="country",
            hover_name="customer_id",
            size_max=36,
            color_discrete_sequence=PALETTE,
            labels={
                "transactions": "Jumlah transaksi",
                "revenue": "Pendapatan",
                "country": "Negara",
                "units_bought": "Unit",
                "last_purchase": "Terakhir",
            },
            hover_data={"volume": False, "units_bought": ":,", "last_purchase": True},
        )
        fig.update_traces(marker_line_width=1.4, marker_line_color=INK, marker_opacity=0.82)
        fig.update_layout(legend=dict(title=None, orientation="h", y=-0.22))
        fig.update_yaxes(tickprefix="£", title=None)
        _plot(fig, 372, "pelanggan")
        if (frame["units_bought"] < 0).any():
            st.caption(
                "Ukuran lingkaran menunjukkan jumlah unit tanpa tanda minus. Arahkan kursor untuk melihat nilai aslinya."
            )
        else:
            st.caption("Semakin besar lingkaran, semakin banyak unit yang dibeli pelanggan.")
