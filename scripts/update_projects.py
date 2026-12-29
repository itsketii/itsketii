#!/usr/bin/env python3
"""
Dynamically fetch itsketii's top public repositories (ranked by 14-day traffic
views when TRAFFIC_TOKEN is configured, otherwise by popularity score using
stars, forks, watchers, and recent activity), generate clickable animated purple
Matrix SVG cards (assets/project-1.svg .. assets/project-6.svg), and update the
<!-- PROJECTS:START --> ... <!-- PROJECTS:END --> block inside README.md.
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import os
import random
import re
import textwrap
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(__file__))
ASSETS_DIR = os.path.join(ROOT, "assets")
README_PATH = os.path.join(ROOT, "README.md")

START_MARKER = "<!-- PROJECTS:START -->"
END_MARKER = "<!-- PROJECTS:END -->"

USERNAME = os.environ.get("GITHUB_USER", "itsketii")
MAX_PROJECTS = 6

LANG_COLORS = {
    "Python": "#c084fc",
    "C#": "#a855f7",
    "JavaScript": "#f5d0fe",
    "TypeScript": "#a78bfa",
    "HTML": "#f9a8d4",
    "CSS": "#e879f9",
    "Dart": "#93c5fd",
    "Java": "#f472b6",
    "C": "#d8b4fe",
    "PHP": "#818cf8",
    "Shell": "#c4b5fd",
}

# Clean fallback descriptions for well-known repos without a GitHub description
CURATED_DESCRIPTIONS = {
    "MiniTresorerie": "Application desktop de gestion de trésorerie (recettes, dépenses et suivi clair).",
    "GestionUniversite": "Application de gestion universitaire pour le suivi académique et administratif.",
    "mini-application-django": "Mini-application web Django réalisée dans le cadre d'IIT-LEARN 2026.",
    "mini-projet-avance": "Site personnel moderne conçu avec HTML et Bootstrap (IIT Learn 25-26).",
    "myblog": "Blog web dynamique développé avec Python pour partager idées et projets.",
    "Portfolio-V5": "Nouvelle itération créative de mon portfolio personnel en JavaScript.",
    "Tutoriel-Django": "Laboratoire d'apprentissage autour du framework web Django.",
    "ctxsync": "CLI Python pour synchroniser le contexte d'un projet entre plusieurs IA.",
    "Projet-3-SYSTEME-DE-GESTION-DE-BIBLIOTHEQUE": "Système console Python complet de gestion de bibliothèque et d'emprunts.",
    "Projet-4-PORTFOLIO": "Mon portfolio personnel présentant mon parcours, ma stack et mes projets.",
}

# Seed dataset from the real public repositories of itsketii (used with --seed)
SEED_REPOS = [
    {
        "name": "GestionUniversite",
        "html_url": "https://github.com/itsketii/GestionUniversite",
        "language": "C#",
        "description": "Application de gestion universitaire pour le suivi académique et administratif.",
        "stargazers_count": 2,
        "forks_count": 1,
        "views": None,
    },
    {
        "name": "MiniTresorerie",
        "html_url": "https://github.com/itsketii/MiniTresorerie",
        "language": "C#",
        "description": "Application desktop de gestion de trésorerie (recettes, dépenses et suivi clair).",
        "stargazers_count": 2,
        "forks_count": 0,
        "views": None,
    },
    {
        "name": "mini-application-django",
        "html_url": "https://github.com/itsketii/mini-application-django",
        "language": "Python",
        "description": "Mini-application web Django réalisée dans le cadre d'IIT-LEARN 2026.",
        "stargazers_count": 2,
        "forks_count": 0,
        "views": None,
    },
    {
        "name": "ctxsync",
        "html_url": "https://github.com/itsketii/ctxsync",
        "language": "Python",
        "description": "CLI Python pour déplacer un projet entre plusieurs IA à coût token minimal.",
        "stargazers_count": 1,
        "forks_count": 0,
        "views": None,
    },
    {
        "name": "Projet-3-SYSTEME-DE-GESTION-DE-BIBLIOTHEQUE",
        "html_url": "https://github.com/itsketii/Projet-3-SYSTEME-DE-GESTION-DE-BIBLIOTHEQUE",
        "language": "Python",
        "description": "Système console Python de gestion de bibliothèque : catalogue, emprunts et cartes.",
        "stargazers_count": 1,
        "forks_count": 0,
        "views": None,
    },
    {
        "name": "Projet-4-PORTFOLIO",
        "html_url": "https://github.com/itsketii/Projet-4-PORTFOLIO",
        "language": "HTML",
        "description": "Portfolio personnel présentant mon parcours, mes compétences et mes réalisations.",
        "stargazers_count": 1,
        "forks_count": 0,
        "views": None,
    },
]


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def gh_get(url: str, token: str | None = None) -> dict | list | None:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "itsketii-profile-updater",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        print(f"[warn] HTTP {e.code} for {url}")
        return None
    except Exception as e:
        print(f"[warn] Error fetching {url}: {e}")
        return None


def fetch_top_repos(username: str) -> tuple[list[dict], str]:
    traffic_token = os.environ.get("TRAFFIC_TOKEN", "").strip()
    github_token = os.environ.get("GITHUB_TOKEN", "").strip()
    api_token = traffic_token or github_token or None

    raw = gh_get(f"https://api.github.com/users/{username}/repos?per_page=100&type=owner&sort=updated", api_token)
    if not isinstance(raw, list):
        raise RuntimeError("Could not fetch repositories from GitHub API.")

    candidates = [
        r for r in raw
        if not r.get("private")
        and not r.get("fork")
        and r.get("name", "").lower() != username.lower()
        and not r.get("archived")
    ]

    used_traffic = False
    if traffic_token:
        for r in candidates:
            name = r["name"]
            t_data = gh_get(f"https://api.github.com/repos/{username}/{name}/traffic/views", traffic_token)
            if isinstance(t_data, dict) and "count" in t_data:
                r["views"] = int(t_data.get("count", 0))
                r["uniques"] = int(t_data.get("uniques", 0))
                used_traffic = True
            else:
                r["views"] = None

    def recency_bonus(repo: dict) -> float:
        pushed = repo.get("pushed_at")
        if not pushed:
            return 0.0
        try:
            ts = dt.datetime.fromisoformat(pushed.replace("Z", "+00:00"))
            days = max((dt.datetime.now(dt.timezone.utc) - ts).days, 0)
            return max(0.0, 4.0 - days / 90.0)
        except Exception:
            return 0.0

    def score(repo: dict) -> tuple:
        if used_traffic and repo.get("views") is not None:
            return (repo["views"], repo.get("stargazers_count", 0), repo.get("forks_count", 0))
        pop = (
            repo.get("stargazers_count", 0) * 10
            + repo.get("forks_count", 0) * 5
            + repo.get("watchers_count", 0) * 2
            + recency_bonus(repo)
        )
        return (pop, repo.get("stargazers_count", 0), repo.get("forks_count", 0))

    candidates.sort(key=score, reverse=True)
    top = candidates[:MAX_PROJECTS]

    mode = "visites (14j)" if used_traffic else "popularité (étoiles, forks & activité)"
    return top, mode


def pretty_title(name: str) -> str:
    clean = name.replace("_", " ").replace("-", " ")
    if len(clean) > 28:
        clean = clean[:27].rstrip() + "…"
    return clean


def make_mini_rain(seed: int) -> str:
    rng = random.Random(seed)
    parts: list[str] = []
    for i in range(5):
        x = 354 + i * 16
        dur = round(rng.uniform(4.8, 8.6), 2)
        delay = round(-rng.uniform(0, dur), 2)
        chars = []
        for j in range(9):
            bit = rng.choice(["0", "1"])
            op = round(0.08 + (j / 8) * 0.42, 2)
            fill = "#f5d0fe" if j == 8 else "#a855f7"
            chars.append(f'<tspan x="{x}" y="{j * 13}" fill="{fill}" opacity="{op}">{bit}</tspan>')
        parts.append(
            f'<g opacity="0.55">'
            f'<text font-family="\'JetBrains Mono\',Consolas,monospace" font-size="11">{"".join(chars)}</text>'
            f'<animateTransform attributeName="transform" type="translate" from="0 -120" to="0 140" dur="{dur}s" begin="{delay}s" repeatCount="indefinite" />'
            f'</g>'
        )
    return "\n    ".join(parts)


def render_project_card(index: int, repo: dict) -> str:
    w, h = 448, 134
    name = repo["name"]
    display = pretty_title(name)
    lang = repo.get("language") or "Code"
    dot_color = LANG_COLORS.get(lang, "#c084fc")
    stars = int(repo.get("stargazers_count", 0))
    forks = int(repo.get("forks_count", 0))
    views = repo.get("views")

    raw_desc = (repo.get("description") or "").strip() or CURATED_DESCRIPTIONS.get(
        name, "Un projet façonné avec curiosité, soin et passion."
    )
    lines = textwrap.wrap(raw_desc, width=48)[:2]
    if len(lines) == 2 and len(raw_desc) > len(" ".join(lines)):
        lines[1] = lines[1].rstrip(" .,:;") + "…"
    line1 = lines[0] if lines else ""
    line2 = lines[1] if len(lines) > 1 else ""

    metric = f"👁 {views} vues" if isinstance(views, int) else f"★ {stars}  ·  ⑂ {forks}"
    rain = make_mini_rain(seed=300 + index * 17)
    accent = "#f9a8d4" if index % 2 == 1 else "#c084fc"

    return f'''<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="pBg{index}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#17092d" />
      <stop offset="100%" stop-color="#0b0317" />
    </linearGradient>
    <linearGradient id="pSt{index}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0.72" />
      <stop offset="100%" stop-color="#6d28d9" stop-opacity="0.32" />
    </linearGradient>
    <clipPath id="pClip{index}">
      <rect x="0" y="0" width="{w}" height="{h}" rx="18" />
    </clipPath>
  </defs>

  <g clip-path="url(#pClip{index})">
    <rect width="{w}" height="{h}" fill="url(#pBg{index})" />
    <!-- Subtle Matrix 0/1 shimmer on the right edge -->
    {rain}
    <rect x="330" y="0" width="118" height="{h}" fill="#0b0317" fill-opacity="0.42" />

    <!-- Rank pill -->
    <rect x="20" y="18" width="44" height="22" rx="11" fill="#261046" stroke="{accent}" stroke-opacity="0.55" stroke-width="1" />
    <text x="42" y="33" text-anchor="middle" font-family="'JetBrains Mono',Consolas,monospace" font-size="10.5" font-weight="700" fill="{accent}">#{index:02d}</text>

    <!-- Click hint -->
    <text x="426" y="33" text-anchor="end" font-family="-apple-system,sans-serif" font-size="13" fill="{accent}" opacity="0.9">↗</text>

    <!-- Repo title -->
    <text x="74" y="34" font-family="Georgia,'Times New Roman',serif" font-size="17" font-weight="700" fill="#faf5ff">{esc(display)}</text>

    <!-- Description -->
    <text x="20" y="65" font-family="-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif" font-size="12.2" fill="#d8c8f2">{esc(line1)}</text>
    <text x="20" y="83" font-family="-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif" font-size="12.2" fill="#d8c8f2">{esc(line2)}</text>

    <!-- Footer metadata -->
    <circle cx="26" cy="111" r="4.5" fill="{dot_color}" />
    <text x="38" y="115" font-family="'JetBrains Mono',Consolas,monospace" font-size="11" fill="#ede9fe">{esc(lang)}</text>

    <rect x="314" y="99" width="114" height="22" rx="11" fill="#1e0b3a" stroke="#a855f7" stroke-opacity="0.45" stroke-width="1" />
    <text x="371" y="114" text-anchor="middle" font-family="'JetBrains Mono',Consolas,monospace" font-size="10.5" fill="#f3e8ff">{esc(metric)}</text>
  </g>

  <rect x="0.8" y="0.8" width="{w - 1.6}" height="{h - 1.6}" rx="18" stroke="url(#pSt{index})" stroke-width="1.2" />
</svg>
'''


def build_projects_markdown(repos: list[dict], mode: str) -> str:
    today = dt.datetime.now(dt.timezone.utc).strftime("%d/%m/%Y")
    rows: list[str] = []
    for i in range(0, len(repos), 2):
        pair = repos[i : i + 2]
        cells = []
        for offset, repo in enumerate(pair):
            idx = i + offset + 1
            url = esc(repo["html_url"])
            alt = esc(f"{repo['name']} — {repo.get('language') or 'Code'}")
            cells.append(f'<a href="{url}"><img src="./assets/project-{idx}.svg" width="49%" alt="{alt}" /></a>')
        rows.append(" ".join(cells))

    grid = "\n<br/>\n".join(rows)
    caption = (
        f'<p align="center"><sub>✦ Classés par {mode} · cliquez sur une carte pour explorer le dépôt · actualisé le {today}</sub></p>'
    )
    return f"{START_MARKER}\n{grid}\n{caption}\n{END_MARKER}"


def update_readme(block: str) -> None:
    if not os.path.exists(README_PATH):
        print("[warn] README.md not found; skipping marker replacement.")
        return
    with open(README_PATH, "r", encoding="utf-8") as f:
        text = f.read()

    pattern = re.compile(
        re.escape(START_MARKER) + r".*?" + re.escape(END_MARKER),
        re.DOTALL,
    )
    if not pattern.search(text):
        raise RuntimeError("Markers <!-- PROJECTS:START --> / <!-- PROJECTS:END --> not found in README.md.")

    updated = pattern.sub(block, text, count=1)
    with open(README_PATH, "w", encoding="utf-8") as f:
        f.write(updated)
    print("Updated README.md projects section.")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", action="store_true", help="Use local seed repository list without API call.")
    args = parser.parse_args()

    os.makedirs(ASSETS_DIR, exist_ok=True)
    if args.seed:
        repos = SEED_REPOS[:MAX_PROJECTS]
        mode = "popularité (étoiles, forks & activité)"
    else:
        repos, mode = fetch_top_repos(USERNAME)

    for idx, repo in enumerate(repos, start=1):
        svg_path = os.path.join(ASSETS_DIR, f"project-{idx}.svg")
        with open(svg_path, "w", encoding="utf-8") as f:
            f.write(render_project_card(idx, repo))
        print(f"wrote assets/project-{idx}.svg ({repo['name']})")

    block = build_projects_markdown(repos, mode)
    update_readme(block)


if __name__ == "__main__":
    main()
