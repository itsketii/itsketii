#!/usr/bin/env python3
"""
Generate cohesive, fluid, animated Purple Matrix x Pastel Gamer Cat SVG assets
for https://github.com/itsketii/itsketii.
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
    font_size: int = 14,
    line_height: int = 16,
    min_dur: float = 5.5,
    max_dur: float = 12.0,
    opacity_scale: float = 1.0,
) -> str:
    rng = random.Random(seed)
    parts: list[str] = []
    step = width / max(count, 1)

    for i in range(count):
        x = round(i * step + rng.uniform(2, max(3, step - 6)), 1)
        dur = round(rng.uniform(min_dur, max_dur), 2)
        delay = round(-rng.uniform(0, dur), 2)
        col_height = chars_per_col * line_height
        start_y = -col_height - rng.randint(10, 80)
        end_y = height + rng.randint(20, 90)
        col_opacity = round(rng.uniform(0.32, 0.92) * opacity_scale, 2)

        # Build a column of falling 0/1 glyphs, brighter at the bottom (leading head)
        tspans: list[str] = []
        for j in range(chars_per_col):
            bit = rng.choice(["0", "1"])
            ratio = j / max(chars_per_col - 1, 1)
            if j == chars_per_col - 1:
                fill = "#fde8ff"  # luminous sakura-white head
                weight = "700"
                op = "1"
            elif j >= chars_per_col - 3:
                fill = "#d8b4fe"  # bright lavender glow
                weight = "600"
                op = f"{round(0.78 + ratio * 0.2, 2)}"
            elif ratio > 0.55:
                fill = "#a855f7"  # vivid purple
                weight = "400"
                op = f"{round(0.45 + ratio * 0.35, 2)}"
            elif ratio > 0.25:
                fill = "#7e22ce"  # deep violet
                weight = "400"
                op = f"{round(0.22 + ratio * 0.3, 2)}"
            else:
                fill = "#4c1d95"  # fading tail
                weight = "400"
                op = f"{round(0.08 + ratio * 0.22, 2)}"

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


def build_sparkles(seed: int, width: int, height: int, count: int = 12) -> str:
    rng = random.Random(seed)
    parts: list[str] = []
    colors = ["#f9a8d4", "#f0abfc", "#d8b4fe", "#fde8ff", "#c084fc"]
    for _ in range(count):
        cx = round(rng.uniform(28, width - 28), 1)
        cy = round(rng.uniform(22, height - 22), 1)
        r = round(rng.uniform(2.5, 6.2), 1)
        color = rng.choice(colors)
        dur = round(rng.uniform(2.8, 5.4), 2)
        delay = round(rng.uniform(0, 3.0), 2)
        path = (
            f"M {cx} {cy - r} Q {cx} {cy} {cx + r} {cy} "
            f"Q {cx} {cy} {cx} {cy + r} Q {cx} {cy} {cx - r} {cy} "
            f"Q {cx} {cy} {cx} {cy - r} Z"
        )
        parts.append(
            f'<path d="{path}" fill="{color}">'
            f'<animate attributeName="opacity" values="0.15;0.95;0.15" '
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
    w, h = 920, 290
    rain = build_matrix_columns(seed=42, width=w, height=h, count=36, chars_per_col=17, font_size=13, line_height=15, min_dur=5.8, max_dur=13.0, opacity_scale=0.95)
    sparkles = build_sparkles(seed=99, width=w, height=h, count=14)
    svg = f'''<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="{w}" y2="{h}" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#05010d" />
      <stop offset="50%" stop-color="#0e0320" />
      <stop offset="100%" stop-color="#070112" />
    </linearGradient>
    <radialGradient id="aura1" cx="50%" cy="48%" r="48%">
      <stop offset="0%" stop-color="#a855f7" stop-opacity="0.28" />
      <stop offset="55%" stop-color="#7e22ce" stop-opacity="0.10" />
      <stop offset="100%" stop-color="#05010d" stop-opacity="0" />
    </radialGradient>
    <radialGradient id="aura2" cx="22%" cy="30%" r="32%">
      <stop offset="0%" stop-color="#f472b6" stop-opacity="0.18" />
      <stop offset="100%" stop-color="#05010d" stop-opacity="0" />
    </radialGradient>
    <linearGradient id="borderGlow" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#f9a8d4" stop-opacity="0.7" />
      <stop offset="50%" stop-color="#a855f7" stop-opacity="0.9" />
      <stop offset="100%" stop-color="#6d28d9" stop-opacity="0.6" />
    </linearGradient>
    <linearGradient id="fadeV" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#060110" stop-opacity="0.88" />
      <stop offset="22%" stop-color="#060110" stop-opacity="0" />
      <stop offset="78%" stop-color="#060110" stop-opacity="0" />
      <stop offset="100%" stop-color="#060110" stop-opacity="0.92" />
    </linearGradient>
    <linearGradient id="titleGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#fdf2f8" />
      <stop offset="48%" stop-color="#e9d5ff" />
      <stop offset="100%" stop-color="#f5a9d0" />
    </linearGradient>
    <filter id="softGlow" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="2.2" result="blur" />
      <feMerge>
        <feMergeNode in="blur" />
        <feMergeNode in="SourceGraphic" />
      </feMerge>
    </filter>
    <filter id="glassShadow" x="-15%" y="-15%" width="130%" height="130%">
      <feDropShadow dx="0" dy="8" stdDeviation="16" flood-color="#581c87" flood-opacity="0.55" />
    </filter>
    <clipPath id="cardClip">
      <rect x="0" y="0" width="{w}" height="{h}" rx="24" />
    </clipPath>
    <style>
      .float {{
        animation: gentleFloat 6s ease-in-out infinite;
        transform-origin: center;
      }}
      .pulseDot {{
        animation: softPulse 2.4s ease-in-out infinite;
      }}
      @keyframes gentleFloat {{
        0%, 100% {{ transform: translateY(0px); }}
        50% {{ transform: translateY(-4px); }}
      }}
      @keyframes softPulse {{
        0%, 100% {{ opacity: 0.45; }}
        50% {{ opacity: 1; }}
      }}
    </style>
  </defs>

  <g clip-path="url(#cardClip)">
    <rect width="{w}" height="{h}" fill="url(#bg)" />
    <rect width="{w}" height="{h}" fill="url(#aura1)" />
    <rect width="{w}" height="{h}" fill="url(#aura2)" />

    <!-- Fluid purple Matrix 0101010 rain -->
    <g filter="url(#softGlow)">
    {rain}
    </g>

    <!-- Soft top/bottom vignette -->
    <rect width="{w}" height="{h}" fill="url(#fadeV)" />

    <!-- Twinkling sparkles -->
    {sparkles}

    <!-- Frosted center poetic card -->
    <g class="float" filter="url(#glassShadow)">
      <rect x="130" y="42" width="660" height="206" rx="22" fill="#120624" fill-opacity="0.80" stroke="url(#borderGlow)" stroke-width="1.4" />

      <!-- Cute minimalist cat-ear silhouette peeking above top-left corner -->
      <path d="M 164 42 L 172 26 L 184 42 M 184 42 L 196 26 L 204 42" stroke="#f9a8d4" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" fill="#190830" fill-opacity="0.9" />

      <!-- Location & binary pill -->
      <rect x="336" y="64" width="248" height="26" rx="13" fill="#220e40" fill-opacity="0.9" stroke="#a855f7" stroke-opacity="0.55" stroke-width="1" />
      <circle class="pulseDot" cx="352" cy="77" r="3.5" fill="#f9a8d4" />
      <text x="464" y="81" text-anchor="middle" font-family="'JetBrains Mono','Fira Code',Consolas,monospace" font-size="11.5" fill="#e9d5ff" letter-spacing="0.6">Grand-Bassam, CI · 01010011</text>

      <!-- Name -->
      <text x="460" y="138" text-anchor="middle" font-family="Georgia,'Times New Roman',serif" font-size="44" font-weight="700" fill="url(#titleGrad)" letter-spacing="0.5">Kouadio Ketsia</text>

      <!-- Poetic subtitle -->
      <text x="460" y="172" text-anchor="middle" font-family="Georgia,'Times New Roman',serif" font-style="italic" font-size="15.5" fill="#e9d5ff" opacity="0.95">« Entre poésie binaire et lignes de code, je tisse des univers qui respirent. »</text>

      <!-- Subtle glowing divider inside card -->
      <line x1="270" y1="194" x2="650" y2="194" stroke="url(#borderGlow)" stroke-width="1" opacity="0.45" />

      <!-- Role line -->
      <text x="460" y="220" text-anchor="middle" font-family="-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif" font-size="12.5" fill="#c4b5fd" letter-spacing="1.2">L2 INFORMATIQUE &amp; GÉNIE LOGICIEL  ·  FUTURE DATA ENGINEER</text>
    </g>
  </g>

  <rect x="0.7" y="0.7" width="{w - 1.4}" height="{h - 1.4}" rx="24" stroke="url(#borderGlow)" stroke-opacity="0.55" stroke-width="1.2" />
</svg>
'''
    write_svg("hero-matrix.svg", svg)


def generate_divider() -> None:
    w, h = 920, 26
    svg = f'''<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="lineG" x1="0" y1="0" x2="{w}" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#a855f7" stop-opacity="0" />
      <stop offset="35%" stop-color="#a855f7" stop-opacity="0.65" />
      <stop offset="50%" stop-color="#f9a8d4" stop-opacity="0.95" />
      <stop offset="65%" stop-color="#a855f7" stop-opacity="0.65" />
      <stop offset="100%" stop-color="#a855f7" stop-opacity="0" />
    </linearGradient>
    <linearGradient id="sweep" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#fde8ff" stop-opacity="0" />
      <stop offset="50%" stop-color="#fde8ff" stop-opacity="1" />
      <stop offset="100%" stop-color="#fde8ff" stop-opacity="0" />
    </linearGradient>
  </defs>
  <line x1="40" y1="13" x2="{w - 40}" y2="13" stroke="url(#lineG)" stroke-width="1.2" />
  <rect x="0" y="12" width="120" height="2" rx="1" fill="url(#sweep)">
    <animate attributeName="x" values="-120;{w}" dur="5.2s" repeatCount="indefinite" />
  </rect>
  <path d="M 460 5 Q 460 13 468 13 Q 460 13 460 21 Q 460 13 452 13 Q 460 13 460 5 Z" fill="#f9a8d4">
    <animate attributeName="opacity" values="0.55;1;0.55" dur="3s" repeatCount="indefinite" />
  </path>
</svg>
'''
    write_svg("divider-pulse.svg", svg)


def generate_section_header(filename: str, eyebrow: str, title: str) -> None:
    w, h = 920, 56
    svg = f'''<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="pillG" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#f9a8d4" />
      <stop offset="50%" stop-color="#c084fc" />
      <stop offset="100%" stop-color="#7c3aed" />
    </linearGradient>
  </defs>
  <text x="460" y="18" text-anchor="middle" font-family="'JetBrains Mono','Fira Code',Consolas,monospace" font-size="10.5" fill="#f0abfc" letter-spacing="2.2" opacity="0.9">{esc(eyebrow)}</text>
  <text x="460" y="42" text-anchor="middle" font-family="Georgia,'Times New Roman',serif" font-size="22" font-weight="700" fill="#f5f3ff" letter-spacing="0.4">{esc(title)}</text>
  <rect x="392" y="50" width="136" height="2" rx="1" fill="url(#pillG)" opacity="0.85">
    <animate attributeName="opacity" values="0.45;0.95;0.45" dur="3.6s" repeatCount="indefinite" />
  </rect>
</svg>
'''
    write_svg(filename, svg)


def render_pills(items: list[str], start_x: int, start_y: int, max_x: int, bg: str, stroke: str, fg: str) -> str:
    parts: list[str] = []
    x = start_x
    y = start_y
    for label in items:
        w = max(56, len(label) * 7.6 + 22)
        if x + w > max_x:
            x = start_x
            y += 32
        parts.append(
            f'<rect x="{x}" y="{y}" width="{round(w, 1)}" height="24" rx="12" fill="{bg}" stroke="{stroke}" stroke-width="1" />'
            f'<text x="{round(x + w / 2, 1)}" y="{y + 16}" text-anchor="middle" font-family="\'JetBrains Mono\',Consolas,monospace" font-size="11" fill="{fg}">{esc(label)}</text>'
        )
        x += round(w) + 8
    return "\n  ".join(parts)


def generate_about() -> None:
    w, h = 920, 232
    learning_pills = render_pills(
        ["SQL", "Django", "Odoo", "Docker", "Bases de données", "Git / GitHub"],
        start_x=548, start_y=76, max_x=880,
        bg="#231042", stroke="#a855f7", fg="#f3e8ff"
    )
    svg = f'''<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="cardBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#140728" />
      <stop offset="100%" stop-color="#0b0318" />
    </linearGradient>
    <linearGradient id="cardStroke" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#c084fc" stop-opacity="0.55" />
      <stop offset="100%" stop-color="#f9a8d4" stop-opacity="0.28" />
    </linearGradient>
  </defs>

  <!-- Left panel: Poetic bio -->
  <rect x="0.7" y="0.7" width="504" height="{h - 1.4}" rx="20" fill="url(#cardBg)" stroke="url(#cardStroke)" stroke-width="1.2" />
  <text x="28" y="38" font-family="'JetBrains Mono',Consolas,monospace" font-size="11" fill="#f9a8d4" letter-spacing="1.6">✦  PRÉSENTATION</text>
  <text x="28" y="68" font-family="Georgia,'Times New Roman',serif" font-size="21" font-weight="700" fill="#faf5ff">De la donnée brute à l'émotion</text>

  <text x="28" y="102" font-family="-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif" font-size="13.2" fill="#e2d4f8">
    <tspan x="28" dy="0">Étudiante en L2 Informatique &amp; Génie Logiciel à l'IIT Grand-Bassam,</tspan>
    <tspan x="28" dy="22">je façonne des applications web et des bases de données comme on</tspan>
    <tspan x="28" dy="22">compose une mélodie : avec structure, douceur et curiosité.</tspan>
  </text>

  <text x="28" y="182" font-family="Georgia,'Times New Roman',serif" font-style="italic" font-size="13" fill="#c4b5fd">
    <tspan x="28" dy="0">Comprendre le besoin avant d'écrire la première ligne, apprendre sans</tspan>
    <tspan x="28" dy="19">relâche, et bâtir des outils à la fois utiles, fluides et lumineux.</tspan>
  </text>

  <!-- Right panel: Learning & Goal -->
  <rect x="522" y="0.7" width="397.3" height="148" rx="20" fill="url(#cardBg)" stroke="url(#cardStroke)" stroke-width="1.2" />
  <text x="548" y="38" font-family="'JetBrains Mono',Consolas,monospace" font-size="11" fill="#c084fc" letter-spacing="1.6">✧  EN APPRENTISSAGE</text>
  <text x="548" y="60" font-family="Georgia,'Times New Roman',serif" font-style="italic" font-size="12.5" fill="#b8a4d9">Les savoirs que j'apprivoise jour après jour</text>
  {learning_pills}

  <!-- Goal card -->
  <rect x="522" y="160" width="397.3" height="71.3" rx="20" fill="#1b0a34" stroke="#f9a8d4" stroke-opacity="0.45" stroke-width="1.2" />
  <circle cx="552" cy="195.5" r="5" fill="#f9a8d4">
    <animate attributeName="opacity" values="0.4;1;0.4" dur="2.5s" repeatCount="indefinite" />
  </circle>
  <text x="570" y="189" font-family="'JetBrains Mono',Consolas,monospace" font-size="10.5" fill="#f9a8d4" letter-spacing="1.4">CAP VERS DEMAIN</text>
  <text x="570" y="211" font-family="Georgia,'Times New Roman',serif" font-size="16" font-weight="700" fill="#faf5ff">Data Engineer  ·  Diplôme &amp; Excellence</text>
</svg>
'''
    write_svg("about-card.svg", svg)


def generate_skills_stack() -> None:
    w, h = 920, 224
    stack_pills = render_pills(
        ["Python", "Dart", "Flutter", "C#", "Java", "C", "HTML", "CSS", "JavaScript", "Bootstrap", "SQL"],
        start_x=28, start_y=78, max_x=380,
        bg="#200d3d", stroke="#9333ea", fg="#f3e8ff"
    )
    svg = f'''<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="skBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#140728" />
      <stop offset="100%" stop-color="#0b0318" />
    </linearGradient>
    <linearGradient id="skStroke" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#c084fc" stop-opacity="0.5" />
      <stop offset="100%" stop-color="#f9a8d4" stop-opacity="0.26" />
    </linearGradient>
  </defs>

  <!-- Left: Stack -->
  <rect x="0.7" y="0.7" width="400" height="{h - 1.4}" rx="20" fill="url(#skBg)" stroke="url(#skStroke)" stroke-width="1.2" />
  <text x="28" y="38" font-family="'JetBrains Mono',Consolas,monospace" font-size="11" fill="#c084fc" letter-spacing="1.6">✦  MA PALETTE TECHNIQUE</text>
  <text x="28" y="60" font-family="Georgia,'Times New Roman',serif" font-style="italic" font-size="12.5" fill="#b8a4d9">Mes langages &amp; outils de prédilection</text>
  {stack_pills}
  <text x="28" y="198" font-family="-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif" font-size="11.5" fill="#b8a4d9">Dis-moi si tu veux parler Flutter, Python ou mobile ✧</text>

  <!-- Right: 4 Poetic Qualities -->
  <g>
    <rect x="418" y="0.7" width="244" height="105" rx="18" fill="url(#skBg)" stroke="url(#skStroke)" stroke-width="1.2" />
    <text x="440" y="33" font-family="'JetBrains Mono',Consolas,monospace" font-size="11" fill="#f9a8d4" letter-spacing="1.2">✧ CURIOSITÉ</text>
    <text x="440" y="58" font-family="-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif" font-size="12.3" fill="#e2d4f8">
      <tspan x="440" dy="0">Poser mille questions pour</tspan>
      <tspan x="440" dy="18">saisir l'âme des choses.</tspan>
    </text>

    <rect x="676" y="0.7" width="243.3" height="105" rx="18" fill="url(#skBg)" stroke="url(#skStroke)" stroke-width="1.2" />
    <text x="698" y="33" font-family="'JetBrains Mono',Consolas,monospace" font-size="11" fill="#d8b4fe" letter-spacing="1.2">✧ BONNE HUMEUR</text>
    <text x="698" y="58" font-family="-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif" font-size="12.3" fill="#e2d4f8">
      <tspan x="698" dy="0">Garder un sourire doux,</tspan>
      <tspan x="698" dy="18">même face aux bugs tenaces.</tspan>
    </text>

    <rect x="418" y="118.3" width="244" height="105" rx="18" fill="url(#skBg)" stroke="url(#skStroke)" stroke-width="1.2" />
    <text x="440" y="151" font-family="'JetBrains Mono',Consolas,monospace" font-size="11" fill="#c084fc" letter-spacing="1.2">✧ PERSÉVÉRANCE</text>
    <text x="440" y="176" font-family="-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif" font-size="12.3" fill="#e2d4f8">
      <tspan x="440" dy="0">Tester, ajuster, recommencer</tspan>
      <tspan x="440" dy="18">jusqu'à trouver la fluidité.</tspan>
    </text>

    <rect x="676" y="118.3" width="243.3" height="105" rx="18" fill="#190832" stroke="#f9a8d4" stroke-opacity="0.45" stroke-width="1.2" />
    <text x="698" y="151" font-family="'JetBrains Mono',Consolas,monospace" font-size="11" fill="#f9a8d4" letter-spacing="1.2">✦ À FOND JUSQU'AU BOUT</text>
    <text x="698" y="176" font-family="-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif" font-size="12.3" fill="#e2d4f8">
      <tspan x="698" dy="0">Honorer chaque idée avec</tspan>
      <tspan x="698" dy="18">cœur, soin et exigence.</tspan>
    </text>
  </g>
</svg>
'''
    write_svg("skills-stack.svg", svg)


def generate_button(filename: str, label: str, glyph: str, accent: str) -> None:
    w, h = 144, 46
    svg = f'''<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="bBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#1b0a36" />
      <stop offset="100%" stop-color="#0f0520" />
    </linearGradient>
  </defs>
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="15" fill="url(#bBg)" stroke="{accent}" stroke-opacity="0.65" stroke-width="1.2" />
  <circle cx="24" cy="23" r="4" fill="{accent}">
    <animate attributeName="opacity" values="0.5;1;0.5" dur="3s" repeatCount="indefinite" />
  </circle>
  <text x="38" y="27" font-family="'JetBrains Mono',Consolas,monospace" font-size="12.5" font-weight="600" fill="#faf5ff">{esc(label)}</text>
  <text x="122" y="27" text-anchor="end" font-family="-apple-system,sans-serif" font-size="12" fill="{accent}">{esc(glyph)}</text>
</svg>
'''
    write_svg(filename, svg)


def generate_footer() -> None:
    w, h = 920, 126
    rain = build_matrix_columns(seed=777, width=w, height=h, count=38, chars_per_col=10, font_size=12, line_height=14, min_dur=6.2, max_dur=13.5, opacity_scale=0.68)
    sparkles = build_sparkles(seed=123, width=w, height=h, count=10)
    svg = f'''<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="fBg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#0b0318" />
      <stop offset="100%" stop-color="#05010c" />
    </linearGradient>
    <linearGradient id="fFade" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#070112" stop-opacity="0.9" />
      <stop offset="45%" stop-color="#070112" stop-opacity="0.2" />
      <stop offset="100%" stop-color="#070112" stop-opacity="0.55" />
    </linearGradient>
    <linearGradient id="fStroke" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#7e22ce" stop-opacity="0.2" />
      <stop offset="50%" stop-color="#f9a8d4" stop-opacity="0.65" />
      <stop offset="100%" stop-color="#7e22ce" stop-opacity="0.2" />
    </linearGradient>
    <clipPath id="fClip">
      <rect x="0" y="0" width="{w}" height="{h}" rx="20" />
    </clipPath>
  </defs>
  <g clip-path="url(#fClip)">
    <rect width="{w}" height="{h}" fill="url(#fBg)" />
    {rain}
    <rect width="{w}" height="{h}" fill="url(#fFade)" />
    {sparkles}
    <rect x="190" y="34" width="540" height="58" rx="18" fill="#100422" fill-opacity="0.78" stroke="url(#fStroke)" stroke-width="1" />
    <text x="460" y="59" text-anchor="middle" font-family="Georgia,'Times New Roman',serif" font-style="italic" font-size="14.5" fill="#f3e8ff">« Merci d'avoir flâné dans mon petit coin de galaxie. »</text>
    <text x="460" y="79" text-anchor="middle" font-family="'JetBrains Mono',Consolas,monospace" font-size="10.5" fill="#f9a8d4" letter-spacing="1.4">01001011 · FAIT AVEC DOUCEUR PAR ITSKETII · 01001011</text>
  </g>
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
    generate_button("btn-email.svg", "Email", "↗", "#f9a8d4")
    generate_button("btn-portfolio.svg", "Portfolio", "↗", "#c084fc")
    generate_button("btn-linkedin.svg", "LinkedIn", "↗", "#a855f7")
    generate_button("btn-github.svg", "GitHub", "↗", "#d8b4fe")
    generate_button("btn-instagram.svg", "Instagram", "↗", "#f472b6")
    generate_button("btn-twitter.svg", "Twitter / X", "↗", "#a78bfa")
    generate_footer()
    print("All static SVGs generated successfully.")


if __name__ == "__main__":
    main()
