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
    # Full-card flowing purple Matrix 0101010 rain
    count = 16
    step = 448 / count
    for i in range(count):
        x = round(i * step + rng.uniform(2, step - 4), 1)
        dur = round(rng.uniform(5.2, 10.4), 2)
        delay = round(-rng.uniform(0, dur), 2)
        chars = []
        for j in range(10):
            bit = rng.choice(["0", "1"])
            op = round(0.10 + (j / 9) * 0.45, 2)
            fill = "#fde8ff" if j == 9 else ("#e9d5ff" if j >= 7 else "#c084fc")
            chars.append(f'<tspan x="{x}" y="{j * 12}" fill="{fill}" opacity="{op}">{bit}</tspan>')
        parts.append(
            f'<g opacity="0.46">'
            f'<text font-family="\'JetBrains Mono\',Consolas,monospace" font-size="10.5">{"".join(chars)}</text>'
            f'<animateTransform attributeName="transform" type="translate" from="0 -120" to="0 135" dur="{dur}s" begin="{delay}s" repeatCount="indefinite" />'
            f'</g>'
        )
    return "\n    ".join(parts)


def render_project_card(index: int, repo: dict) -> str:
    w, h = 448, 122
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
    lines = textwrap.wrap(raw_desc, width=49)[:2]
    if len(lines) == 2 and len(raw_desc) > len(" ".join(lines)):
        lines[1] = lines[1].rstrip(" .,:;") + "…"
    line1 = lines[0] if lines else ""
    line2 = lines[1] if len(lines) > 1 else ""

    metric = f"👁 {views} vues" if isinstance(views, int) else f"★ {stars}  ·  ⑂ {forks}"
    rain = make_mini_rain(seed=300 + index * 17)
    accent = "#f9a8d4" if index % 2 == 1 else "#d8b4fe"

    return f'''<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="pBg{index}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#2e1360" />
      <stop offset="100%" stop-color="#1b0a3b" />
    </linearGradient>
    <linearGradient id="pSt{index}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0.82" />
      <stop offset="100%" stop-color="#8b5cf6" stop-opacity="0.50" />
    </linearGradient>
    <clipPath id="pClip{index}">
      <rect x="0" y="0" width="{w}" height="{h}" rx="16" />
    </clipPath>
  </defs>

  <g clip-path="url(#pClip{index})">
    <rect width="{w}" height="{h}" fill="url(#pBg{index})" />
    {rain}
    <rect width="{w}" height="{h}" fill="#1f0c44" fill-opacity="0.34" />

    <!-- Rank pill -->
    <rect x="18" y="15" width="42" height="20" rx="10" fill="#3a1974" fill-opacity="0.92" stroke="{accent}" stroke-opacity="0.7" stroke-width="1" />
    <text x="39" y="29" text-anchor="middle" font-family="'JetBrains Mono',Consolas,monospace" font-size="10" font-weight="700" fill="{accent}">#{index:02d}</text>

    <!-- Click hint -->
    <text x="428" y="30" text-anchor="end" font-family="-apple-system,sans-serif" font-size="13" fill="{accent}">↗</text>

    <!-- Repo title -->
    <text x="70" y="30" font-family="Georgia,'Times New Roman',serif" font-size="16.5" font-weight="700" fill="#faf5ff">{esc(display)}</text>

    <!-- Description -->
    <text x="18" y="59" font-family="-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif" font-size="12" fill="#f3e8ff">{esc(line1)}</text>
    <text x="18" y="76" font-family="-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif" font-size="12" fill="#f3e8ff">{esc(line2)}</text>

    <!-- Footer metadata -->
    <circle cx="24" cy="101" r="4.3" fill="{dot_color}" />
    <text x="36" y="105" font-family="'JetBrains Mono',Consolas,monospace" font-size="10.8" fill="#faf5ff">{esc(lang)}</text>

    <rect x="318" y="90" width="112" height="21" rx="10.5" fill="#36166f" fill-opacity="0.9" stroke="#c084fc" stroke-opacity="0.6" stroke-width="1" />
    <text x="374" y="104" text-anchor="middle" font-family="'JetBrains Mono',Consolas,monospace" font-size="10.2" fill="#faf5ff">{esc(metric)}</text>
  </g>

  <rect x="0.8" y="0.8" width="{w - 1.6}" height="{h - 1.6}" rx="16" stroke="url(#pSt{index})" stroke-width="1.2" />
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

    grid = "\n".join(rows)
    caption = (
        f'<sub>✦ Classés par {mode} · cliquez sur une carte pour ouvrir le dépôt · {today}</sub>'
    )
    return f"{START_MARKER}\n{grid}\n<br/>{caption}\n{END_MARKER}"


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
