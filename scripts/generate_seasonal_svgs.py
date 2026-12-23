#!/usr/bin/env python3
"""
Generate 4-season + special holiday animated dark & light header/footer SVGs
for the GitHub Profile README.

Auto-detection priority (Japan Standard Time, UTC+9):
  Special Holiday Editions:
    - Christmas  (Dec 20 - Dec 25): Twinkling tree, golden stars & snowflakes
    - New Year   (Jan 01 - Jan 07): First sunrise aura & golden confetti
    - Halloween  (Oct 25 - Oct 31): Crescent moon, stylized bats & glowing embers
  4 Seasons:
    - Spring     (Mar - May): Abundant drifting sakura petals (桜吹雪)
    - Summer     (Jun - Aug): Sparkling fireworks & glowing fireflies (花火・ホタル)
    - Autumn     (Sep - Nov): Falling Japanese maple & ginkgo leaves (紅葉・イチョウ)
    - Winter     (Dec - Feb): Falling 6-point snow crystals & aurora frost (雪の結晶)

Usage:
  python3 scripts/generate_seasonal_svgs.py                    # auto-detect JST theme
  python3 scripts/generate_seasonal_svgs.py --season christmas # force specific theme
"""

from __future__ import annotations

import argparse
import datetime as dt
import pathlib
from dataclasses import dataclass
from xml.sax.saxutils import escape

ROOT = pathlib.Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"
JST = dt.timezone(dt.timedelta(hours=9))


@dataclass(frozen=True)
class SeasonPalette:
    key: str
    pill_text: str
    footer_jp: str
    # Dark mode
    d_bg0: str
    d_bg1: str
    d_bg2: str
    d_glow1: str
    d_glow2: str
    d_name0: str
    d_name1: str
    d_name2: str
    d_accent: str
    d_curve0: str
    d_curve1: str
    d_curve2: str
    d_sec_curve: str
    d_pill_dot: str
    d_pill_txt: str
    d_border: str
    # Light mode
    l_bg0: str
    l_bg1: str
    l_bg2: str
    l_glow1: str
    l_glow2: str
    l_name0: str
    l_name1: str
    l_name2: str
    l_accent: str
    l_curve0: str
    l_curve1: str
    l_curve2: str
    l_sec_curve: str
    l_pill_dot: str
    l_pill_txt: str
    l_pill_border: str
    l_border: str
    l_wave2_0: str
    l_wave2_1: str
    l_wave2_2: str


SEASONS: dict[str, SeasonPalette] = {
    "spring": SeasonPalette(
        key="spring",
        pill_text="🌸 SPRING // GENIE-RU",
        footer_jp="Thanks for visiting!  •  春の風とともに、ご覧いただきありがとうございます 🌸",
        d_bg0="#140e1f",
        d_bg1="#1f1633",
        d_bg2="#2a1838",
        d_glow1="#f472b6",
        d_glow2="#38bdf8",
        d_name0="#fbcfe8",
        d_name1="#f472b6",
        d_name2="#38bdf8",
        d_accent="#f472b6",
        d_curve0="#f472b6",
        d_curve1="#c084fc",
        d_curve2="#38bdf8",
        d_sec_curve="#6ee7b7",
        d_pill_dot="#f472b6",
        d_pill_txt="#fbcfe8",
        d_border="#f472b6",
        l_bg0="#fff7fb",
        l_bg1="#fdf2f8",
        l_bg2="#eef6ff",
        l_glow1="#f9a8d4",
        l_glow2="#7dd3fc",
        l_name0="#db2777",
        l_name1="#9333ea",
        l_name2="#0284c7",
        l_accent="#db2777",
        l_curve0="#ec4899",
        l_curve1="#8b5cf6",
        l_curve2="#0284c7",
        l_sec_curve="#10b981",
        l_pill_dot="#ec4899",
        l_pill_txt="#be185d",
        l_pill_border="#fbcfe8",
        l_border="#f5d0fe",
        l_wave2_0="#fce7f3",
        l_wave2_1="#f3e8ff",
        l_wave2_2="#e0f2fe",
    ),
    "summer": SeasonPalette(
        key="summer",
        pill_text="🎆 SUMMER // GENIE-RU",
        footer_jp="Thanks for visiting!  •  夏の夜空とともに、ご覧いただきありがとうございます 🎆",
        d_bg0="#071124",
        d_bg1="#0d1d3a",
        d_bg2="#102544",
        d_glow1="#38bdf8",
        d_glow2="#fbbf24",
        d_name0="#38bdf8",
        d_name1="#2dd4bf",
        d_name2="#fde047",
        d_accent="#38bdf8",
        d_curve0="#38bdf8",
        d_curve1="#2dd4bf",
        d_curve2="#fbbf24",
        d_sec_curve="#818cf8",
        d_pill_dot="#fde047",
        d_pill_txt="#bae6fd",
        d_border="#38bdf8",
        l_bg0="#f0fdfa",
        l_bg1="#e0f2fe",
        l_bg2="#ecfeff",
        l_glow1="#38bdf8",
        l_glow2="#2dd4bf",
        l_name0="#0284c7",
        l_name1="#0d9488",
        l_name2="#d97706",
        l_accent="#0284c7",
        l_curve0="#0284c7",
        l_curve1="#0d9488",
        l_curve2="#f59e0b",
        l_sec_curve="#6366f1",
        l_pill_dot="#0ea5e9",
        l_pill_txt="#0369a1",
        l_pill_border="#bae6fd",
        l_border="#bae6fd",
        l_wave2_0="#cffafe",
        l_wave2_1="#e0f2fe",
        l_wave2_2="#fef9c3",
    ),
    "autumn": SeasonPalette(
        key="autumn",
        pill_text="🍁 AUTUMN // GENIE-RU",
        footer_jp="Thanks for visiting!  •  秋の色づきとともに、ご覧いただきありがとうございます 🍁",
        d_bg0="#170f14",
        d_bg1="#25161b",
        d_bg2="#2b1918",
        d_glow1="#f97316",
        d_glow2="#eab308",
        d_name0="#fb923c",
        d_name1="#f43f5e",
        d_name2="#fbbf24",
        d_accent="#fb923c",
        d_curve0="#fb923c",
        d_curve1="#f43f5e",
        d_curve2="#fbbf24",
        d_sec_curve="#34d399",
        d_pill_dot="#f97316",
        d_pill_txt="#fed7aa",
        d_border="#f97316",
        l_bg0="#fffbeb",
        l_bg1="#fff7ed",
        l_bg2="#fef2f2",
        l_glow1="#fdba74",
        l_glow2="#fca5a5",
        l_name0="#ea580c",
        l_name1="#dc2626",
        l_name2="#d97706",
        l_accent="#ea580c",
        l_curve0="#ea580c",
        l_curve1="#e11d48",
        l_curve2="#d97706",
        l_sec_curve="#0d9488",
        l_pill_dot="#ea580c",
        l_pill_txt="#c2410c",
        l_pill_border="#fed7aa",
        l_border="#fed7aa",
        l_wave2_0="#ffedd5",
        l_wave2_1="#fef3c7",
        l_wave2_2="#ffe4e6",
    ),
    "winter": SeasonPalette(
        key="winter",
        pill_text="❄️ WINTER // GENIE-RU",
        footer_jp="Thanks for visiting!  •  冬の澄んだ空気とともに、ご覧いただきありがとうございます ❄️",
        d_bg0="#091022",
        d_bg1="#111b36",
        d_bg2="#191d3e",
        d_glow1="#38bdf8",
        d_glow2="#a78bfa",
        d_name0="#e0f2fe",
        d_name1="#38bdf8",
        d_name2="#a78bfa",
        d_accent="#38bdf8",
        d_curve0="#38bdf8",
        d_curve1="#818cf8",
        d_curve2="#e0f2fe",
        d_sec_curve="#34d399",
        d_pill_dot="#7dd3fc",
        d_pill_txt="#e0f2fe",
        d_border="#38bdf8",
        l_bg0="#f8fafc",
        l_bg1="#eef6ff",
        l_bg2="#eef2ff",
        l_glow1="#7dd3fc",
        l_glow2="#c4b5fd",
        l_name0="#0284c7",
        l_name1="#4f46e5",
        l_name2="#0ea5e9",
        l_accent="#0284c7",
        l_curve0="#0284c7",
        l_curve1="#4f46e5",
        l_curve2="#06b6d4",
        l_sec_curve="#0d9488",
        l_pill_dot="#0284c7",
        l_pill_txt="#0369a1",
        l_pill_border="#bae6fd",
        l_border="#cbd5e1",
        l_wave2_0="#e0f2fe",
        l_wave2_1="#eef2ff",
        l_wave2_2="#f1f5f9",
    ),
    "christmas": SeasonPalette(
        key="christmas",
        pill_text="🎄 MERRY XMAS // GENIE-RU",
        footer_jp="Merry Christmas! 🎄  •  素敵なホリデーシーズンをお過ごしください ❄️",
        d_bg0="#071716",
        d_bg1="#0e2422",
        d_bg2="#21121c",
        d_glow1="#fbbf24",
        d_glow2="#f43f5e",
        d_name0="#34d399",
        d_name1="#fde047",
        d_name2="#fb7185",
        d_accent="#fbbf24",
        d_curve0="#34d399",
        d_curve1="#fbbf24",
        d_curve2="#fb7185",
        d_sec_curve="#e0f2fe",
        d_pill_dot="#f43f5e",
        d_pill_txt="#fef08a",
        d_border="#fbbf24",
        l_bg0="#f6fef9",
        l_bg1="#fff7f7",
        l_bg2="#fffbeb",
        l_glow1="#fde047",
        l_glow2="#fda4af",
        l_name0="#059669",
        l_name1="#dc2626",
        l_name2="#d97706",
        l_accent="#dc2626",
        l_curve0="#059669",
        l_curve1="#d97706",
        l_curve2="#e11d48",
        l_sec_curve="#0284c7",
        l_pill_dot="#dc2626",
        l_pill_txt="#065f46",
        l_pill_border="#bbf7d0",
        l_border="#fde68a",
        l_wave2_0="#dcfce7",
        l_wave2_1="#fef3c7",
        l_wave2_2="#ffe4e6",
    ),
    "newyear": SeasonPalette(
        key="newyear",
        pill_text="🎍 HAPPY NEW YEAR // GENIE-RU",
        footer_jp="Happy New Year! 🎍  •  本年もよろしくお願いいたします 🌅",
        d_bg0="#140b18",
        d_bg1="#24111c",
        d_bg2="#2c1714",
        d_glow1="#fbbf24",
        d_glow2="#f43f5e",
        d_name0="#fef08a",
        d_name1="#fbbf24",
        d_name2="#fb7185",
        d_accent="#fbbf24",
        d_curve0="#fbbf24",
        d_curve1="#fb7185",
        d_curve2="#fef08a",
        d_sec_curve="#f8fafc",
        d_pill_dot="#f43f5e",
        d_pill_txt="#fef08a",
        d_border="#fbbf24",
        l_bg0="#fffdf5",
        l_bg1="#fff7ed",
        l_bg2="#fef2f2",
        l_glow1="#fde047",
        l_glow2="#fca5a5",
        l_name0="#dc2626",
        l_name1="#d97706",
        l_name2="#b91c1c",
        l_accent="#dc2626",
        l_curve0="#dc2626",
        l_curve1="#d97706",
        l_curve2="#f59e0b",
        l_sec_curve="#0f172a",
        l_pill_dot="#dc2626",
        l_pill_txt="#b91c1c",
        l_pill_border="#fecaca",
        l_border="#fde68a",
        l_wave2_0="#fef3c7",
        l_wave2_1="#ffedd5",
        l_wave2_2="#fee2e2",
    ),
    "halloween": SeasonPalette(
        key="halloween",
        pill_text="🎃 HALLOWEEN // GENIE-RU",
        footer_jp="Happy Halloween! 🎃  •  Trick or Clean Code 👻",
        d_bg0="#11091f",
        d_bg1="#1d1035",
        d_bg2="#271329",
        d_glow1="#fb923c",
        d_glow2="#c084fc",
        d_name0="#fb923c",
        d_name1="#c084fc",
        d_name2="#a3e635",
        d_accent="#fb923c",
        d_curve0="#fb923c",
        d_curve1="#c084fc",
        d_curve2="#a3e635",
        d_sec_curve="#f472b6",
        d_pill_dot="#fb923c",
        d_pill_txt="#fed7aa",
        d_border="#c084fc",
        l_bg0="#faf5ff",
        l_bg1="#fff7ed",
        l_bg2="#f5f3ff",
        l_glow1="#fdba74",
        l_glow2="#d8b4fe",
        l_name0="#ea580c",
        l_name1="#7c3aed",
        l_name2="#65a30d",
        l_accent="#ea580c",
        l_curve0="#ea580c",
        l_curve1="#7c3aed",
        l_curve2="#65a30d",
        l_sec_curve="#db2777",
        l_pill_dot="#ea580c",
        l_pill_txt="#6b21a8",
        l_pill_border="#e9d5ff",
        l_border="#e9d5ff",
        l_wave2_0="#f3e8ff",
        l_wave2_1="#ffedd5",
        l_wave2_2="#ecfccb",
    ),
}


def detect_jst_theme(today: dt.date | None = None) -> str:
    if today is None:
        today = dt.datetime.now(JST).date()
    m, d = today.month, today.day
    # Special Holiday Editions (take precedence over base seasons)
    if m == 12 and 20 <= d <= 25:
        return "christmas"
    if m == 1 and 1 <= d <= 7:
        return "newyear"
    if m == 10 and 25 <= d <= 31:
        return "halloween"
    # Base 4 seasons
    if m in (3, 4, 5):
        return "spring"
    if m in (6, 7, 8):
        return "summer"
    if m in (9, 10, 11):
        return "autumn"
    return "winter"


def seasonal_particles_header(theme: str, dark: bool) -> tuple[str, str]:
    """Return (extra_css, particles_svg) for header (1200x320).
    Animated classes are ALWAYS placed on inner <g>, never on <g transform=...>.
    """
    if theme == "spring":
        css = """
    .fall-l { animation: fallLeft 9.5s linear infinite; }
    .fall-r { animation: fallRight 11.5s linear infinite; }
    @keyframes fallLeft {
      0%   { transform: translate(0px, -24px) rotate(0deg); opacity: 0; }
      12%  { opacity: 0.9; }
      50%  { transform: translate(-38px, 165px) rotate(170deg); opacity: 0.85; }
      88%  { opacity: 0.8; }
      100% { transform: translate(-72px, 350px) rotate(340deg); opacity: 0; }
    }
    @keyframes fallRight {
      0%   { transform: translate(0px, -24px) rotate(25deg); opacity: 0; }
      12%  { opacity: 0.85; }
      50%  { transform: translate(26px, 165px) rotate(-140deg); opacity: 0.8; }
      88%  { opacity: 0.75; }
      100% { transform: translate(-18px, 350px) rotate(-300deg); opacity: 0; }
    }"""
        colors = ("#ffd1e6", "#f9a8d4", "#f472b6") if dark else ("#f472b6", "#ec4899", "#f9a8d4")
        specs = [
            (110, 0.85, "fall-l", 9.2, -1.2, 0),
            (215, 0.70, "fall-r", 11.4, -4.5, 1),
            (330, 0.95, "fall-l", 8.8, -6.8, 2),
            (440, 0.65, "fall-r", 12.0, -2.1, 0),
            (545, 0.90, "fall-l", 9.6, -5.0, 1),
            (620, 1.10, "fall-l", 8.4, -0.7, 2),
            (690, 0.78, "fall-r", 10.6, -7.3, 0),
            (755, 1.00, "fall-l", 9.0, -3.4, 1),
            (815, 0.72, "fall-r", 11.8, -8.9, 2),
            (870, 1.15, "fall-l", 8.2, -1.9, 0),
            (925, 0.85, "fall-r", 10.2, -5.6, 1),
            (975, 0.95, "fall-l", 9.4, -4.1, 2),
            (1025, 0.75, "fall-r", 12.2, -9.2, 0),
            (1070, 1.05, "fall-l", 8.6, -2.8, 1),
            (1115, 0.88, "fall-r", 10.8, -6.4, 2),
            (1160, 0.92, "fall-l", 9.1, -0.4, 0),
            (650, 0.68, "fall-r", 13.0, -10.5, 1),
            (895, 0.76, "fall-l", 10.0, -7.8, 2),
        ]
        petal_path = "M 0 -9 C 7 -7, 9 2, 2 9 C 0 6, 0 6, -2 9 C -9 2, -7 -7, 0 -9 Z"
        parts = [
            f'      <g transform="translate({x}, 0)">'
            f'<g class="{cls}" style="animation-duration:{dur}s;animation-delay:{delay}s;">'
            f'<g transform="scale({scale})"><path d="{petal_path}" fill="{colors[ci]}" /></g>'
            f"</g></g>"
            for x, scale, cls, dur, delay, ci in specs
        ]
        return css, "\n".join(parts)

    if theme == "summer":
        css = """
    .firefly { animation: riseGlow 7.5s ease-in-out infinite; }
    .fw-burst { animation: firework 4.2s ease-out infinite; transform-box: fill-box; transform-origin: center; }
    @keyframes riseGlow {
      0%   { transform: translate(0px, 24px); opacity: 0; }
      20%  { opacity: 0.95; }
      55%  { transform: translate(16px, -44px); opacity: 0.45; }
      85%  { opacity: 0.9; }
      100% { transform: translate(-8px, -110px); opacity: 0; }
    }
    @keyframes firework {
      0%   { transform: scale(0.15); opacity: 0; }
      18%  { opacity: 0.95; }
      65%  { transform: scale(1.05); opacity: 0.6; }
      100% { transform: scale(1.3); opacity: 0; }
    }"""
        fw_colors = ("#fde047", "#38bdf8", "#f472b6") if dark else ("#f59e0b", "#0284c7", "#ec4899")
        fireworks = [
            (840, 74, 42, 4.4, -0.5, fw_colors[0]),
            (1030, 62, 50, 5.2, -2.3, fw_colors[1]),
            (945, 118, 34, 4.8, -3.7, fw_colors[2]),
        ]
        parts = []
        for cx, cy, r, dur, delay, col in fireworks:
            rays = "".join(
                f'<line x1="0" y1="{-r*0.35:.1f}" x2="0" y2="{-r:.1f}" '
                f'stroke="{col}" stroke-width="2" stroke-linecap="round" stroke-dasharray="5 4" '
                f'transform="rotate({deg})" />'
                for deg in range(0, 360, 30)
            )
            parts.append(
                f'      <g transform="translate({cx}, {cy})">'
                f'<g class="fw-burst" style="animation-duration:{dur}s;animation-delay:{delay}s;">'
                f'{rays}<circle cx="0" cy="0" r="3" fill="{col}" />'
                f"</g></g>"
            )
        ff1 = "#fde047" if dark else "#0ea5e9"
        ff2 = "#5eead4" if dark else "#14b8a6"
        fireflies = [
            (130, 290, 3.0, 7.2, -1.1, ff1),
            (290, 300, 2.5, 8.4, -3.5, ff2),
            (460, 285, 3.2, 6.8, -5.0, ff1),
            (580, 270, 2.8, 7.6, -2.0, ff2),
            (660, 295, 3.5, 8.8, -6.2, ff1),
            (740, 260, 2.6, 7.0, -0.8, ff2),
            (810, 290, 3.2, 8.0, -4.4, ff1),
            (890, 275, 2.5, 6.6, -1.9, ff2),
            (960, 295, 3.4, 9.0, -5.5, ff1),
            (1040, 265, 2.8, 7.4, -3.1, ff2),
            (1110, 285, 3.0, 8.2, -6.8, ff1),
            (1165, 270, 2.6, 7.1, -2.4, ff2),
        ]
        for x, y, rad, dur, delay, col in fireflies:
            parts.append(
                f'      <g transform="translate({x}, {y})">'
                f'<g class="firefly" style="animation-duration:{dur}s;animation-delay:{delay}s;">'
                f'<circle cx="0" cy="0" r="{rad*2.2:.1f}" fill="{col}" opacity="0.24" />'
                f'<circle cx="0" cy="0" r="{rad:.1f}" fill="{col}" />'
                f"</g></g>"
            )
        return css, "\n".join(parts)

    if theme == "autumn":
        css = """
    .leaf-a { animation: fallLeafA 10s linear infinite; }
    .leaf-b { animation: fallLeafB 12s linear infinite; }
    @keyframes fallLeafA {
      0%   { transform: translate(0px, -26px) rotate(0deg); opacity: 0; }
      12%  { opacity: 0.92; }
      50%  { transform: translate(-44px, 165px) rotate(160deg); opacity: 0.88; }
      88%  { opacity: 0.8; }
      100% { transform: translate(-80px, 352px) rotate(320deg); opacity: 0; }
    }
    @keyframes fallLeafB {
      0%   { transform: translate(0px, -26px) rotate(-20deg); opacity: 0; }
      12%  { opacity: 0.88; }
      50%  { transform: translate(32px, 165px) rotate(-175deg); opacity: 0.82; }
      88%  { opacity: 0.75; }
      100% { transform: translate(-14px, 352px) rotate(-330deg); opacity: 0; }
    }"""
        colors = ("#fb923c", "#f43f5e", "#fbbf24", "#f97316") if dark else ("#ea580c", "#dc2626", "#d97706", "#f97316")
        maple = "M 0 -11 L 2 -4 L 9 -6 L 4 -1 L 10 3 L 3 3 L 4 9 L 0 5 L -4 9 L -3 3 L -10 3 L -4 -1 L -9 -6 L -2 -4 Z"
        ginkgo = "M 0 8 L 0 1 C -9 -1, -10 -8, -4 -10 C -1 -11, -1 -7, 0 -6 C 1 -7, 1 -11, 4 -10 C 10 -8, 9 -1, 0 1 Z"
        specs = [
            (125, 0.85, "leaf-a", 10.2, -1.4, 0, True),
            (260, 0.78, "leaf-b", 12.0, -5.2, 2, False),
            (410, 0.90, "leaf-a", 9.6, -7.1, 1, True),
            (540, 0.82, "leaf-b", 11.4, -2.5, 3, False),
            (635, 1.05, "leaf-a", 9.0, -0.8, 0, True),
            (710, 0.85, "leaf-b", 10.8, -6.4, 2, False),
            (780, 1.00, "leaf-a", 9.4, -3.7, 1, True),
            (845, 0.76, "leaf-b", 12.2, -9.0, 3, False),
            (905, 1.10, "leaf-a", 8.8, -2.1, 0, True),
            (960, 0.88, "leaf-b", 10.4, -5.9, 2, False),
            (1015, 0.96, "leaf-a", 9.8, -4.3, 1, True),
            (1065, 0.80, "leaf-b", 11.6, -8.2, 3, False),
            (1115, 1.02, "leaf-a", 8.6, -1.0, 0, True),
            (1160, 0.86, "leaf-b", 10.6, -6.9, 2, False),
            (675, 0.72, "leaf-a", 11.8, -10.1, 1, True),
            (935, 0.75, "leaf-b", 11.0, -7.6, 3, False),
        ]
        parts = [
            f'      <g transform="translate({x}, 0)">'
            f'<g class="{cls}" style="animation-duration:{dur}s;animation-delay:{delay}s;">'
            f'<g transform="scale({scale})"><path d="{maple if is_maple else ginkgo}" fill="{colors[ci]}" /></g>'
            f"</g></g>"
            for x, scale, cls, dur, delay, ci, is_maple in specs
        ]
        return css, "\n".join(parts)

    if theme == "christmas":
        css = """
    .snow-a { animation: snowFallA 10.5s linear infinite; }
    .snow-b { animation: snowFallB 13s linear infinite; }
    .twinkle { animation: twinkleStar 2.6s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }
    @keyframes snowFallA {
      0%   { transform: translate(0px, -24px) rotate(0deg); opacity: 0; }
      12%  { opacity: 0.9; }
      50%  { transform: translate(-20px, 165px) rotate(90deg); opacity: 0.85; }
      88%  { opacity: 0.78; }
      100% { transform: translate(12px, 350px) rotate(180deg); opacity: 0; }
    }
    @keyframes snowFallB {
      0%   { transform: translate(0px, -24px) rotate(0deg); opacity: 0; }
      12%  { opacity: 0.84; }
      50%  { transform: translate(22px, 165px) rotate(-90deg); opacity: 0.78; }
      88%  { opacity: 0.72; }
      100% { transform: translate(-12px, 350px) rotate(-180deg); opacity: 0; }
    }
    @keyframes twinkleStar {
      0%, 100% { transform: scale(1); opacity: 1; }
      50% { transform: scale(0.55); opacity: 0.35; }
    }"""
        tree_fill = "#10b981" if dark else "#059669"
        tree_fill2 = "#059669" if dark else "#047857"
        trunk = "#92400e" if dark else "#78350f"
        gold = "#fde047" if dark else "#d97706"
        red = "#fb7185" if dark else "#dc2626"
        cyan = "#7dd3fc" if dark else "#0284c7"
        snow_c = "#f8fafc" if dark else "#38bdf8"

        # Minimalist layered geometric Christmas tree on the right-bottom
        parts = [
            '      <g transform="translate(1070, 178)">',
            f'        <rect x="-8" y="88" width="16" height="22" rx="3" fill="{trunk}" opacity="0.85" />',
            f'        <polygon points="0,12 -58,92 58,92" fill="{tree_fill2}" opacity="0.72" />',
            f'        <polygon points="0,-16 -46,56 46,56" fill="{tree_fill}" opacity="0.82" />',
            f'        <polygon points="0,-42 -32,20 32,20" fill="{tree_fill}" opacity="0.92" />',
            # Glowing star topper
            '        <g transform="translate(0, -48)"><g class="twinkle" style="animation-duration:2.2s;">'
            f'<path d="M 0 -13 L 3.5 -3.5 L 13 0 L 3.5 3.5 L 0 13 L -3.5 3.5 L -13 0 L -3.5 -3.5 Z" fill="{gold}" />'
            "</g></g>",
            # Twinkling ornaments
            f'        <g transform="translate(-14, 8)"><g class="twinkle" style="animation-duration:2.4s;animation-delay:-0.4s;"><circle cx="0" cy="0" r="4.2" fill="{red}" /></g></g>',
            f'        <g transform="translate(16, 18)"><g class="twinkle" style="animation-duration:2.9s;animation-delay:-1.2s;"><circle cx="0" cy="0" r="4" fill="{gold}" /></g></g>',
            f'        <g transform="translate(-24, 44)"><g class="twinkle" style="animation-duration:2.6s;animation-delay:-0.8s;"><circle cx="0" cy="0" r="4.5" fill="{gold}" /></g></g>',
            f'        <g transform="translate(6, 46)"><g class="twinkle" style="animation-duration:2.1s;animation-delay:-1.7s;"><circle cx="0" cy="0" r="4" fill="{cyan}" /></g></g>',
            f'        <g transform="translate(28, 52)"><g class="twinkle" style="animation-duration:2.8s;animation-delay:-0.3s;"><circle cx="0" cy="0" r="4.2" fill="{red}" /></g></g>',
            f'        <g transform="translate(-30, 76)"><g class="twinkle" style="animation-duration:2.3s;animation-delay:-1.5s;"><circle cx="0" cy="0" r="4.2" fill="{cyan}" /></g></g>',
            f'        <g transform="translate(0, 78)"><g class="twinkle" style="animation-duration:2.7s;animation-delay:-0.6s;"><circle cx="0" cy="0" r="4.5" fill="{red}" /></g></g>',
            f'        <g transform="translate(32, 78)"><g class="twinkle" style="animation-duration:2.5s;animation-delay:-1.1s;"><circle cx="0" cy="0" r="4" fill="{gold}" /></g></g>',
            "      </g>",
        ]

        # Ambient twinkling stars in upper sky
        for sx, sy, sc, dur, delay in (
            (570, 52, 0.75, 2.6, -0.5),
            (690, 42, 0.65, 3.1, -1.4),
            (815, 58, 0.90, 2.4, -0.9),
            (935, 38, 0.75, 2.9, -1.8),
            (1145, 50, 0.85, 2.5, -0.2),
        ):
            parts.append(
                f'      <g transform="translate({sx}, {sy})">'
                f'<g class="twinkle" style="animation-duration:{dur}s;animation-delay:{delay}s;">'
                f'<g transform="scale({sc})">'
                f'<path d="M 0 -9 L 2.2 -2.2 L 9 0 L 2.2 2.2 L 0 9 L -2.2 2.2 L -9 0 L -2.2 -2.2 Z" fill="{gold}" />'
                f"</g></g></g>"
            )

        # Gentle falling snow crystals & flakes
        crystal = (
            f'<g stroke="{snow_c}" stroke-width="1.3" stroke-linecap="round">'
            '<line x1="0" y1="-7" x2="0" y2="7" />'
            '<line x1="-6" y1="-3.5" x2="6" y2="3.5" />'
            '<line x1="-6" y1="3.5" x2="6" y2="-3.5" />'
            "</g>"
        )
        for x, scale, cls, dur, delay, is_c in (
            (120, 0.85, "snow-a", 10.6, -1.3, True),
            (260, 0.70, "snow-b", 12.8, -5.2, False),
            (410, 0.90, "snow-a", 9.8, -7.0, True),
            (550, 0.75, "snow-b", 12.0, -2.5, False),
            (660, 1.00, "snow-a", 9.4, -0.8, True),
            (760, 0.75, "snow-b", 11.6, -6.1, False),
            (855, 0.95, "snow-a", 10.2, -3.4, True),
            (945, 0.72, "snow-b", 12.4, -8.5, False),
            (1020, 0.88, "snow-a", 9.6, -2.0, True),
            (1135, 0.92, "snow-b", 11.0, -4.9, True),
        ):
            shape = crystal if is_c else f'<circle cx="0" cy="0" r="3" fill="{snow_c}" opacity="0.72" />'
            parts.append(
                f'      <g transform="translate({x}, 0)">'
                f'<g class="{cls}" style="animation-duration:{dur}s;animation-delay:{delay}s;">'
                f'<g transform="scale({scale})">{shape}</g>'
                f"</g></g>"
            )
        return css, "\n".join(parts)

    if theme == "newyear":
        css = """
    .confetti-a { animation: confFallA 9.5s linear infinite; }
    .confetti-b { animation: confFallB 11.5s linear infinite; }
    .sun-glow { animation: sunPulse 5s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }
    @keyframes confFallA {
      0%   { transform: translate(0px, -24px) rotate(0deg); opacity: 0; }
      12%  { opacity: 0.92; }
      50%  { transform: translate(-30px, 165px) rotate(180deg); opacity: 0.85; }
      88%  { opacity: 0.78; }
      100% { transform: translate(-55px, 350px) rotate(360deg); opacity: 0; }
    }
    @keyframes confFallB {
      0%   { transform: translate(0px, -24px) rotate(20deg); opacity: 0; }
      12%  { opacity: 0.86; }
      50%  { transform: translate(26px, 165px) rotate(-160deg); opacity: 0.8; }
      88%  { opacity: 0.75; }
      100% { transform: translate(-10px, 350px) rotate(-320deg); opacity: 0; }
    }
    @keyframes sunPulse {
      0%, 100% { transform: scale(1); opacity: 0.24; }
      50% { transform: scale(1.08); opacity: 0.36; }
    }"""
        sun_col = "#fbbf24" if dark else "#f59e0b"
        sun_core = "#f43f5e" if dark else "#ef4444"
        parts = [
            # Hatsuhinode (First Sunrise) glowing emblem on right horizon
            '      <g transform="translate(1065, 196)">'
            f'<g class="sun-glow"><circle cx="0" cy="0" r="88" fill="{sun_col}" /></g>'
            f'<circle cx="0" cy="0" r="46" fill="{sun_core}" opacity="0.22" />'
            "</g>"
        ]
        colors = ("#fde047", "#fbbf24", "#fb7185", "#f8fafc") if dark else ("#f59e0b", "#dc2626", "#fbbf24", "#ec4899")
        diamond = "M 0 -7 L 5 0 L 0 7 L -5 0 Z"
        for x, scale, cls, dur, delay, ci in (
            (130, 0.85, "confetti-a", 9.6, -1.1, 0),
            (270, 0.75, "confetti-b", 11.4, -4.2, 2),
            (430, 0.90, "confetti-a", 8.9, -6.5, 1),
            (580, 0.80, "confetti-b", 10.8, -2.0, 3),
            (690, 1.05, "confetti-a", 9.2, -0.7, 0),
            (780, 0.85, "confetti-b", 11.0, -5.8, 2),
            (865, 0.95, "confetti-a", 8.8, -3.2, 1),
            (945, 0.78, "confetti-b", 11.8, -7.9, 0),
            (1025, 1.00, "confetti-a", 9.4, -2.5, 2),
            (1105, 0.88, "confetti-b", 10.4, -5.0, 1),
            (1160, 0.90, "confetti-a", 9.0, -0.4, 0),
        ):
            parts.append(
                f'      <g transform="translate({x}, 0)">'
                f'<g class="{cls}" style="animation-duration:{dur}s;animation-delay:{delay}s;">'
                f'<g transform="scale({scale})"><path d="{diamond}" fill="{colors[ci]}" /></g>'
                f"</g></g>"
            )
        return css, "\n".join(parts)

    if theme == "halloween":
        css = """
    .bat-fly { animation: batFloat 8.5s ease-in-out infinite; }
    .ember { animation: emberRise 7s ease-in-out infinite; }
    @keyframes batFloat {
      0%, 100% { transform: translate(0px, 0px) rotate(-4deg); }
      50% { transform: translate(-24px, -14px) rotate(6deg); }
    }
    @keyframes emberRise {
      0%   { transform: translate(0px, 20px); opacity: 0; }
      20%  { opacity: 0.9; }
      80%  { opacity: 0.75; }
      100% { transform: translate(12px, -95px); opacity: 0; }
    }"""
        moon_c = "#fef08a" if dark else "#f59e0b"
        moon_cut = "#1d1035" if dark else "#faf5ff"
        bat_c = "#c084fc" if dark else "#6b21a8"
        ember1 = "#fb923c" if dark else "#ea580c"
        ember2 = "#a3e635" if dark else "#65a30d"
        bat_path = "M 0 2 C -4 -5, -11 -7, -18 -2 C -12 -1, -10 3, -7 5 C -4 2, -2 3, 0 5 C 2 3, 4 2, 7 5 C 10 3, 12 -1, 18 -2 C 11 -7, 4 -5, 0 2 Z"
        parts = [
            # Crescent moon on upper right
            '      <g transform="translate(1080, 68)">'
            f'<circle cx="0" cy="0" r="28" fill="{moon_c}" opacity="0.88" />'
            f'<circle cx="10" cy="-6" r="24" fill="{moon_cut}" />'
            "</g>"
        ]
        for bx, by, sc, dur, delay in (
            (820, 86, 0.9, 7.6, -1.2),
            (925, 58, 0.72, 8.8, -3.5),
            (995, 110, 1.05, 7.0, -0.4),
            (1140, 130, 0.78, 8.2, -2.7),
        ):
            parts.append(
                f'      <g transform="translate({bx}, {by})">'
                f'<g class="bat-fly" style="animation-duration:{dur}s;animation-delay:{delay}s;">'
                f'<g transform="scale({sc})"><path d="{bat_path}" fill="{bat_c}" opacity="0.85" /></g>'
                f"</g></g>"
            )
        for ex, ey, rad, dur, delay, col in (
            (580, 290, 3.0, 6.8, -1.0, ember1),
            (690, 280, 2.5, 7.6, -3.1, ember2),
            (795, 295, 3.2, 6.4, -4.5, ember1),
            (890, 275, 2.6, 8.0, -2.2, ember2),
            (980, 290, 3.0, 7.2, -5.2, ember1),
            (1070, 280, 2.8, 6.9, -0.8, ember2),
            (1145, 290, 3.0, 7.8, -3.8, ember1),
        ):
            parts.append(
                f'      <g transform="translate({ex}, {ey})">'
                f'<g class="ember" style="animation-duration:{dur}s;animation-delay:{delay}s;">'
                f'<circle cx="0" cy="0" r="{rad*2:.1f}" fill="{col}" opacity="0.22" />'
                f'<circle cx="0" cy="0" r="{rad:.1f}" fill="{col}" />'
                f"</g></g>"
            )
        return css, "\n".join(parts)

    # Default: winter snowflakes
    css = """
    .snow-a { animation: snowFallA 10.5s linear infinite; }
    .snow-b { animation: snowFallB 13s linear infinite; }
    @keyframes snowFallA {
      0%   { transform: translate(0px, -24px) rotate(0deg); opacity: 0; }
      12%  { opacity: 0.92; }
      50%  { transform: translate(-22px, 165px) rotate(90deg); opacity: 0.86; }
      88%  { opacity: 0.8; }
      100% { transform: translate(12px, 350px) rotate(180deg); opacity: 0; }
    }
    @keyframes snowFallB {
      0%   { transform: translate(0px, -24px) rotate(0deg); opacity: 0; }
      12%  { opacity: 0.85; }
      50%  { transform: translate(24px, 165px) rotate(-90deg); opacity: 0.78; }
      88%  { opacity: 0.72; }
      100% { transform: translate(-14px, 350px) rotate(-180deg); opacity: 0; }
    }"""
    c_crystal = "#e0f2fe" if dark else "#0284c7"
    c_dot = "#ffffff" if dark else "#38bdf8"
    crystal = (
        f'<g stroke="{c_crystal}" stroke-width="1.4" stroke-linecap="round">'
        '<line x1="0" y1="-8" x2="0" y2="8" />'
        '<line x1="-6.9" y1="-4" x2="6.9" y2="4" />'
        '<line x1="-6.9" y1="4" x2="6.9" y2="-4" />'
        "</g>"
        f'<circle cx="0" cy="0" r="1.8" fill="{c_crystal}" />'
    )
    specs = [
        (95, 0.95, "snow-a", 10.2, -1.5, True),
        (185, 0.75, "snow-b", 12.8, -5.1, False),
        (290, 0.85, "snow-a", 11.0, -7.8, True),
        (395, 0.65, "snow-b", 13.4, -2.4, False),
        (495, 0.90, "snow-a", 9.8, -6.0, True),
        (580, 1.10, "snow-b", 11.4, -0.9, True),
        (650, 0.70, "snow-a", 12.6, -8.3, False),
        (720, 1.00, "snow-a", 9.6, -3.5, True),
        (785, 0.80, "snow-b", 12.0, -9.2, False),
        (845, 1.15, "snow-a", 9.2, -2.0, True),
        (905, 0.78, "snow-b", 11.8, -5.8, False),
        (960, 0.95, "snow-a", 10.4, -4.1, True),
        (1015, 0.72, "snow-b", 13.0, -10.0, False),
        (1065, 1.05, "snow-a", 9.4, -2.8, True),
        (1115, 0.82, "snow-b", 11.6, -6.7, False),
        (1160, 0.92, "snow-a", 10.0, -0.5, True),
        (690, 0.68, "snow-b", 13.6, -11.2, False),
        (930, 0.84, "snow-a", 10.8, -7.4, True),
    ]
    snow_dot = f'<circle cx="0" cy="0" r="3.4" fill="{c_dot}" opacity="0.72" />'
    parts = [
        f'      <g transform="translate({x}, 0)">'
        f'<g class="{cls}" style="animation-duration:{dur}s;animation-delay:{delay}s;">'
        f'<g transform="scale({scale})">{crystal if is_c else snow_dot}</g>'
        f"</g></g>"
        for x, scale, cls, dur, delay, is_c in specs
    ]
    return css, "\n".join(parts)


def render_header_svg(pal: SeasonPalette, dark: bool) -> str:
    s = "d" if dark else "l"
    bg0 = pal.d_bg0 if dark else pal.l_bg0
    bg1 = pal.d_bg1 if dark else pal.l_bg1
    bg2 = pal.d_bg2 if dark else pal.l_bg2
    glow1 = pal.d_glow1 if dark else pal.l_glow1
    glow2 = pal.d_glow2 if dark else pal.l_glow2
    name0 = pal.d_name0 if dark else pal.l_name0
    name1 = pal.d_name1 if dark else pal.l_name1
    name2 = pal.d_name2 if dark else pal.l_name2
    accent = pal.d_accent if dark else pal.l_accent
    curve0 = pal.d_curve0 if dark else pal.l_curve0
    curve1 = pal.d_curve1 if dark else pal.l_curve1
    curve2 = pal.d_curve2 if dark else pal.l_curve2
    sec_curve = pal.d_sec_curve if dark else pal.l_sec_curve
    pill_dot = pal.d_pill_dot if dark else pal.l_pill_dot
    pill_txt = pal.d_pill_txt if dark else pal.l_pill_txt
    border = pal.d_border if dark else pal.l_border

    grid_stroke = "#94a3b8" if dark else "#475569"
    pill_bg = "#1e293b" if dark else "#ffffff"
    pill_bg_op = "0.82" if dark else "0.9"
    pill_border = pal.d_border if dark else pal.l_pill_border
    pill_border_op = "0.35" if dark else "1"
    title_col = "#f8fafc" if dark else "#0f172a"
    sub_en = "#cbd5e1" if dark else "#334155"
    sub_jp = "#94a3b8" if dark else "#64748b"
    stack_col = "#64748b"
    border_op = "0.24" if dark else "1"
    # Wider pill width for longer holiday strings like HAPPY NEW YEAR
    pill_w = max(248, 56 + len(pal.pill_text) * 9)

    extra_css, particles_svg = seasonal_particles_header(pal.key, dark=dark)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 320" width="1200" height="320" role="img" aria-label="Hi, I'm Genie — Software Engineer × Economic Model Analysis">
  <defs>
    <linearGradient id="bg-grad-{s}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{bg0}" />
      <stop offset="52%" stop-color="{bg1}" />
      <stop offset="100%" stop-color="{bg2}" />
    </linearGradient>

    <radialGradient id="glow1-{s}" cx="82%" cy="26%" r="44%">
      <stop offset="0%" stop-color="{glow1}" stop-opacity="0.25" />
      <stop offset="62%" stop-color="{glow1}" stop-opacity="0.06" />
      <stop offset="100%" stop-color="{glow1}" stop-opacity="0" />
    </radialGradient>

    <radialGradient id="glow2-{s}" cx="18%" cy="84%" r="44%">
      <stop offset="0%" stop-color="{glow2}" stop-opacity="0.2" />
      <stop offset="62%" stop-color="{glow2}" stop-opacity="0.05" />
      <stop offset="100%" stop-color="{glow2}" stop-opacity="0" />
    </radialGradient>

    <linearGradient id="name-grad-{s}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{name0}" />
      <stop offset="50%" stop-color="{name1}" />
      <stop offset="100%" stop-color="{name2}" />
    </linearGradient>

    <linearGradient id="curve-primary-{s}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{curve0}" stop-opacity="0.14" />
      <stop offset="45%" stop-color="{curve0}" stop-opacity="0.92" />
      <stop offset="80%" stop-color="{curve1}" stop-opacity="0.92" />
      <stop offset="100%" stop-color="{curve2}" stop-opacity="0.88" />
    </linearGradient>

    <linearGradient id="curve-secondary-{s}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{sec_curve}" stop-opacity="0.06" />
      <stop offset="55%" stop-color="{sec_curve}" stop-opacity="0.62" />
      <stop offset="100%" stop-color="{curve0}" stop-opacity="0.32" />
    </linearGradient>

    <linearGradient id="area-fill-{s}" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{curve0}" stop-opacity="0.2" />
      <stop offset="100%" stop-color="{curve0}" stop-opacity="0" />
    </linearGradient>

    <linearGradient id="bar-grad-{s}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{name0}" />
      <stop offset="50%" stop-color="{name1}" />
      <stop offset="100%" stop-color="{name2}" />
    </linearGradient>

    <clipPath id="card-clip-{s}">
      <rect x="0" y="0" width="1200" height="320" rx="20" />
    </clipPath>
  </defs>

  <style>
    .grid-line {{ stroke: {grid_stroke}; stroke-opacity: 0.08; stroke-width: 1; }}
    .curve-draw {{ stroke-dasharray: 1200; stroke-dashoffset: 1200; animation: drawCurve 2.2s cubic-bezier(0.22, 1, 0.36, 1) forwards; }}
    .curve-draw-delay {{ stroke-dasharray: 1200; stroke-dashoffset: 1200; animation: drawCurve 2.6s 0.3s cubic-bezier(0.22, 1, 0.36, 1) forwards; }}
    .float-slow {{ animation: floatY 6s ease-in-out infinite; }}
    .pulse-node {{ animation: pulse 2.8s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
    .pulse-node-2 {{ animation: pulse 3.2s 0.9s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
    .pulse-node-3 {{ animation: pulse 2.6s 1.6s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
    .cursor {{ animation: blink 1.1s step-end infinite; }}
    @keyframes drawCurve {{ to {{ stroke-dashoffset: 0; }} }}
    @keyframes floatY {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-6px); }} }}
    @keyframes pulse {{ 0%, 100% {{ transform: scale(1); opacity: 0.8; }} 50% {{ transform: scale(1.45); opacity: 0.2; }} }}
    @keyframes blink {{ 0%, 50% {{ opacity: 1; }} 50.01%, 100% {{ opacity: 0; }} }}{extra_css}
  </style>

  <g clip-path="url(#card-clip-{s})">
    <rect x="0" y="0" width="1200" height="320" fill="url(#bg-grad-{s})" />
    <rect x="0" y="0" width="1200" height="320" fill="url(#glow1-{s})" />
    <rect x="0" y="0" width="1200" height="320" fill="url(#glow2-{s})" />

    <g>
      <line class="grid-line" x1="0" y1="64" x2="1200" y2="64" />
      <line class="grid-line" x1="0" y1="128" x2="1200" y2="128" />
      <line class="grid-line" x1="0" y1="192" x2="1200" y2="192" />
      <line class="grid-line" x1="0" y1="256" x2="1200" y2="256" />
      <line class="grid-line" x1="200" y1="0" x2="200" y2="320" />
      <line class="grid-line" x1="400" y1="0" x2="400" y2="320" />
      <line class="grid-line" x1="600" y1="0" x2="600" y2="320" />
      <line class="grid-line" x1="800" y1="0" x2="800" y2="320" />
      <line class="grid-line" x1="1000" y1="0" x2="1000" y2="320" />
    </g>

    <g class="float-slow">
      <path d="M 520 284 C 610 256, 655 190, 740 202 C 820 214, 868 118, 955 130 C 1030 140, 1085 74, 1170 80 L 1200 84 L 1200 320 L 520 320 Z" fill="url(#area-fill-{s})" />
      <path class="curve-draw" d="M 520 284 C 610 256, 655 190, 740 202 C 820 214, 868 118, 955 130 C 1030 140, 1085 74, 1170 80 L 1200 84" fill="none" stroke="url(#curve-primary-{s})" stroke-width="3.2" stroke-linecap="round" />
      <path class="curve-draw-delay" d="M 560 302 C 655 286, 710 238, 795 242 C 885 246, 932 172, 1025 184 C 1090 192, 1140 136, 1200 140" fill="none" stroke="url(#curve-secondary-{s})" stroke-width="2" stroke-dasharray="6 6" stroke-linecap="round" />

      <circle class="pulse-node" cx="740" cy="202" r="10" fill="{curve0}" />
      <circle cx="740" cy="202" r="4.5" fill="#ffffff" stroke="{curve0}" stroke-width="2" />

      <circle class="pulse-node-2" cx="955" cy="130" r="11" fill="{curve1}" />
      <circle cx="955" cy="130" r="5" fill="#ffffff" stroke="{curve1}" stroke-width="2" />

      <circle class="pulse-node-3" cx="1142" cy="82" r="10" fill="{curve2}" />
      <circle cx="1142" cy="82" r="4.5" fill="#ffffff" stroke="{curve2}" stroke-width="2" />
    </g>

    <!-- Seasonal / Holiday Animated Particles ({pal.key}) -->
    <g>
{particles_svg}
    </g>

    <!-- Top Badge Pill -->
    <g transform="translate(64, 46)">
      <rect x="0" y="0" width="{pill_w}" height="30" rx="15" fill="{pill_bg}" fill-opacity="{pill_bg_op}" stroke="{pill_border}" stroke-opacity="{pill_border_op}" stroke-width="1.2" />
      <circle cx="18" cy="15" r="4.5" fill="{pill_dot}" />
      <text x="32" y="19.5" fill="{pill_txt}" font-family="'JetBrains Mono','SFMono-Regular',Consolas,monospace" font-size="12" font-weight="600" letter-spacing="0.8">{escape(pal.pill_text)}</text>
    </g>

    <!-- Main Typography -->
    <text x="64" y="148" fill="{title_col}" font-family="'Inter','Segoe UI','Hiragino Sans','Noto Sans JP',-apple-system,sans-serif" font-size="56" font-weight="800" letter-spacing="-1">
      Hi, I'm <tspan fill="url(#name-grad-{s})">Genie</tspan><tspan class="cursor" fill="{accent}" dx="4">_</tspan>
    </text>

    <text x="66" y="194" fill="{sub_en}" font-family="'Inter','Segoe UI',-apple-system,sans-serif" font-size="21" font-weight="500">
      Software Engineer  <tspan fill="{accent}">×</tspan>  Economic Model Analysis
    </text>
    <text x="66" y="226" fill="{sub_jp}" font-family="'Hiragino Sans','Noto Sans JP','Yu Gothic',sans-serif" font-size="16" font-weight="400">
      ソフトウェアエンジニアリング × 経済モデル分析
    </text>

    <rect x="66" y="256" width="160" height="4" rx="2" fill="url(#bar-grad-{s})" />
    <text x="66" y="286" fill="{stack_col}" font-family="'JetBrains Mono','SFMono-Regular',Consolas,monospace" font-size="12">
      TypeScript • Go • Python • Java • PHP • AWS • GCP • Sakura Editor
    </text>

    <rect x="0.75" y="0.75" width="1198.5" height="318.5" rx="19.5" fill="none" stroke="{border}" stroke-opacity="{border_op}" stroke-width="1.5" />
  </g>
</svg>
'''


def render_footer_svg(pal: SeasonPalette, dark: bool) -> str:
    s = "d" if dark else "l"
    bg = pal.d_bg0 if dark else pal.l_bg0
    w1_0 = pal.d_curve0 if dark else pal.l_curve0
    w1_1 = pal.d_curve1 if dark else pal.l_curve1
    w1_2 = pal.d_curve2 if dark else pal.l_curve2
    w2_0 = pal.d_bg0 if dark else pal.l_wave2_0
    w2_1 = pal.d_bg1 if dark else pal.l_wave2_1
    w2_2 = pal.d_bg2 if dark else pal.l_wave2_2
    txt_col = "#e2e8f0" if dark else "#334155"
    border = pal.d_border if dark else pal.l_border
    border_op = "0.22" if dark else "1"

    acc_color = pal.d_accent if dark else pal.l_accent
    if pal.key == "spring":
        shape = f'<path d="M 0 -6 C 5 -5, 6 1, 1.5 6 C 0 4, 0 4, -1.5 6 C -6 1, -5 -5, 0 -6 Z" fill="{acc_color}" />'
    elif pal.key == "autumn":
        shape = f'<path d="M 0 -7 L 1.5 -2.5 L 6 -4 L 2.5 -0.5 L 6.5 2 L 2 2 L 2.5 6 L 0 3.5 L -2.5 6 L -2 2 L -6.5 2 L -2.5 -0.5 L -6 -4 L -1.5 -2.5 Z" fill="{acc_color}" />'
    elif pal.key in ("christmas", "newyear"):
        star_col = "#fde047" if dark else "#d97706"
        shape = f'<path d="M 0 -6 L 1.6 -1.6 L 6 0 L 1.6 1.6 L 0 6 L -1.6 1.6 L -6 0 L -1.6 -1.6 Z" fill="{star_col}" />'
    elif pal.key == "halloween":
        shape = f'<circle cx="0" cy="0" r="3" fill="{acc_color}" />'
    elif pal.key == "winter":
        shape = f'<circle cx="0" cy="0" r="2.8" fill="{"#e0f2fe" if dark else "#0284c7"}" />'
    else:
        shape = f'<circle cx="0" cy="0" r="2.8" fill="{"#fde047" if dark else "#0ea5e9"}" />'

    fp_svg = "\n".join(
        f'      <g transform="translate({x}, 0)">'
        f'<g class="fp" style="animation-duration:{dur}s;animation-delay:{delay}s;">{shape}</g>'
        f"</g>"
        for x, delay, dur in (
            (110, -1.0, 6.2),
            (240, -3.2, 7.0),
            (380, -0.6, 5.8),
            (510, -4.1, 6.8),
            (690, -2.0, 6.4),
            (820, -4.8, 7.2),
            (950, -1.5, 6.0),
            (1080, -3.7, 6.6),
        )
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 110" width="1200" height="110" role="img" aria-label="Thanks for visiting">
  <defs>
    <linearGradient id="wave-1-{s}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{w1_0}" stop-opacity="0.3" />
      <stop offset="50%" stop-color="{w1_1}" stop-opacity="0.34" />
      <stop offset="100%" stop-color="{w1_2}" stop-opacity="0.3" />
    </linearGradient>
    <linearGradient id="wave-2-{s}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{w2_0}" stop-opacity="0.9" />
      <stop offset="50%" stop-color="{w2_1}" stop-opacity="0.94" />
      <stop offset="100%" stop-color="{w2_2}" stop-opacity="0.88" />
    </linearGradient>
    <clipPath id="footer-clip-{s}">
      <rect x="0" y="0" width="1200" height="110" rx="16" />
    </clipPath>
  </defs>
  <style>
    .wave-move-a {{ animation: waveShiftA 8s ease-in-out infinite alternate; }}
    .wave-move-b {{ animation: waveShiftB 11s ease-in-out infinite alternate; }}
    .fp {{ animation: fpDrift 6.5s linear infinite; }}
    @keyframes waveShiftA {{ 0% {{ transform: translateX(0px); }} 100% {{ transform: translateX(-48px); }} }}
    @keyframes waveShiftB {{ 0% {{ transform: translateX(-36px); }} 100% {{ transform: translateX(18px); }} }}
    @keyframes fpDrift {{
      0%   {{ transform: translate(0px, -10px) rotate(0deg); opacity: 0; }}
      15%  {{ opacity: 0.85; }}
      85%  {{ opacity: 0.75; }}
      100% {{ transform: translate(-24px, 118px) rotate(180deg); opacity: 0; }}
    }}
  </style>
  <g clip-path="url(#footer-clip-{s})">
    <rect x="0" y="0" width="1200" height="110" fill="{bg}" />
    <path class="wave-move-a" d="M -60 46 Q 120 12, 300 44 T 660 42 T 1020 46 T 1320 40 L 1320 110 L -60 110 Z" fill="url(#wave-1-{s})" />
    <path class="wave-move-b" d="M -60 62 Q 160 34, 380 60 T 820 56 T 1260 62 L 1320 110 L -60 110 Z" fill="url(#wave-2-{s})" />
    <g>
{fp_svg}
    </g>
    <text x="600" y="76" text-anchor="middle" fill="{txt_col}" font-family="'Inter','Hiragino Sans','Noto Sans JP',sans-serif" font-size="14" font-weight="500" letter-spacing="0.4">
      {escape(pal.footer_jp)}
    </text>
    <rect x="0.75" y="0.75" width="1198.5" height="108.5" rx="15.5" fill="none" stroke="{border}" stroke-opacity="{border_op}" stroke-width="1.5" />
  </g>
</svg>
'''


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate seasonal & holiday animated header/footer SVGs.")
    parser.add_argument(
        "--season",
        choices=["auto", "spring", "summer", "autumn", "winter", "christmas", "newyear", "halloween"],
        default="auto",
        help="Theme to render (default: auto based on JST date).",
    )
    args = parser.parse_args()

    theme_key = detect_jst_theme() if args.season == "auto" else args.season
    pal = SEASONS[theme_key]

    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    outputs = {
        "header-dark.svg": render_header_svg(pal, dark=True),
        "header-light.svg": render_header_svg(pal, dark=False),
        "footer-dark.svg": render_footer_svg(pal, dark=True),
        "footer-light.svg": render_footer_svg(pal, dark=False),
    }

    for filename, svg in outputs.items():
        path = ASSETS_DIR / filename
        path.write_text(svg, encoding="utf-8")
        print(f"Wrote {path.relative_to(ROOT)} (theme={theme_key})")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
