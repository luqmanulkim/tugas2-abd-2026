"""Komponen tampilan Kios Piksel. Seluruh aset disertakan untuk penggunaan luring."""

from __future__ import annotations

from base64 import b64encode
from datetime import date
from functools import lru_cache
from html import escape
from pathlib import Path
from typing import Any

import streamlit as st

ASSETS = Path(__file__).resolve().parents[1] / "assets"
BULAN = ("Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des")
TITLE = "Kios Piksel — Dashboard Penjualan Online Retail II"


def currency(value: float | int | None) -> str:
    return f"£{(value or 0):,.2f}"


def number(value: float | int | None) -> str:
    return f"{(value or 0):,.0f}"


def tanggal(value: date) -> str:
    return f"{value.day} {BULAN[value.month - 1]} {value.year}"


def periode(start: date, end: date) -> str:
    return tanggal(start) if start == end else f"{tanggal(start)} – {tanggal(end)}"


@lru_cache(maxsize=1)
def _style() -> str:
    # Aset lokal disematkan sehingga Docker dan Streamlit tidak perlu server statis.
    rules = []
    for font in sorted((ASSETS / "fonts").glob("*.woff2")):
        name = "Jersey" if font.name.startswith("jersey") else "Nunito"
        weight = font.stem.split("-")[-2]
        data = b64encode(font.read_bytes()).decode("ascii")
        rules.append(
            f"@font-face{{font-family:{name};font-weight:{weight};font-display:swap;"
            f"src:url(data:font/woff2;base64,{data}) format('woff2')}}"
        )
    rules.append(":root{")
    for sprite in sorted(ASSETS.glob("*.svg")):
        data = b64encode(sprite.read_bytes()).decode("ascii")
        rules.append(f"--px-{sprite.stem}:url(data:image/svg+xml;base64,{data});")
    rules.append("}")
    rules.append((ASSETS / "kios.css").read_text(encoding="utf-8"))
    return "".join(rules)


def apply_style() -> None:
    st.html(f"<style>{_style()}</style>")


def icon(name: str) -> str:
    return f'<span class="sprite" aria-hidden="true" style="background-image:var(--px-{name})"></span>'


def masthead(demo: bool, start: date, end: date) -> None:
    source = "Data demo" if demo else "Data Parquet"
    st.html(f"""
    <header class="masthead">
      <div class="team">{icon("pad")} HaMaDi</div>
      <div class="period">{icon("calendar")}{periode(start, end)}</div>
      <div class="source {"demo" if demo else ""}">{source}</div>
    </header>
    <div class="banner">
      <div class="sky" aria-hidden="true">
        <i></i><i></i><i></i><i></i><i></i>
        <div class="hills"></div><div class="scene"></div><div class="ground"></div>
      </div>
      <div class="title-block">
        <h1><span class="visually-hidden">Kios Piksel</span></h1>
        <div>Dashboard Penjualan Online Retail II</div>
      </div>
    </div>""")


def filter_title() -> None:
    st.html(f'<div class="filter-title">{icon("filter")}Filter data</div>')


def section(title: str, sprite: str, aside: str = "") -> None:
    st.html(
        f'<div class="panel-title">{icon(sprite)}<h2>{escape(title)}</h2>'
        f'<span class="panel-side">{escape(aside)}</span></div>'
    )


def scorecards(kpi: dict[str, Any], valid: bool) -> None:
    items = [
        ("coins", "Pendapatan", currency(kpi["total_revenue"])),
        ("receipt", "Transaksi", number(kpi["total_transactions"])),
        ("box", "Unit terjual" if valid else "Jumlah unit", number(kpi["total_units"])),
        ("bag", "Rata-rata per pesanan", currency(kpi["average_order_value"])),
    ]
    cards = []
    for name, label, value in items:
        cards.append(
            f'<div class="score {name}"><div>{icon(name)}{label}</div>'
            f'<strong style="--chars:{len(value)}">{value}</strong></div>'
        )
    st.html('<div class="scores">' + "".join(cards) + "</div>")


def leaderboard(products: Any) -> None:
    section("Produk teratas", "cup")
    if products.is_empty():
        st.caption("Tidak ada produk untuk pilihan ini.")
        return
    top = products.head(5).to_dicts()
    largest = max(abs(row["revenue"] or 0) for row in top) or 1
    ranks = []
    for ix, row in enumerate(top, 1):
        name = escape(str(row["description"] or row["stock_code"] or "Tanpa nama").title())
        code = escape(str(row["stock_code"] or ""))
        value = row["revenue"] or 0
        width = 100 * abs(value) / largest
        ranks.append(f"""
          <li class="rank">
           <span class="rank-num">{ix}</span>
           <div class="rank-info">
            <div class="rank-label"><span title="{code} · {name}">{name}</span>
             <b>{currency(value)}</b></div>
            <div class="rail" aria-hidden="true"><div style="width:{width:.3f}%"></div></div>
           </div>
          </li>""")
    st.html('<ol class="ranking">' + "".join(ranks) + "</ol>")


def stats(items: list[tuple[str, str]], label: str = "") -> None:
    cells = "".join(f"<div><dt>{escape(key)}</dt><dd>{escape(value)}</dd></div>" for key, value in items)
    heading = f'<div class="stat-heading">{escape(label)}</div>' if label else ""
    st.html(f'<div class="stats">{heading}<dl>{cells}</dl></div>')


def footer(kpi: dict[str, Any], status: str, demo: bool) -> None:
    st.html(f"""
      <div class="foot">
        <span>{icon("flag")} {escape(status)}</span>
        <span>{number(kpi["total_customers"])} pelanggan teridentifikasi</span>
        <span>{number(kpi["total_products"])} produk</span>
        <span>{"Data sintetis untuk demonstrasi" if demo else "Cache hingga 15 menit"}</span>
      </div>""")
