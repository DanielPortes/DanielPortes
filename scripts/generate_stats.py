"""Generate assets/stats.svg for the profile README.

Uses only the standard library. Reads GITHUB_TOKEN (and optional GITHUB_USER)
from the environment, queries the GitHub API and renders a self-contained SVG
so the profile does not depend on third-party stats services.
"""
import json
import os
import urllib.request
from html import escape
from pathlib import Path

USER = os.environ.get("GITHUB_USER", "DanielPortes")
TOKEN = os.environ["GITHUB_TOKEN"]
EXCLUDE_REPOS = {"MyGwentGame", "Shooter"}  # game project: keeps the language card focused on professional stacks
EXCLUDE_LANGS = {"Jupyter Notebook", "HTML", "CSS", "TeX", "BibTeX Style", "Makefile", "Dockerfile"}  # notebooks/markup distort the ranking
OUT = Path(__file__).resolve().parent.parent / "assets" / "stats.svg"

RANK_COLORS = ["#ff5a36", "#ff7a59", "#ff9a7c", "#ffb08f", "#c9a08c", "#8a7f74"]  # warm palette, ranked
_UNUSED_LANG_COLORS = {
    "Python": "#3572A5", "Go": "#00ADD8", "TypeScript": "#3178c6", "JavaScript": "#f1e05a",
    "C#": "#178600", "C": "#8a8a8a", "C++": "#f34b7d", "HTML": "#e34c26", "CSS": "#663399",
    "Jupyter Notebook": "#DA5B0B", "TeX": "#3D6117", "Rust": "#dea584", "Shell": "#89e051",
    "PLpgSQL": "#336790", "Dart": "#00B4AB",
}


def api(path, data=None):
    req = urllib.request.Request(
        f"https://api.github.com{path}",
        data=json.dumps(data).encode() if data else None,
        headers={"Authorization": f"Bearer {TOKEN}", "Accept": "application/vnd.github+json"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def graphql(query):
    return api("/graphql", {"query": query})["data"]


def main():
    gql = graphql(
        'query{user(login:"%s"){followers{totalCount} contributionsCollection{contributionCalendar{totalContributions}}}}'
        % USER
    )["user"]
    repos, page = [], 1
    while True:
        chunk = api(f"/users/{USER}/repos?per_page=100&type=owner&page={page}")
        repos += chunk
        if len(chunk) < 100:
            break
        page += 1
    own = [r for r in repos if not r["fork"]]
    lang_repos = [r for r in own if r["name"] not in EXCLUDE_REPOS]
    stars = sum(r["stargazers_count"] for r in own)

    langs = {}
    for r in lang_repos:
        for lang, size in api(f"/repos/{USER}/{r['name']}/languages").items():
            if lang not in EXCLUDE_LANGS:
                langs[lang] = langs.get(lang, 0) + size
    total = sum(langs.values()) or 1
    top = sorted(langs.items(), key=lambda kv: kv[1], reverse=True)[:6]

    stats = [
        ("Contributions (12 mo)", f"{gql['contributionsCollection']['contributionCalendar']['totalContributions']:,}"),
        ("Public repositories", str(len(own))),
        ("Stars earned", str(stars)),
        ("Followers", str(gql["followers"]["totalCount"])),
    ]

    rows = []
    for i, (label, value) in enumerate(stats):
        y = 96 + i * 44
        rows.append(f'<text class="lbl" x="40" y="{y}">{escape(label)}</text>')
        rows.append(f'<text class="val" x="330" y="{y}" text-anchor="end">{escape(value)}</text>')

    bars = []
    for i, (lang, size) in enumerate(top):
        y = 84 + i * 32
        pct = size / total * 100
        width = max(6, 360 * size / top[0][1])
        color = RANK_COLORS[min(i, len(RANK_COLORS) - 1)]
        bars.append(f'<text class="lang" x="400" y="{y}">{escape(lang)}</text>')
        bars.append(f'<text class="pct" x="760" y="{y}" text-anchor="end">{pct:.1f}%</text>')
        bars.append(f'<rect x="400" y="{y + 8}" width="360" height="6" rx="3" fill="#2a2723"/>')
        bars.append(f'<rect x="400" y="{y + 8}" width="{width:.0f}" height="6" rx="3" fill="{color}"/>')

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="800" height="290" viewBox="0 0 800 290" role="img" aria-label="GitHub stats for {USER}">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0a0a0f"/><stop offset="1" stop-color="#14110f"/></linearGradient>
    <linearGradient id="accent" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ff5a36"/><stop offset="1" stop-color="#ffb08f"/></linearGradient>
    <style>
      .h {{ font: 700 18px 'Segoe UI', Arial, sans-serif; fill: url(#accent); }}
      .lbl {{ font: 500 16px 'Segoe UI', Arial, sans-serif; fill: #a8a29e; }}
      .val {{ font: 700 20px 'Segoe UI', Arial, sans-serif; fill: #f5f1e8; }}
      .lang {{ font: 600 14px 'Segoe UI', Arial, sans-serif; fill: #e8e4dc; }}
      .pct {{ font: 500 13px Consolas, 'Courier New', monospace; fill: #a8a29e; }}
    </style>
  </defs>
  <rect width="800" height="290" rx="18" fill="url(#bg)"/>
  <text class="h" x="40" y="46">Numbers</text>
  <text class="h" x="400" y="46">Languages · public repos</text>
  <line x1="372" y1="30" x2="372" y2="260" stroke="#3a352e" stroke-width="1"/>
  {chr(10).join(rows)}
  {chr(10).join(bars)}
</svg>
"""
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(svg, encoding="utf-8")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
