#!/usr/bin/env python3
"""
Fetch real macroeconomic time-series data from FRED (Federal Reserve Bank of St. Louis)
using only the Python standard library, compute rolling statistics (MA20, annualized
volatility, OLS trend), and generate dark & light animated SVGs for GitHub Profile README.

Series used (no API key required):
  - DEXJPUS   : USD/JPY Spot Exchange Rate
  - NIKKEI225 : Nikkei 225 Stock Average
  - SP500     : S&P 500 Index
  - DGS10     : 10-Year U.S. Treasury Constant Maturity Yield (%)
  - T10Y2Y    : 10Y-2Y Treasury Yield Spread (%)
  - VIXCLS    : CBOE Volatility Index (VIX)
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import io
import math
import pathlib
import statistics
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Sequence
from xml.sax.saxutils import escape

ROOT = pathlib.Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"

FRED_BASE_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv"
USER_AGENT = "genie-ru-profile-macro-bot/1.0 (+https://github.com/genie-ru/genie-ru)"


@dataclass
class SeriesData:
    series_id: str
    dates: list[str]
    values: list[float]

    @property
    def latest_date(self) -> str:
        return self.dates[-1]

    @property
    def latest(self) -> float:
        return self.values[-1]

    @property
    def prev(self) -> float:
        return self.values[-2] if len(self.values) >= 2 else self.values[-1]

    @property
    def pct_change(self) -> float:
        if self.prev == 0:
            return 0.0
        return (self.latest - self.prev) / abs(self.prev) * 100.0

    @property
    def diff(self) -> float:
        return self.latest - self.prev


def fetch_fred_series(series_id: str, lookback_days: int = 180) -> SeriesData:
    start_date = (dt.date.today() - dt.timedelta(days=lookback_days)).isoformat()
    url = f"{FRED_BASE_URL}?id={series_id}&cosd={start_date}"
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=20) as resp:
        raw = resp.read().decode("utf-8", errors="replace")

    reader = csv.reader(io.StringIO(raw))
    header = next(reader, None)
    if not header or len(header) < 2:
        raise ValueError(f"Unexpected CSV header for {series_id}: {header}")

    dates: list[str] = []
    values: list[float] = []
    for row in reader:
        if len(row) < 2:
            continue
        date_str, val_str = row[0].strip(), row[1].strip()
        if not val_str or val_str == ".":
            continue
        try:
            val = float(val_str)
        except ValueError:
            continue
        dates.append(date_str)
        values.append(val)

    if len(values) < 25:
        raise ValueError(f"Insufficient observations for {series_id}: {len(values)}")

    return SeriesData(series_id=series_id, dates=dates, values=values)


def build_demo_dataset() -> dict[str, SeriesData]:
    """Deterministic realistic fallback dataset used only with --demo (offline testing)."""
    today = dt.date.today()
    # Generate 85 weekday dates ending today
    dates: list[str] = []
    cur = today
    while len(dates) < 85:
        if cur.weekday() < 5:
            dates.append(cur.isoformat())
        cur -= dt.timedelta(days=1)
    dates.reverse()

    def synth(base: float, drift: float, amp: float, phase: float, freq: float) -> list[float]:
        out = []
        for i in range(len(dates)):
            val = base + drift * i + amp * math.sin(i * freq + phase) + (amp * 0.35) * math.cos(i * freq * 2.1)
            out.append(round(val, 4))
        return out

    return {
        "DEXJPUS": SeriesData("DEXJPUS", dates, synth(150.4, 0.055, 2.3, 0.4, 0.16)),
        "NIKKEI225": SeriesData("NIKKEI225", dates, synth(38200.0, 22.0, 680.0, 1.1, 0.19)),
        "SP500": SeriesData("SP500", dates, synth(5780.0, 3.8, 74.0, 0.8, 0.15)),
        "DGS10": SeriesData("DGS10", dates, synth(4.18, 0.0025, 0.16, 0.2, 0.14)),
        "T10Y2Y": SeriesData("T10Y2Y", dates, synth(0.14, 0.0018, 0.07, 1.5, 0.12)),
        "VIXCLS": SeriesData("VIXCLS", dates, synth(15.6, -0.015, 2.1, 2.0, 0.22)),
    }


def compute_ma(values: Sequence[float], window: int = 20) -> list[float | None]:
    result: list[float | None] = []
    for i in range(len(values)):
        if i + 1 < window:
            result.append(None)
        else:
            chunk = values[i + 1 - window : i + 1]
            result.append(sum(chunk) / window)
    return result


def compute_annualized_vol(values: Sequence[float]) -> float:
    log_rets = [
        math.log(values[i] / values[i - 1])
        for i in range(1, len(values))
        if values[i - 1] > 0 and values[i] > 0
    ]
    if len(log_rets) < 2:
        return 0.0
    return statistics.stdev(log_rets) * math.sqrt(252.0) * 100.0


def compute_ols(values: Sequence[float]) -> tuple[float, float]:
    """Return (slope_per_day, r_squared) for OLS y = a + b*t."""
    n = len(values)
    if n < 2:
        return 0.0, 0.0
    x_mean = (n - 1) / 2.0
    y_mean = sum(values) / n
    sxx = sum((i - x_mean) ** 2 for i in range(n))
    sxy = sum((i - x_mean) * (values[i] - y_mean) for i in range(n))
    syy = sum((values[i] - y_mean) ** 2 for i in range(n))
    if sxx == 0 or syy == 0:
        return 0.0, 0.0
    slope = sxy / sxx
    r2 = (sxy ** 2) / (sxx * syy)
    return slope, r2


def fmt_delta_pct(pct: float) -> tuple[str, str]:
    if pct >= 0:
        return f"▲ +{pct:.2f}%", "up"
    return f"▼ {pct:.2f}%", "down"


def fmt_delta_bp(diff_pct_pts: float) -> tuple[str, str]:
    bp = round(diff_pct_pts * 100)
    if bp >= 0:
        return f"▲ +{bp}bp", "up"
    return f"▼ {bp}bp", "down"


def render_ticker_svg(data: dict[str, SeriesData], dark: bool) -> str:
    fx = data["DEXJPUS"]
    nk = data["NIKKEI225"]
    sp = data["SP500"]
    y10 = data["DGS10"]
    spd = data["T10Y2Y"]
    vix = data["VIXCLS"]

    fx_chg, fx_cls = fmt_delta_pct(fx.pct_change)
    nk_chg, nk_cls = fmt_delta_pct(nk.pct_change)
    sp_chg, sp_cls = fmt_delta_pct(sp.pct_change)
    y10_chg, y10_cls = fmt_delta_bp(y10.diff)
    vix_chg, vix_cls = fmt_delta_pct(vix.pct_change)
    spd_regime = "NORMAL" if spd.latest >= 0 else "INVERTED"
    spd_cls = "up" if spd.latest >= 0 else "amber"

    items = [
        ("USD/JPY", f"{fx.latest:.2f}", fx_chg, fx_cls, "#38bdf8" if dark else "#0284c7"),
        ("NIKKEI225", f"{nk.latest:,.0f}", nk_chg, nk_cls, "#34d399" if dark else "#059669"),
        ("S&P 500", f"{sp.latest:,.1f}", sp_chg, sp_cls, "#818cf8" if dark else "#4f46e5"),
        ("US 10Y", f"{y10.latest:.2f}%", y10_chg, y10_cls, "#fbbf24" if dark else "#d97706"),
        ("10Y-2Y", f"{spd.latest:+.2f}%", spd_regime, spd_cls, "#a78bfa" if dark else "#7c3aed"),
        ("VIX", f"{vix.latest:.2f}", vix_chg, vix_cls, "#fb7185" if dark else "#e11d48"),
        ("SAKURA.ED", "STANDBY", "12ms 🌸", "pink", "#f472b6" if dark else "#db2777"),
    ]

    item_w = 290
    track_w = item_w * len(items)

    def render_track(offset_x: int) -> str:
        parts = [f'      <g transform="translate({offset_x}, 0)">']
        for idx, (sym, val, chg, cls, dot_col) in enumerate(items):
            tx = idx * item_w
            parts.append(f'        <g transform="translate({tx}, 0)">')
            parts.append(f'          <circle cx="14" cy="22" r="3.5" fill="{dot_col}" />')
            parts.append(f'          <text class="sym" x="25" y="26">{escape(sym)}</text>')
            parts.append(f'          <text class="val" x="112" y="26">{escape(val)}</text>')
            parts.append(f'          <text class="{cls}" x="192" y="26">{escape(chg)}</text>')
            parts.append(f'          <line class="sep" x1="278" y1="12" x2="278" y2="32" />')
            parts.append("        </g>")
        parts.append("      </g>")
        return "\n".join(parts)

    suffix = "d" if dark else "l"
    bg0 = "#0b1020" if dark else "#f8fafc"
    bg1 = "#111a30" if dark else "#f1f5f9"
    sym_col = "#e2e8f0" if dark else "#0f172a"
    val_col = "#cbd5e1" if dark else "#334155"
    up_col = "#34d399" if dark else "#059669"
    down_col = "#fb7185" if dark else "#e11d48"
    amber_col = "#fbbf24" if dark else "#d97706"
    pink_col = "#f472b6" if dark else "#db2777"
    sep_col = "#334155" if dark else "#cbd5e1"
    badge_bg = "#1e293b" if dark else "#ffffff"
    badge_stroke = "#38bdf8" if dark else "#bae6fd"
    badge_stroke_op = "0.35" if dark else "1"
    badge_txt = "#bae6fd" if dark else "#0369a1"
    dot_live = "#34d399" if dark else "#10b981"
    border_col = "#38bdf8" if dark else "#cbd5e1"
    border_op = "0.22" if dark else "1"

    track1 = render_track(0)
    track2 = render_track(track_w)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 44" width="1200" height="44" role="img" aria-label="Live FRED Macro Market Ticker">
  <defs>
    <linearGradient id="ticker-bg-{suffix}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{bg0}" />
      <stop offset="50%" stop-color="{bg1}" />
      <stop offset="100%" stop-color="{bg0}" />
    </linearGradient>
    <linearGradient id="fade-left-{suffix}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{bg0}" stop-opacity="1" />
      <stop offset="100%" stop-color="{bg0}" stop-opacity="0" />
    </linearGradient>
    <linearGradient id="fade-right-{suffix}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{bg0}" stop-opacity="0" />
      <stop offset="100%" stop-color="{bg0}" stop-opacity="1" />
    </linearGradient>
    <clipPath id="ticker-clip-{suffix}">
      <rect x="0" y="0" width="1200" height="44" rx="12" />
    </clipPath>
  </defs>

  <style>
    .marquee {{ animation: scrollTicker 32s linear infinite; }}
    .live-dot {{ animation: liveBlink 1.8s ease-in-out infinite; }}
    .sym {{ font-family: 'JetBrains Mono','SFMono-Regular',Consolas,monospace; font-size: 11.5px; font-weight: 700; fill: {sym_col}; }}
    .val {{ font-family: 'JetBrains Mono','SFMono-Regular',Consolas,monospace; font-size: 11.5px; font-weight: 600; fill: {val_col}; }}
    .up {{ font-family: 'JetBrains Mono','SFMono-Regular',Consolas,monospace; font-size: 11.5px; font-weight: 700; fill: {up_col}; }}
    .down {{ font-family: 'JetBrains Mono','SFMono-Regular',Consolas,monospace; font-size: 11.5px; font-weight: 700; fill: {down_col}; }}
    .amber {{ font-family: 'JetBrains Mono','SFMono-Regular',Consolas,monospace; font-size: 11.5px; font-weight: 700; fill: {amber_col}; }}
    .pink {{ font-family: 'JetBrains Mono','SFMono-Regular',Consolas,monospace; font-size: 11.5px; font-weight: 700; fill: {pink_col}; }}
    .sep {{ stroke: {sep_col}; stroke-width: 1; }}
    @keyframes scrollTicker {{
      0% {{ transform: translateX(0px); }}
      100% {{ transform: translateX(-{track_w}px); }}
    }}
    @keyframes liveBlink {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.25; }}
    }}
  </style>

  <g clip-path="url(#ticker-clip-{suffix})">
    <rect x="0" y="0" width="1200" height="44" fill="url(#ticker-bg-{suffix})" />

    <g class="marquee">
{track1}
{track2}
    </g>

    <rect x="0" y="0" width="142" height="44" fill="{bg0}" />
    <rect x="142" y="0" width="52" height="44" fill="url(#fade-left-{suffix})" />
    <rect x="1140" y="0" width="60" height="44" fill="url(#fade-right-{suffix})" />

    <rect x="10" y="9" width="126" height="26" rx="8" fill="{badge_bg}" stroke="{badge_stroke}" stroke-opacity="{badge_stroke_op}" stroke-width="1.1" />
    <circle class="live-dot" cx="25" cy="22" r="4" fill="{dot_live}" />
    <text x="36" y="26" fill="{badge_txt}" font-family="'JetBrains Mono','SFMono-Regular',Consolas,monospace" font-size="11" font-weight="700" letter-spacing="0.8">FRED MACRO</text>

    <rect x="0.75" y="0.75" width="1198.5" height="42.5" rx="11.5" fill="none" stroke="{border_col}" stroke-opacity="{border_op}" stroke-width="1.2" />
  </g>
</svg>
'''


def build_sparkline_points(values: Sequence[float], x0: float, y0: float, w: float, h: float) -> str:
    if len(values) < 2:
        return ""
    lo, hi = min(values), max(values)
    span = hi - lo if hi != lo else 1.0
    pts = []
    n = len(values)
    for i, v in enumerate(values):
        x = x0 + (i / (n - 1)) * w
        y = y0 + h - ((v - lo) / span) * h
        pts.append(f"{x:.1f},{y:.1f}")
    return " ".join(pts)


def render_macro_dashboard_svg(data: dict[str, SeriesData], dark: bool, is_demo: bool) -> str:
    fx = data["DEXJPUS"]
    nk = data["NIKKEI225"]
    sp = data["SP500"]
    y10 = data["DGS10"]
    spd = data["T10Y2Y"]
    vix = data["VIXCLS"]

    # Slice last 60 observations for main USD/JPY chart (using full array to warm up MA20)
    full_ma20 = compute_ma(fx.values, window=20)
    window_n = min(60, len(fx.values))
    fx_vals = fx.values[-window_n:]
    fx_dates = fx.dates[-window_n:]
    fx_ma = full_ma20[-window_n:]

    ann_vol = compute_annualized_vol(fx_vals)
    ols_slope, ols_r2 = compute_ols(fx_vals)

    # Chart geometry (Left Panel)
    px0, py0, pw, ph = 78.0, 84.0, 412.0, 146.0
    all_y = [v for v in fx_vals] + [v for v in fx_ma if v is not None]
    y_min_raw, y_max_raw = min(all_y), max(all_y)
    pad = max((y_max_raw - y_min_raw) * 0.14, 0.5)
    y_min, y_max = y_min_raw - pad, y_max_raw + pad
    y_mid = (y_min + y_max) / 2.0

    def map_x(idx: int) -> float:
        return px0 + (idx / max(len(fx_vals) - 1, 1)) * pw

    def map_y(val: float) -> float:
        return py0 + ph - ((val - y_min) / (y_max - y_min)) * ph

    fx_coords = [(map_x(i), map_y(v)) for i, v in enumerate(fx_vals)]
    fx_path = " ".join(
        f"{'M' if i == 0 else 'L'} {x:.1f} {y:.1f}" for i, (x, y) in enumerate(fx_coords)
    )
    area_path = (
        f"{fx_path} L {fx_coords[-1][0]:.1f} {py0 + ph:.1f} "
        f"L {fx_coords[0][0]:.1f} {py0 + ph:.1f} Z"
    )

    ma_segments = [
        (map_x(i), map_y(v)) for i, v in enumerate(fx_ma) if v is not None
    ]
    ma_path = " ".join(
        f"{'M' if i == 0 else 'L'} {x:.1f} {y:.1f}" for i, (x, y) in enumerate(ma_segments)
    )

    last_x, last_y = fx_coords[-1]
    fx_chg_str, fx_cls = fmt_delta_pct(fx.pct_change)

    # Right panel 4 live metric cards with real 30-day sparklines
    nk_chg, nk_cls = fmt_delta_pct(nk.pct_change)
    sp_chg, sp_cls = fmt_delta_pct(sp.pct_change)
    y10_chg, y10_cls = fmt_delta_bp(y10.diff)
    spd_tag = "NORMAL" if spd.latest >= 0 else "INVERTED"
    spd_cls = "up" if spd.latest >= 0 else "amber"

    suffix = "d" if dark else "l"
    bg0 = "#0c1222" if dark else "#f8fafc"
    bg1 = "#161a33" if dark else "#eef2ff"
    panel_bg = "#0f172a" if dark else "#ffffff"
    panel_op = "0.78" if dark else "0.94"
    panel_border = "#38bdf8" if dark else "#cbd5e1"
    panel_border_op = "0.22" if dark else "1"
    title_l = "#7dd3fc" if dark else "#0369a1"
    title_r = "#c4b5fd" if dark else "#4f46e5"
    txt_main = "#f8fafc" if dark else "#0f172a"
    txt_sub = "#94a3b8" if dark else "#64748b"
    grid_col = "#94a3b8" if dark else "#64748b"
    grid_op = "0.12" if dark else "0.14"
    line_fx = "#38bdf8" if dark else "#0284c7"
    line_ma = "#fbbf24" if dark else "#d97706"
    up_col = "#34d399" if dark else "#059669"
    down_col = "#fb7185" if dark else "#e11d48"
    amber_col = "#fbbf24" if dark else "#d97706"
    row_bg = "#131d35" if dark else "#f8fafc"
    row_border = "#1e293b" if dark else "#e2e8f0"
    spark_nk = "#34d399" if dark else "#059669"
    spark_sp = "#818cf8" if dark else "#4f46e5"
    spark_y10 = "#fbbf24" if dark else "#d97706"
    spark_vix = "#f472b6" if dark else "#db2777"

    cls_to_color = {"up": up_col, "down": down_col, "amber": amber_col}

    # Latest observation date across all series
    as_of = max(s.latest_date for s in data.values())
    source_note = (
        f"Demo preview ({as_of}) • Auto-updates with live FRED data via GitHub Actions"
        if is_demo
        else f"Source: FRED (St. Louis Fed) • Latest obs: {as_of} • Updated daily via GitHub Actions"
    )

    spark_nk_pts = build_sparkline_points(nk.values[-30:], 796, 81, 114, 24)
    spark_sp_pts = build_sparkline_points(sp.values[-30:], 796, 134, 114, 24)
    spark_y10_pts = build_sparkline_points(y10.values[-30:], 796, 187, 114, 24)
    spark_vix_pts = build_sparkline_points(vix.values[-30:], 796, 240, 114, 24)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 320" width="960" height="320" role="img" aria-label="Live FRED Macroeconomic Dashboard">
  <defs>
    <linearGradient id="econ-bg-{suffix}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{bg0}" />
      <stop offset="100%" stop-color="{bg1}" />
    </linearGradient>
    <linearGradient id="fx-area-{suffix}" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{line_fx}" stop-opacity="0.26" />
      <stop offset="100%" stop-color="{line_fx}" stop-opacity="0" />
    </linearGradient>
    <clipPath id="econ-clip-{suffix}">
      <rect x="0" y="0" width="960" height="320" rx="18" />
    </clipPath>
  </defs>

  <style>
    .draw-fx {{
      stroke-dasharray: 1200;
      stroke-dashoffset: 1200;
      animation: drawSeries 1.9s ease-out forwards;
    }}
    .draw-ma {{
      stroke-dasharray: 1200;
      stroke-dashoffset: 1200;
      animation: drawSeries 2.1s 0.25s ease-out forwards;
    }}
    .pulse-latest {{
      animation: pulseDot 2.4s ease-in-out infinite;
      transform-box: fill-box;
      transform-origin: center;
    }}
    @keyframes drawSeries {{
      to {{ stroke-dashoffset: 0; }}
    }}
    @keyframes pulseDot {{
      0%, 100% {{ transform: scale(1); opacity: 0.85; }}
      50% {{ transform: scale(1.7); opacity: 0.15; }}
    }}
  </style>

  <g clip-path="url(#econ-clip-{suffix})">
    <rect x="0" y="0" width="960" height="320" fill="url(#econ-bg-{suffix})" />

    <!-- Left Panel: USD/JPY 60-Day Time Series + MA20 + Volatility & OLS -->
    <rect x="20" y="18" width="496" height="270" rx="14" fill="{panel_bg}" fill-opacity="{panel_op}" stroke="{panel_border}" stroke-opacity="{panel_border_op}" stroke-width="1.1" />

    <text x="38" y="42" fill="{title_l}" font-family="'JetBrains Mono','SFMono-Regular',Consolas,monospace" font-size="11" font-weight="700" letter-spacing="0.8">USD/JPY (DEXJPUS) // 60-DAY REAL SERIES</text>
    <text x="38" y="68" fill="{txt_main}" font-family="'Inter','Segoe UI',sans-serif" font-size="22" font-weight="800">¥{fx.latest:.2f}</text>
    <text x="156" y="67" fill="{cls_to_color[fx_cls]}" font-family="'JetBrains Mono',monospace" font-size="12" font-weight="700">{escape(fx_chg_str)}</text>

    <!-- Legend -->
    <line x1="336" y1="62" x2="352" y2="62" stroke="{line_fx}" stroke-width="2.4" stroke-linecap="round" />
    <text x="358" y="66" fill="{txt_sub}" font-family="'JetBrains Mono',monospace" font-size="10.5">Spot</text>
    <line x1="400" y1="62" x2="416" y2="62" stroke="{line_ma}" stroke-width="2" stroke-dasharray="4 3" stroke-linecap="round" />
    <text x="422" y="66" fill="{txt_sub}" font-family="'JetBrains Mono',monospace" font-size="10.5">MA20</text>

    <!-- Horizontal Grid + Y Ticks -->
    <g stroke="{grid_col}" stroke-opacity="{grid_op}" stroke-width="1">
      <line x1="{px0:.0f}" y1="{py0:.0f}" x2="{px0 + pw:.0f}" y2="{py0:.0f}" />
      <line x1="{px0:.0f}" y1="{py0 + ph / 2:.0f}" x2="{px0 + pw:.0f}" y2="{py0 + ph / 2:.0f}" />
      <line x1="{px0:.0f}" y1="{py0 + ph:.0f}" x2="{px0 + pw:.0f}" y2="{py0 + ph:.0f}" />
    </g>
    <text x="{px0 - 8:.0f}" y="{py0 + 4:.0f}" text-anchor="end" fill="{txt_sub}" font-family="'JetBrains Mono',monospace" font-size="10">{y_max:.1f}</text>
    <text x="{px0 - 8:.0f}" y="{py0 + ph / 2 + 4:.0f}" text-anchor="end" fill="{txt_sub}" font-family="'JetBrains Mono',monospace" font-size="10">{y_mid:.1f}</text>
    <text x="{px0 - 8:.0f}" y="{py0 + ph + 4:.0f}" text-anchor="end" fill="{txt_sub}" font-family="'JetBrains Mono',monospace" font-size="10">{y_min:.1f}</text>

    <!-- Area + Real Spot Path + Real MA20 Path -->
    <path d="{area_path}" fill="url(#fx-area-{suffix})" />
    <path class="draw-fx" d="{fx_path}" fill="none" stroke="{line_fx}" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round" />
    <path class="draw-ma" d="{ma_path}" fill="none" stroke="{line_ma}" stroke-width="1.8" stroke-dasharray="5 4" stroke-linejoin="round" stroke-linecap="round" />

    <!-- Latest Observation Pulsing Marker -->
    <circle class="pulse-latest" cx="{last_x:.1f}" cy="{last_y:.1f}" r="8" fill="{line_fx}" />
    <circle cx="{last_x:.1f}" cy="{last_y:.1f}" r="3.8" fill="#ffffff" stroke="{line_fx}" stroke-width="2" />

    <!-- X-Axis Date Bounds -->
    <text x="{px0:.0f}" y="{py0 + ph + 16:.0f}" fill="{txt_sub}" font-family="'JetBrains Mono',monospace" font-size="10">{escape(fx_dates[0])}</text>
    <text x="{px0 + pw:.0f}" y="{py0 + ph + 16:.0f}" text-anchor="end" fill="{txt_sub}" font-family="'JetBrains Mono',monospace" font-size="10">{escape(fx_dates[-1])}</text>

    <!-- Computed Econometric Stats Footer inside Left Panel -->
    <rect x="38" y="254" width="460" height="24" rx="6" fill="{row_bg}" stroke="{row_border}" stroke-width="1" />
    <text x="50" y="270" fill="{txt_sub}" font-family="'JetBrains Mono',monospace" font-size="10.5">
      σ(ann): <tspan fill="{txt_main}" font-weight="700">{ann_vol:.1f}%</tspan>   •   OLS β: <tspan fill="{txt_main}" font-weight="700">{ols_slope:+.3f}/d</tspan>   •   R²: <tspan fill="{txt_main}" font-weight="700">{ols_r2:.2f}</tspan>
    </text>

    <!-- Right Panel: Real Macro Indicators + 30D Sparklines -->
    <rect x="534" y="18" width="406" height="270" rx="14" fill="{panel_bg}" fill-opacity="{panel_op}" stroke="{panel_border}" stroke-opacity="{panel_border_op}" stroke-width="1.1" />
    <text x="554" y="42" fill="{title_r}" font-family="'JetBrains Mono','SFMono-Regular',Consolas,monospace" font-size="11" font-weight="700" letter-spacing="0.8">MACRO SNAPSHOT // 30D SPARKLINES</text>
    <text x="920" y="42" text-anchor="end" fill="{txt_sub}" font-family="'JetBrains Mono',monospace" font-size="10">{escape(as_of)}</text>

    <!-- Row 1: Nikkei 225 -->
    <rect x="552" y="68" width="370" height="46" rx="10" fill="{row_bg}" stroke="{row_border}" stroke-width="1" />
    <text x="566" y="86" fill="{txt_sub}" font-family="'JetBrains Mono',monospace" font-size="10.5" font-weight="700">NIKKEI 225</text>
    <text x="566" y="104" fill="{txt_main}" font-family="'JetBrains Mono',monospace" font-size="14" font-weight="700">{nk.latest:,.0f}</text>
    <text x="668" y="104" fill="{cls_to_color[nk_cls]}" font-family="'JetBrains Mono',monospace" font-size="11" font-weight="700">{escape(nk_chg)}</text>
    <polyline points="{spark_nk_pts}" fill="none" stroke="{spark_nk}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" />

    <!-- Row 2: S&P 500 -->
    <rect x="552" y="121" width="370" height="46" rx="10" fill="{row_bg}" stroke="{row_border}" stroke-width="1" />
    <text x="566" y="139" fill="{txt_sub}" font-family="'JetBrains Mono',monospace" font-size="10.5" font-weight="700">S&amp;P 500</text>
    <text x="566" y="157" fill="{txt_main}" font-family="'JetBrains Mono',monospace" font-size="14" font-weight="700">{sp.latest:,.1f}</text>
    <text x="668" y="157" fill="{cls_to_color[sp_cls]}" font-family="'JetBrains Mono',monospace" font-size="11" font-weight="700">{escape(sp_chg)}</text>
    <polyline points="{spark_sp_pts}" fill="none" stroke="{spark_sp}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" />

    <!-- Row 3: US 10Y Treasury Yield -->
    <rect x="552" y="174" width="370" height="46" rx="10" fill="{row_bg}" stroke="{row_border}" stroke-width="1" />
    <text x="566" y="192" fill="{txt_sub}" font-family="'JetBrains Mono',monospace" font-size="10.5" font-weight="700">US 10Y YIELD</text>
    <text x="566" y="210" fill="{txt_main}" font-family="'JetBrains Mono',monospace" font-size="14" font-weight="700">{y10.latest:.2f}%</text>
    <text x="668" y="210" fill="{cls_to_color[y10_cls]}" font-family="'JetBrains Mono',monospace" font-size="11" font-weight="700">{escape(y10_chg)}</text>
    <polyline points="{spark_y10_pts}" fill="none" stroke="{spark_y10}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" />

    <!-- Row 4: 10Y-2Y Yield Spread & VIX -->
    <rect x="552" y="227" width="370" height="46" rx="10" fill="{row_bg}" stroke="{row_border}" stroke-width="1" />
    <text x="566" y="245" fill="{txt_sub}" font-family="'JetBrains Mono',monospace" font-size="10.5" font-weight="700">10Y-2Y / VIX</text>
    <text x="566" y="263" fill="{txt_main}" font-family="'JetBrains Mono',monospace" font-size="13.5" font-weight="700">{spd.latest:+.2f}% <tspan fill="{cls_to_color[spd_cls]}" font-size="10.5">{spd_tag}</tspan></text>
    <text x="716" y="263" fill="{txt_sub}" font-family="'JetBrains Mono',monospace" font-size="11">VIX <tspan fill="{txt_main}" font-weight="700">{vix.latest:.1f}</tspan></text>
    <polyline points="{spark_vix_pts}" fill="none" stroke="{spark_vix}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" />

    <!-- Bottom Attribution Bar -->
    <text x="24" y="308" fill="{txt_sub}" font-family="'JetBrains Mono','SFMono-Regular',Consolas,monospace" font-size="10.5">
      {escape(source_note)}
    </text>
    <text x="936" y="308" text-anchor="end" fill="{txt_sub}" font-family="'JetBrains Mono','SFMono-Regular',Consolas,monospace" font-size="10.5">
      // "All models are wrong, but some ship to prod."
    </text>

    <rect x="0.75" y="0.75" width="958.5" height="318.5" rx="17.5" fill="none" stroke="{panel_border}" stroke-opacity="{panel_border_op}" stroke-width="1.5" />
  </g>
</svg>
'''


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate live FRED macro SVGs.")
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Use deterministic synthetic dataset (for offline testing only).",
    )
    args = parser.parse_args()

    series_ids = ["DEXJPUS", "NIKKEI225", "SP500", "DGS10", "T10Y2Y", "VIXCLS"]
    is_demo = args.demo

    if is_demo:
        data = build_demo_dataset()
    else:
        data = {}
        try:
            for sid in series_ids:
                data[sid] = fetch_fred_series(sid)
                print(f"Fetched {sid}: {len(data[sid].values)} obs, latest={data[sid].latest} ({data[sid].latest_date})")
        except (urllib.error.URLError, TimeoutError, ValueError) as exc:
            print(f"ERROR: Failed to fetch FRED data: {exc}", file=sys.stderr)
            return 1

    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    outputs = {
        "ticker-dark.svg": render_ticker_svg(data, dark=True),
        "ticker-light.svg": render_ticker_svg(data, dark=False),
        "econ-model-dark.svg": render_macro_dashboard_svg(data, dark=True, is_demo=is_demo),
        "econ-model-light.svg": render_macro_dashboard_svg(data, dark=False, is_demo=is_demo),
    }

    for filename, svg in outputs.items():
        path = ASSETS_DIR / filename
        path.write_text(svg, encoding="utf-8")
        print(f"Wrote {path.relative_to(ROOT)}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
