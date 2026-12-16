"""
FinTrack - Step 12: Reusable Tailwind-Styled Streamlit UI Components
Uses st.iframe with the Tailwind CSS CDN for crisp header banners,
KPI cards, chart wrappers, and insight callout boxes, alongside shared
st.session_state sidebar filter helpers.
"""

from __future__ import annotations

import html
from datetime import date, timedelta
from typing import Iterable

import pandas as pd
import streamlit as st


TAILWIND_CDN = '<script src="https://cdn.tailwindcss.com"></script>'

ACCENT_STYLES = {
    "navy": ("border-l-4 border-[#1B365D]", "bg-[#1B365D]/10 text-[#1B365D]", "text-[#1B365D]"),
    "blue": ("border-l-4 border-[#2B6CB0]", "bg-[#2B6CB0]/10 text-[#2B6CB0]", "text-[#2B6CB0]"),
    "green": ("border-l-4 border-emerald-500", "bg-emerald-50 text-emerald-700", "text-emerald-600"),
    "red": ("border-l-4 border-rose-500", "bg-rose-50 text-rose-700", "text-rose-600"),
    "amber": ("border-l-4 border-amber-500", "bg-amber-50 text-amber-700", "text-amber-600"),
}


def _wrap_tailwind_doc(inner_html: str, theme: str = "light") -> str:
    dark_body = "bg-slate-900 text-slate-100" if theme == "dark" else "bg-transparent text-slate-900"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  {TAILWIND_CDN}
  <style>
    body {{ margin: 0; padding: 2px 0; font-family: Inter, system-ui, -apple-system, sans-serif; }}
  </style>
</head>
<body class="{dark_body}">
  {inner_html}
</body>
</html>"""


def render_header(
    title: str,
    subtitle: str,
    badge_text: str = "LIVE SQLITE",
    period_label: str = "All Dates",
    theme: str = "light",
) -> None:
    """Render a responsive Tailwind header banner via st.iframe."""
    safe_title = html.escape(title)
    safe_sub = html.escape(subtitle)
    safe_badge = html.escape(badge_text)
    safe_period = html.escape(period_label)

    banner_bg = (
        "bg-gradient-to-r from-[#0F2342] via-[#1B365D] to-[#2B6CB0]"
        if theme == "light"
        else "bg-gradient-to-r from-slate-900 via-[#1B365D] to-slate-800 border border-slate-700"
    )
    inner = f"""
    <header class="{banner_bg} rounded-2xl px-5 py-4 text-white shadow-sm">
      <div class="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <div class="flex items-center gap-2 mb-1">
            <span class="inline-flex items-center rounded-full bg-sky-400/20 px-2.5 py-0.5 text-[11px] font-semibold tracking-wide text-sky-200 ring-1 ring-inset ring-sky-300/30">
              {safe_badge}
            </span>
            <span class="text-xs text-slate-200">Period: {safe_period}</span>
          </div>
          <h1 class="text-xl sm:text-2xl font-bold tracking-tight leading-snug">{safe_title}</h1>
          <p class="text-xs sm:text-sm text-slate-200/90 mt-0.5">{safe_sub}</p>
        </div>
        <div class="flex items-center gap-2 self-start sm:self-center">
          <span class="rounded-lg bg-white/10 px-3 py-1.5 text-xs font-medium backdrop-blur">
            FinTrack Analytics
          </span>
        </div>
      </div>
    </header>
    """
    st.iframe(_wrap_tailwind_doc(inner, theme=theme), width="stretch", height=118)


def render_kpi_card(
    label: str,
    value: str,
    delta_text: str = "",
    accent: str = "blue",
    icon: str = "₹",
    theme: str = "light",
) -> None:
    """Render a single Tailwind KPI card via st.iframe."""
    render_kpi_row(
        [{"label": label, "value": value, "delta": delta_text, "accent": accent, "icon": icon}],
        columns=1,
        theme=theme,
    )


def render_kpi_row(
    cards: Iterable[dict],
    columns: int = 4,
    theme: str = "light",
) -> None:
    """Render a responsive Tailwind KPI card grid inside one st.iframe."""
    card_list = list(cards)
    grid_cols = {
        1: "grid-cols-1",
        2: "grid-cols-1 sm:grid-cols-2",
        3: "grid-cols-1 sm:grid-cols-2 lg:grid-cols-3",
        4: "grid-cols-1 sm:grid-cols-2 lg:grid-cols-4",
    }.get(columns, "grid-cols-1 sm:grid-cols-2 lg:grid-cols-4")

    surface = "bg-white border-slate-200 text-slate-900" if theme == "light" else "bg-slate-800 border-slate-700 text-slate-100"
    sub_text = "text-slate-500" if theme == "light" else "text-slate-400"

    cards_html = []
    for item in card_list:
        accent_key = item.get("accent", "blue")
        border_cls, badge_cls, val_cls = ACCENT_STYLES.get(accent_key, ACCENT_STYLES["blue"])
        lbl = html.escape(str(item.get("label", "")))
        val = html.escape(str(item.get("value", "")))
        delta = html.escape(str(item.get("delta", "")))
        ico = html.escape(str(item.get("icon", "₹")))

        cards_html.append(
            f"""
            <div class="rounded-xl border {surface} {border_cls} p-4 shadow-sm transition hover:shadow-md">
              <div class="flex items-center justify-between">
                <span class="text-xs font-semibold uppercase tracking-wider {sub_text}">{lbl}</span>
                <span class="inline-flex h-7 w-7 items-center justify-center rounded-lg text-xs font-bold {badge_cls}">{ico}</span>
              </div>
              <div class="mt-2 text-2xl font-bold tracking-tight {val_cls if theme == 'light' else 'text-white'}">{val}</div>
              <div class="mt-1 text-xs {sub_text}">{delta}</div>
            </div>
            """
        )

    inner = f'<section class="grid {grid_cols} gap-3">{"".join(cards_html)}</section>'
    height_px = 132 if len(card_list) <= 4 else 255
    st.iframe(_wrap_tailwind_doc(inner, theme=theme), width="stretch", height=height_px)


def render_insight_box(
    title: str,
    body: str,
    tone: str = "info",
    theme: str = "light",
) -> None:
    """Render a Tailwind insight / alert callout box via st.iframe."""
    tone_map = {
        "info": "border-l-4 border-[#2B6CB0] bg-sky-50 text-slate-800",
        "success": "border-l-4 border-emerald-600 bg-emerald-50 text-emerald-950",
        "warning": "border-l-4 border-amber-500 bg-amber-50 text-amber-950",
        "danger": "border-l-4 border-rose-600 bg-rose-50 text-rose-950",
    }
    cls = tone_map.get(tone, tone_map["info"])
    if theme == "dark":
        cls = "border-l-4 border-sky-400 bg-slate-800 text-slate-100 border border-slate-700"

    inner = f"""
    <div class="rounded-xl {cls} px-4 py-3 shadow-sm">
      <div class="text-xs font-bold uppercase tracking-wider mb-1">{html.escape(title)}</div>
      <p class="text-sm leading-relaxed">{html.escape(body)}</p>
    </div>
    """
    st.iframe(_wrap_tailwind_doc(inner, theme=theme), width="stretch", height=96)


def init_shared_filters(df: pd.DataFrame) -> None:
    """Initialize shared sidebar filter state in st.session_state."""
    min_dt = pd.to_datetime(df["transaction_date"]).min().date() if not df.empty else date(2026, 1, 1)
    max_dt = pd.to_datetime(df["transaction_date"]).max().date() if not df.empty else date(2026, 12, 31)

    defaults = {
        "ft_date_preset": "All 2026",
        "ft_start_date": min_dt,
        "ft_end_date": max_dt,
        "ft_user": "All Users",
        "ft_categories": [],
        "ft_payment_methods": [],
        "ft_theme": "light",
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


def render_sidebar_filters(df: pd.DataFrame) -> pd.DataFrame:
    """Render persistent sidebar filters shared across multipage screens."""
    init_shared_filters(df)
    st.sidebar.markdown("### FinTrack Global Filters")

    preset = st.sidebar.selectbox(
        "Date Preset",
        ["All 2026", "Today", "This Week", "This Month", "Last Month", "Custom Range"],
        key="ft_date_preset",
    )
    ref_day = pd.to_datetime(df["transaction_date"]).max().date() if not df.empty else date(2026, 12, 15)
    min_dt = pd.to_datetime(df["transaction_date"]).min().date() if not df.empty else date(2026, 1, 1)

    if preset == "Today":
        start_d, end_d = ref_day, ref_day
    elif preset == "This Week":
        start_d, end_d = ref_day - timedelta(days=6), ref_day
    elif preset == "This Month":
        start_d, end_d = ref_day.replace(day=1), ref_day
    elif preset == "Last Month":
        first_curr = ref_day.replace(day=1)
        last_prev = first_curr - timedelta(days=1)
        start_d, end_d = last_prev.replace(day=1), last_prev
    elif preset == "All 2026":
        start_d, end_d = min_dt, ref_day
    else:
        start_d = st.sidebar.date_input("Start Date", value=st.session_state["ft_start_date"], key="ft_start_date")
        end_d = st.sidebar.date_input("End Date", value=st.session_state["ft_end_date"], key="ft_end_date")

    users_opts = ["All Users"] + sorted(df["full_name"].dropna().unique().tolist())
    sel_user = st.sidebar.selectbox("User Account", users_opts, key="ft_user")

    cat_opts = sorted(df["category_name"].dropna().unique().tolist())
    sel_cats = st.sidebar.multiselect("Categories", cat_opts, key="ft_categories")

    pm_opts = sorted(df["payment_method"].dropna().unique().tolist())
    sel_pms = st.sidebar.multiselect("Payment Methods", pm_opts, key="ft_payment_methods")

    st.sidebar.radio("Preview Theme", ["light", "dark"], horizontal=True, key="ft_theme")

    mask = (pd.to_datetime(df["transaction_date"]).dt.date >= start_d) & (
        pd.to_datetime(df["transaction_date"]).dt.date <= end_d
    )
    if sel_user != "All Users":
        mask &= df["full_name"] == sel_user
    if sel_cats:
        mask &= df["category_name"].isin(sel_cats)
    if sel_pms:
        mask &= df["payment_method"].isin(sel_pms)
    return df.loc[mask].copy()
