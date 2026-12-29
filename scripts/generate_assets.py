#!/usr/bin/env python3
"""
Generate compact, rich royal-purple Matrix (0101010) animated SVG assets
inspired by itsketii's original amethyst purple palette & gamer cat avatar.
"""

from __future__ import annotations

import html
import os
import random

OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets")
os.makedirs(OUT_DIR, exist_ok=True)


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def build_matrix_columns(
    seed: int,
    width: int,
    height: int,
    count: int = 34,
    chars_per_col: int = 16,
    font_size: int = 13,
    line_height: int = 15,
    min_dur: float = 5.5,
    max_dur: float = 12.0,
    opacity_scale: float = 1.0,
    x_offset: float = 0.0,
) -> str:
    rng = random.Random(seed)
    parts: list[str] = []
    step = width / max(count, 1)

    for i in range(count):
        x = round(x_offset + i * step + rng.uniform(2, max(3, step - 5)), 1)
        dur = round(rng.uniform(min_dur, max_dur), 2)
        delay = round(-rng.uniform(0, dur), 2)
        col_height = chars_per_col * line_height
        start_y = -col_height - rng.randint(6, 55)
        end_y = height + rng.randint(14, 70)
        col_opacity = round(rng.uniform(0.38, 0.92) * opacity_scale, 2)

        tspans: list[str] = []
        for j in range(chars_per_col):
            bit = rng.choice(["0", "1"])
            ratio = j / max(chars_per_col - 1, 1)
            if j == chars_per_col - 1:
                fill = "#fde8ff"
                weight = "700"
                op = "1"
            elif j >= chars_per_col - 3:
                fill = "#e9d5ff"
                weight = "600"
                op = f"{round(0.80 + ratio * 0.18, 2)}"
            elif ratio > 0.52:
                fill = "#c084fc"
                weight = "400"
                op = f"{round(0.50 + ratio * 0.35, 2)}"
            elif ratio > 0.24:
                fill = "#9333ea"
                weight = "400"
                op = f"{round(0.28 + ratio * 0.30, 2)}"
            else:
                fill = "#6b21a8"
                weight = "400"
                op = f"{round(0.14 + ratio * 0.22, 2)}"

            y_off = j * line_height
            tspans.append(
                f'<tspan x="{x}" y="{y_off}" fill="{fill}" font-weight="{weight}" opacity="{op}">{bit}</tspan>'
            )

        parts.append(
            f'<g opacity="{col_opacity}">'
            f'<text font-family="\'JetBrains Mono\',\'Fira Code\',Consolas,monospace" font-size="{font_size}">'
            f'{"".join(tspans)}'
            f'</text>'
            f'<animateTransform attributeName="transform" type="translate" '
            f'from="0 {start_y}" to="0 {end_y}" dur="{dur}s" begin="{delay}s" '
            f'repeatCount="indefinite" />'
            f'</g>'
        )

    return "\n    ".join(parts)


def build_sparkles(seed: int, width: int, height: int, count: int = 10) -> str:
    rng = random.Random(seed)
    parts: list[str] = []
    colors = ["#f9a8d4", "#f0abfc", "#e9d5ff", "#fde8ff", "#c084fc"]
    for _ in range(count):
        cx = round(rng.uniform(22, width - 22), 1)
        cy = round(rng.uniform(16, height - 16), 1)
        r = round(rng.uniform(2.4, 5.2), 1)
        color = rng.choice(colors)
        dur = round(rng.uniform(2.6, 5.0), 2)
        delay = round(rng.uniform(0, 3.0), 2)
        path = (
            f"M {cx} {cy - r} Q {cx} {cy} {cx + r} {cy} "
            f"Q {cx} {cy} {cx} {cy + r} Q {cx} {cy} {cx - r} {cy} "
            f"Q {cx} {cy} {cx} {cy - r} Z"
        )
        parts.append(
            f'<path d="{path}" fill="{color}">'
            f'<animate attributeName="opacity" values="0.2;0.95;0.2" '
            f'dur="{dur}s" begin="{delay}s" repeatCount="indefinite" />'
            f'</path>'
        )
    return "\n    ".join(parts)


def write_svg(filename: str, content: str) -> None:
    path = os.path.join(OUT_DIR, filename)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"wrote {filename}")


def generate_hero() -> None:
    w, h = 920, 238
    rain = build_matrix_columns(
        seed=42, width=w, height=h, count=38, chars_per_col=15,
        font_size=13, line_height=15, min_dur=5.6, max_dur=12.0, opacity_scale=0.95
    )
    sparkles = build_sparkles(seed=99, width=w, height=h, count=12)
    svg = f'''<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="{w}" y2="{h}" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#210d47" />
      <stop offset="50%" stop-color="#35166e" />
      <stop offset="100%" stop-color="#1d0b3e" />
    </linearGradient>
    <radialGradient id="aura1" cx="50%" cy="50%" r="52%">
      <stop offset="0%" stop-color="#9333ea" stop-opacity="0.40" />
      <stop offset="60%" stop-color="#6d28d9" stop-opacity="0.16" />
      <stop offset="100%" stop-color="#1d0b3e" stop-opacity="0" />
    </radialGradient>
    <radialGradient id="aura2" cx="18%" cy="28%" r="36%">
      <stop offset="0%" stop-color="#e879f9" stop-opacity="0.22" />
      <stop offset="100%" stop-color="#1d0b3e" stop-opacity="0" />
    </radialGradient>
    <linearGradient id="borderGlow" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#f5a9d0" stop-opacity="0.85" />
      <stop offset="50%" stop-color="#c084fc" stop-opacity="0.95" />
      <stop offset="100%" stop-color="#7c3aed" stop-opacity="0.8" />
    </linearGradient>
    <linearGradient id="titleGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#fdf4ff" />
      <stop offset="50%" stop-color="#f3e8ff" />
      <stop offset="100%" stop-color="#f9a8d4" />
    </linearGradient>
    <filter id="softGlow" x="-25%" y="-25%" width="150%" height="150%">
      <feGaussianBlur stdDeviation="1.8" result="blur" />
      <feMerge>
        <feMergeNode in="blur" />
        <feMergeNode in="SourceGraphic" />
      </feMerge>
    </filter>
    <clipPath id="cardClip">
      <rect x="0" y="0" width="{w}" height="{h}" rx="20" />
    </clipPath>
    <style>
      .float {{ animation: gentleFloat 6s ease-in-out infinite; }}
      .pulseDot {{ animation: softPulse 2.4s ease-in-out infinite; }}
      @keyframes gentleFloat {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-3px); }} }}
      @keyframes softPulse {{ 0%, 100% {{ opacity: 0.5; }} 50% {{ opacity: 1; }} }}
    </style>
  </defs>

  <g clip-path="url(#cardClip)">
    <rect width="{w}" height="{h}" fill="url(#bg)" />
    <rect width="{w}" height="{h}" fill="url(#aura1)" />
    <rect width="{w}" height="{h}" fill="url(#aura2)" />

    <g filter="url(#softGlow)">
    {rain}
    </g>

    {sparkles}

    <g class="float">
      <rect x="132" y="28" width="656" height="182" rx="20" fill="#230e49" fill-opacity="0.72" stroke="url(#borderGlow)" stroke-width="1.4" />
      <!-- Minimalist cat-ear silhouette -->
      <path d="M 164 28 L 172 13 L 184 28 M 184 28 L 196 13 L 204 28" stroke="#f9a8d4" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" fill="#2d135c" fill-opacity="0.92" />

      <!-- Pill -->
      <rect x="336" y="46" width="248" height="24" rx="12" fill="#3a1974" fill-opacity="0.9" stroke="#c084fc" stroke-opacity="0.7" stroke-width="1" />
      <circle class="pulseDot" cx="352" cy="58" r="3.4" fill="#f9a8d4" />
      <text x="464" y="62" text-anchor="middle" font-family="'JetBrains Mono','Fira Code',Consolas,monospace" font-size="11" fill="#f5f3ff" letter-spacing="0.6">Grand-Bassam, CI · 01010011</text>

      <!-- Name -->
      <text x="460" y="114" text-anchor="middle" font-family="Georgia,'Times New Roman',serif" font-size="42" font-weight="700" fill="url(#titleGrad)" letter-spacing="0.5">Kouadio Ketsia</text>

      <!-- Poetic subtitle -->
      <text x="460" y="146" text-anchor="middle" font-family="Georgia,'Times New Roman',serif" font-style="italic" font-size="15" fill="#f3e8ff">« Entre poésie binaire et lignes de code, je tisse des univers qui respirent. »</text>

      <line x1="270" y1="166" x2="650" y2="166" stroke="url(#borderGlow)" stroke-width="1" opacity="0.55" />
      <text x="460" y="189" text-anchor="middle" font-family="-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif" font-size="12" fill="#e9d5ff" letter-spacing="1.2">L2 INFORMATIQUE &amp; GÉNIE LOGICIEL  ·  FUTURE DATA ENGINEER</text>
    </g>
  </g>

  <rect x="0.8" y="0.8" width="{w - 1.6}" height="{h - 1.6}" rx="20" stroke="url(#borderGlow)" stroke-width="1.3" />
</svg>
'''
    write_svg("hero-matrix.svg", svg)


def generate_divider() -> None:
    w, h = 920, 14
    svg = f'''<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="lineG" x1="0" y1="0" x2="{w}" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#8b5cf6" stop-opacity="0" />
      <stop offset="30%" stop-color="#a855f7" stop-opacity="0.7" />
      <stop offset="50%" stop-color="#f9a8d4" stop-opacity="1" />
      <stop offset="70%" stop-color="#a855f7" stop-opacity="0.7" />
      <stop offset="100%" stop-color="#8b5cf6" stop-opacity="0" />
    </linearGradient>
    <linearGradient id="sweep" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#fde8ff" stop-opacity="0" />
      <stop offset="50%" stop-color="#fde8ff" stop-opacity="1" />
      <stop offset="100%" stop-color="#fde8ff" stop-opacity="0" />
    </linearGradient>
  </defs>
  <line x1="30" y1="7" x2="{w - 30}" y2="7" stroke="url(#lineG)" stroke-width="1.2" />
  <rect x="0" y="6" width="120" height="2" rx="1" fill="url(#sweep)">
    <animate attributeName="x" values="-120;{w}" dur="5s" repeatCount="indefinite" />
  </rect>
  <path d="M 460 1.5 Q 460 7 466 7 Q 460 7 460 12.5 Q 460 7 454 7 Q 460 7 460 1.5 Z" fill="#f9a8d4">
    <animate attributeName="opacity" values="0.55;1;0.55" dur="2.8s" repeatCount="indefinite" />
  </path>
</svg>
'''
    write_svg("divider-pulse.svg", svg)


def generate_section_header(filename: str, eyebrow: str, title: str) -> None:
    w, h = 920, 42
    svg = f'''<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="pillG" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#f9a8d4" />
      <stop offset="50%" stop-color="#c084fc" />
      <stop offset="100%" stop-color="#7c3aed" />
    </linearGradient>
  </defs>
  <text x="460" y="13" text-anchor="middle" font-family="'JetBrains Mono','Fira Code',Consolas,monospace" font-size="9.5" fill="#f0abfc" letter-spacing="2.0">{esc(eyebrow)}</text>
  <text x="460" y="33" text-anchor="middle" font-family="Georgia,'Times New Roman',serif" font-size="19.5" font-weight="700" fill="#faf5ff" letter-spacing="0.3">{esc(title)}</text>
  <rect x="404" y="38" width="112" height="2" rx="1" fill="url(#pillG)" opacity="0.85">
    <animate attributeName="opacity" values="0.45;1;0.45" dur="3.4s" repeatCount="indefinite" />
  </rect>
</svg>
'''
    write_svg(filename, svg)


def render_pills(items: list[str], start_x: int, start_y: int, max_x: int, bg: str, stroke: str, fg: str) -> str:
    parts: list[str] = []
    x = start_x
    y = start_y
    for label in items:
        w = max(54, len(label) * 7.4 + 20)
        if x + w > max_x:
            x = start_x
            y += 30
        parts.append(
            f'<rect x="{x}" y="{y}" width="{round(w, 1)}" height="23" rx="11.5" fill="{bg}" fill-opacity="0.88" stroke="{stroke}" stroke-width="1" />'
            f'<text x="{round(x + w / 2, 1)}" y="{y + 15.5}" text-anchor="middle" font-family="\'JetBrains Mono\',Consolas,monospace" font-size="10.8" fill="{fg}">{esc(label)}</text>'
        )
        x += round(w) + 7
    return "\n  ".join(parts)


def generate_about() -> None:
    w, h = 920, 208
    rain_left = build_matrix_columns(seed=201, width=506, height=h, count=18, chars_per_col=12, font_size=11, line_height=13, min_dur=6.0, max_dur=12.0, opacity_scale=0.38, x_offset=0)
    rain_learn = build_matrix_columns(seed=202, width=400, height=132, count=14, chars_per_col=9, font_size=11, line_height=13, min_dur=6.2, max_dur=11.5, opacity_scale=0.38, x_offset=520)
    rain_goal = build_matrix_columns(seed=203, width=400, height=66, count=14, chars_per_col=6, font_size=10, line_height=12, min_dur=5.8, max_dur=10.5, opacity_scale=0.40, x_offset=520)
    learning_pills = render_pills(
        ["SQL", "Django", "Odoo", "Docker", "Bases de données", "Git / GitHub"],
        start_x=544, start_y=64, max_x=894,
        bg="#381870", stroke="#c084fc", fg="#faf5ff"
    )
    svg = f'''<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="aBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#2c125c" />
      <stop offset="100%" stop-color="#1b0a3b" />
    </linearGradient>
    <linearGradient id="aGoalBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#3a1776" />
      <stop offset="100%" stop-color="#230d4b" />
    </linearGradient>
    <linearGradient id="aStroke" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#d8b4fe" stop-opacity="0.72" />
      <stop offset="100%" stop-color="#f9a8d4" stop-opacity="0.45" />
    </linearGradient>
    <clipPath id="clBio"><rect x="0.7" y="0.7" width="504.6" height="{h - 1.4}" rx="18" /></clipPath>
    <clipPath id="clLearn"><rect x="520" y="0.7" width="399.3" height="131" rx="18" /></clipPath>
    <clipPath id="clGoal"><rect x="520" y="141" width="399.3" height="66.3" rx="18" /></clipPath>
  </defs>

  <!-- Left panel: Poetic bio with Matrix rain -->
  <g clip-path="url(#clBio)">
    <rect x="0.7" y="0.7" width="504.6" height="{h - 1.4}" rx="18" fill="url(#aBg)" />
    {rain_left}
    <rect x="0.7" y="0.7" width="504.6" height="{h - 1.4}" rx="18" fill="#1e0b40" fill-opacity="0.34" />
  </g>
  <rect x="0.7" y="0.7" width="504.6" height="{h - 1.4}" rx="18" stroke="url(#aStroke)" stroke-width="1.2" />

  <text x="26" y="34" font-family="'JetBrains Mono',Consolas,monospace" font-size="10.5" fill="#f9a8d4" letter-spacing="1.6">✦  PRÉSENTATION</text>
  <text x="26" y="62" font-family="Georgia,'Times New Roman',serif" font-size="20.5" font-weight="700" fill="#faf5ff">De la donnée brute à l'émotion</text>
  <text x="26" y="94" font-family="-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif" font-size="13" fill="#f3e8ff">
    <tspan x="26" dy="0">Étudiante en L2 Informatique &amp; Génie Logiciel à l'IIT Grand-Bassam,</tspan>
    <tspan x="26" dy="20">je façonne des applications web et des bases de données comme on</tspan>
    <tspan x="26" dy="20">compose une mélodie : avec structure, douceur et curiosité.</tspan>
  </text>
  <text x="26" y="164" font-family="Georgia,'Times New Roman',serif" font-style="italic" font-size="12.7" fill="#e9d5ff">
    <tspan x="26" dy="0">Comprendre le besoin avant d'écrire la première ligne, apprendre sans</tspan>
    <tspan x="26" dy="18">relâche, et bâtir des outils utiles, fluides et lumineux.</tspan>
  </text>

  <!-- Right top: Learning with Matrix rain -->
  <g clip-path="url(#clLearn)">
    <rect x="520" y="0.7" width="399.3" height="131" rx="18" fill="url(#aBg)" />
    {rain_learn}
    <rect x="520" y="0.7" width="399.3" height="131" rx="18" fill="#1e0b40" fill-opacity="0.34" />
  </g>
  <rect x="520" y="0.7" width="399.3" height="131" rx="18" stroke="url(#aStroke)" stroke-width="1.2" />
  <text x="544" y="32" font-family="'JetBrains Mono',Consolas,monospace" font-size="10.5" fill="#e9d5ff" letter-spacing="1.6">✧  EN APPRENTISSAGE</text>
  <text x="544" y="51" font-family="Georgia,'Times New Roman',serif" font-style="italic" font-size="12" fill="#d8b4fe">Les savoirs que j'apprivoise jour après jour</text>
  {learning_pills}

  <!-- Right bottom: Goal with Matrix rain -->
  <g clip-path="url(#clGoal)">
    <rect x="520" y="141" width="399.3" height="66.3" rx="18" fill="url(#aGoalBg)" />
    {rain_goal}
    <rect x="520" y="141" width="399.3" height="66.3" rx="18" fill="#230e49" fill-opacity="0.32" />
  </g>
  <rect x="520" y="141" width="399.3" height="66.3" rx="18" stroke="#f9a8d4" stroke-opacity="0.65" stroke-width="1.2" />
  <circle cx="548" cy="174" r="4.8" fill="#f9a8d4">
    <animate attributeName="opacity" values="0.45;1;0.45" dur="2.5s" repeatCount="indefinite" />
  </circle>
  <text x="565" y="167" font-family="'JetBrains Mono',Consolas,monospace" font-size="10" fill="#f9a8d4" letter-spacing="1.4">CAP VERS DEMAIN</text>
  <text x="565" y="188" font-family="Georgia,'Times New Roman',serif" font-size="15.5" font-weight="700" fill="#faf5ff">Data Engineer  ·  Diplôme &amp; Excellence</text>
</svg>
'''
    write_svg("about-card.svg", svg)


def generate_skills_stack() -> None:
    w, h = 920, 200
    rain_stack = build_matrix_columns(seed=501, width=402, height=h, count=15, chars_per_col=12, font_size=11, line_height=13, min_dur=6.0, max_dur=11.5, opacity_scale=0.38, x_offset=0)
    rain_q1 = build_matrix_columns(seed=502, width=244, height=94, count=9, chars_per_col=8, font_size=10, line_height=12, min_dur=5.8, max_dur=10.5, opacity_scale=0.36, x_offset=416)
    rain_q2 = build_matrix_columns(seed=503, width=244, height=94, count=9, chars_per_col=8, font_size=10, line_height=12, min_dur=6.2, max_dur=11.2, opacity_scale=0.36, x_offset=675)
    rain_q3 = build_matrix_columns(seed=504, width=244, height=94, count=9, chars_per_col=8, font_size=10, line_height=12, min_dur=6.4, max_dur=12.0, opacity_scale=0.36, x_offset=416)
    rain_q4 = build_matrix_columns(seed=505, width=244, height=94, count=9, chars_per_col=8, font_size=10, line_height=12, min_dur=5.6, max_dur=10.8, opacity_scale=0.38, x_offset=675)

    stack_pills = render_pills(
        ["Python", "Dart", "Flutter", "C#", "Java", "C", "HTML", "CSS", "JavaScript", "Bootstrap", "SQL"],
        start_x=26, start_y=66, max_x=384,
        bg="#381870", stroke="#c084fc", fg="#faf5ff"
    )
    svg = f'''<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="skBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#2c125c" />
      <stop offset="100%" stop-color="#1b0a3b" />
    </linearGradient>
    <linearGradient id="skHiBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#3a1776" />
      <stop offset="100%" stop-color="#230d4b" />
    </linearGradient>
    <linearGradient id="skStroke" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#d8b4fe" stop-opacity="0.72" />
      <stop offset="100%" stop-color="#f9a8d4" stop-opacity="0.42" />
    </linearGradient>
    <clipPath id="clSt"><rect x="0.7" y="0.7" width="401" height="{h - 1.4}" rx="18" /></clipPath>
    <clipPath id="clQ1"><rect x="416" y="0.7" width="244" height="94" rx="16" /></clipPath>
    <clipPath id="clQ2"><rect x="675" y="0.7" width="244.3" height="94" rx="16" /></clipPath>
    <clipPath id="clQ3"><rect x="416" y="105" width="244" height="94.3" rx="16" /></clipPath>
    <clipPath id="clQ4"><rect x="675" y="105" width="244.3" height="94.3" rx="16" /></clipPath>
  </defs>

  <!-- Left: Stack -->
  <g clip-path="url(#clSt)">
    <rect x="0.7" y="0.7" width="401" height="{h - 1.4}" rx="18" fill="url(#skBg)" />
    {rain_stack}
    <rect x="0.7" y="0.7" width="401" height="{h - 1.4}" rx="18" fill="#1e0b40" fill-opacity="0.34" />
  </g>
  <rect x="0.7" y="0.7" width="401" height="{h - 1.4}" rx="18" stroke="url(#skStroke)" stroke-width="1.2" />
  <text x="26" y="32" font-family="'JetBrains Mono',Consolas,monospace" font-size="10.5" fill="#e9d5ff" letter-spacing="1.6">✦  MA PALETTE TECHNIQUE</text>
  <text x="26" y="52" font-family="Georgia,'Times New Roman',serif" font-style="italic" font-size="12" fill="#d8b4fe">Mes langages &amp; outils de prédilection</text>
  {stack_pills}
  <text x="26" y="179" font-family="-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif" font-size="11.2" fill="#e9d5ff">Parlons Flutter, Python ou mobile ✧</text>

  <!-- Right: 4 Poetic Qualities with Matrix rain -->
  <g clip-path="url(#clQ1)">
    <rect x="416" y="0.7" width="244" height="94" rx="16" fill="url(#skBg)" />
    {rain_q1}
    <rect x="416" y="0.7" width="244" height="94" rx="16" fill="#1e0b40" fill-opacity="0.34" />
  </g>
  <rect x="416" y="0.7" width="244" height="94" rx="16" stroke="url(#skStroke)" stroke-width="1.2" />
  <text x="436" y="30" font-family="'JetBrains Mono',Consolas,monospace" font-size="10.5" fill="#f9a8d4" letter-spacing="1.1">✧ CURIOSITÉ</text>
  <text x="436" y="54" font-family="-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif" font-size="12.2" fill="#f5f3ff">
    <tspan x="436" dy="0">Poser mille questions pour</tspan>
    <tspan x="436" dy="17">saisir l'âme des choses.</tspan>
  </text>

  <g clip-path="url(#clQ2)">
    <rect x="675" y="0.7" width="244.3" height="94" rx="16" fill="url(#skBg)" />
    {rain_q2}
    <rect x="675" y="0.7" width="244.3" height="94" rx="16" fill="#1e0b40" fill-opacity="0.34" />
  </g>
  <rect x="675" y="0.7" width="244.3" height="94" rx="16" stroke="url(#skStroke)" stroke-width="1.2" />
  <text x="695" y="30" font-family="'JetBrains Mono',Consolas,monospace" font-size="10.5" fill="#e9d5ff" letter-spacing="1.1">✧ BONNE HUMEUR</text>
  <text x="695" y="54" font-family="-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif" font-size="12.2" fill="#f5f3ff">
    <tspan x="695" dy="0">Garder un sourire doux,</tspan>
    <tspan x="695" dy="17">même face aux bugs tenaces.</tspan>
  </text>

  <g clip-path="url(#clQ3)">
    <rect x="416" y="105" width="244" height="94.3" rx="16" fill="url(#skBg)" />
    {rain_q3}
    <rect x="416" y="105" width="244" height="94.3" rx="16" fill="#1e0b40" fill-opacity="0.34" />
  </g>
  <rect x="416" y="105" width="244" height="94.3" rx="16" stroke="url(#skStroke)" stroke-width="1.2" />
  <text x="436" y="135" font-family="'JetBrains Mono',Consolas,monospace" font-size="10.5" fill="#d8b4fe" letter-spacing="1.1">✧ PERSÉVÉRANCE</text>
  <text x="436" y="159" font-family="-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif" font-size="12.2" fill="#f5f3ff">
    <tspan x="436" dy="0">Tester, ajuster, recommencer</tspan>
    <tspan x="436" dy="17">jusqu'à trouver la fluidité.</tspan>
  </text>

  <g clip-path="url(#clQ4)">
    <rect x="675" y="105" width="244.3" height="94.3" rx="16" fill="url(#skHiBg)" />
    {rain_q4}
    <rect x="675" y="105" width="244.3" height="94.3" rx="16" fill="#230e49" fill-opacity="0.32" />
  </g>
  <rect x="675" y="105" width="244.3" height="94.3" rx="16" stroke="#f9a8d4" stroke-opacity="0.65" stroke-width="1.2" />
  <text x="695" y="135" font-family="'JetBrains Mono',Consolas,monospace" font-size="10.5" fill="#f9a8d4" letter-spacing="1.1">✦ À FOND JUSQU'AU BOUT</text>
  <text x="695" y="159" font-family="-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif" font-size="12.2" fill="#f5f3ff">
    <tspan x="695" dy="0">Honorer chaque idée avec</tspan>
    <tspan x="695" dy="17">cœur, soin et exigence.</tspan>
  </text>
</svg>
'''
    write_svg("skills-stack.svg", svg)


def generate_button(filename: str, label: str, glyph: str, accent: str, seed: int) -> None:
    w, h = 144, 42
    rain = build_matrix_columns(seed=seed, width=w, height=h, count=7, chars_per_col=5, font_size=9, line_height=11, min_dur=4.8, max_dur=9.2, opacity_scale=0.35)
    svg = f'''<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="bBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#321567" />
      <stop offset="100%" stop-color="#1e0b42" />
    </linearGradient>
    <clipPath id="bClip"><rect x="0" y="0" width="{w}" height="{h}" rx="13" /></clipPath>
  </defs>
  <g clip-path="url(#bClip)">
    <rect width="{w}" height="{h}" fill="url(#bBg)" />
    {rain}
    <rect width="{w}" height="{h}" fill="#1f0c44" fill-opacity="0.3" />
  </g>
  <rect x="0.8" y="0.8" width="{w - 1.6}" height="{h - 1.6}" rx="13" stroke="{accent}" stroke-opacity="0.78" stroke-width="1.2" />
  <circle cx="22" cy="21" r="3.6" fill="{accent}">
    <animate attributeName="opacity" values="0.5;1;0.5" dur="2.8s" repeatCount="indefinite" />
  </circle>
  <text x="34" y="25" font-family="'JetBrains Mono',Consolas,monospace" font-size="11.8" font-weight="600" fill="#faf5ff">{esc(label)}</text>
  <text x="128" y="25" text-anchor="end" font-family="-apple-system,sans-serif" font-size="11.5" fill="{accent}">{esc(glyph)}</text>
</svg>
'''
    write_svg(filename, svg)


def generate_footer() -> None:
    w, h = 920, 96
    rain = build_matrix_columns(seed=777, width=w, height=h, count=38, chars_per_col=9, font_size=12, line_height=13, min_dur=6.0, max_dur=12.5, opacity_scale=0.80)
    sparkles = build_sparkles(seed=123, width=w, height=h, count=10)
    svg = f'''<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="fBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#220d49" />
      <stop offset="50%" stop-color="#35166e" />
      <stop offset="100%" stop-color="#1d0b3e" />
    </linearGradient>
    <linearGradient id="fStroke" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#a855f7" stop-opacity="0.45" />
      <stop offset="50%" stop-color="#f9a8d4" stop-opacity="0.85" />
      <stop offset="100%" stop-color="#a855f7" stop-opacity="0.45" />
    </linearGradient>
    <clipPath id="fClip"><rect x="0" y="0" width="{w}" height="{h}" rx="18" /></clipPath>
  </defs>
  <g clip-path="url(#fClip)">
    <rect width="{w}" height="{h}" fill="url(#fBg)" />
    {rain}
    {sparkles}
    <rect x="190" y="21" width="540" height="54" rx="16" fill="#230e49" fill-opacity="0.74" stroke="url(#fStroke)" stroke-width="1.2" />
    <text x="460" y="45" text-anchor="middle" font-family="Georgia,'Times New Roman',serif" font-style="italic" font-size="14" fill="#faf5ff">« Merci d'avoir flâné dans mon petit coin de galaxie. »</text>
    <text x="460" y="63" text-anchor="middle" font-family="'JetBrains Mono',Consolas,monospace" font-size="10" fill="#f9a8d4" letter-spacing="1.4">01001011 · FAIT AVEC DOUCEUR PAR ITSKETII · 01001011</text>
  </g>
  <rect x="0.8" y="0.8" width="{w - 1.6}" height="{h - 1.6}" rx="18" stroke="url(#fStroke)" stroke-width="1.1" />
</svg>
'''
    write_svg("footer-matrix.svg", svg)


def main() -> None:
    generate_hero()
    generate_divider()
    generate_section_header("section-projects.svg", "01 · MIS À JOUR AUTOMATIQUEMENT", "✦ Projets Choisis")
    generate_section_header("section-analytics.svg", "02 · MON RYTHME EN DONNÉES", "✦ Constellation & Statistiques")
    generate_section_header("section-music.svg", "03 · AMBIANCE DE CODAGE", "✦ Ma Bulle Musicale")
    generate_section_header("section-contact.svg", "04 · RESTONS EN CONTACT", "✦ Écris-moi un mot doux")
    generate_about()
    generate_skills_stack()
    generate_button("btn-email.svg", "Email", "↗", "#f9a8d4", 601)
    generate_button("btn-portfolio.svg", "Portfolio", "↗", "#d8b4fe", 602)
    generate_button("btn-linkedin.svg", "LinkedIn", "↗", "#c084fc", 603)
    generate_button("btn-github.svg", "GitHub", "↗", "#e9d5ff", 604)
    generate_button("btn-instagram.svg", "Instagram", "↗", "#f472b6", 605)
    generate_button("btn-twitter.svg", "Twitter / X", "↗", "#c4b5fd", 606)
    generate_footer()
    print("All royal-purple Matrix SVGs regenerated.")


if __name__ == "__main__":
    main()
