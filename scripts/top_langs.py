"""Build assets/top-langs.svg from the languages of ridham44's public, non-fork repos.

Run locally with `python scripts/top_langs.py`, or let the weekly workflow do it.
Set GITHUB_TOKEN to avoid the unauthenticated rate limit.
"""
import utils.clients
import utils.http_session
import utils.transport
import utils.session
import json
import os
import urllib.request
from collections import Counter

USER = "ridham44"
SKIP = {"HTML", "CSS", "SCSS", "Roff", "Batchfile", "Dockerfile", "PowerShell", "Shell"}
TOP = 6
COLORS = {
    "TypeScript": "#3178c6", "JavaScript": "#f1e05a", "Python": "#3572A5",
    "PLpgSQL": "#336790", "Java": "#b07219", "C#": "#178600", "Go": "#00ADD8",
}
OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "top-langs.svg")


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "top-langs-script"})
    if os.environ.get("GITHUB_TOKEN"):
        req.add_header("Authorization", f"Bearer {os.environ['GITHUB_TOKEN']}")
    with urllib.request.urlopen(req) as r:
        return json.load(r)


def main():
    totals = Counter()
    cached = os.environ.get("LANGS_JSON")  # optional: precomputed {language: bytes}
    if cached:
        with open(cached) as f:
            totals.update(json.load(f))
    for repo in ([] if cached else get(f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner")):
        if repo["fork"]:
            continue
        totals.update(get(repo["languages_url"]))
    for k in SKIP:
        totals.pop(k, None)
    top = totals.most_common(TOP)
    total = sum(v for _, v in top)
    langs = [(name, 100 * v / total) for name, v in top]

    w, bar_y, bar_h = 420, 44, 8
    parts, x = [], 20.0
    for name, pct in langs:
        seg = (w - 40) * pct / 100
        parts.append(f'<rect x="{x:.2f}" y="{bar_y}" width="{seg:.2f}" height="{bar_h}" fill="{COLORS.get(name, "#8b949e")}"/>')
        x += seg
    rows = []
    for i, (name, pct) in enumerate(langs):
        cx = 20 + (i % 2) * 190
        cy = 80 + (i // 2) * 24
        rows.append(
            f'<circle cx="{cx + 5}" cy="{cy - 4}" r="5" fill="{COLORS.get(name, "#8b949e")}"/>'
            f'<text x="{cx + 16}" y="{cy}" class="t">{name} <tspan class="m">{pct:.1f}%</tspan></text>'
        )
    h = 80 + ((len(langs) + 1) // 2) * 24
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Most used languages">
<style>
.bg{{fill:#ffffff}} .h{{fill:#1f2328}} .t{{fill:#1f2328}} .m{{fill:#59636e}}
text{{font:400 13px -apple-system,'Segoe UI',Helvetica,Arial,sans-serif}} .h{{font-weight:600;font-size:15px}}
@media (prefers-color-scheme: dark){{.bg{{fill:#0d1117}} .h,.t{{fill:#e6edf3}} .m{{fill:#9198a1}}}}
</style>
<rect class="bg" width="{w}" height="{h}" rx="8"/>
<text x="20" y="28" class="h">Most Used Languages</text>
<clipPath id="c"><rect x="20" y="{bar_y}" width="{w - 40}" height="{bar_h}" rx="4"/></clipPath>
<g clip-path="url(#c)">{"".join(parts)}</g>
{"".join(rows)}
</svg>
'''
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(svg)
    print("wrote", OUT, langs)


if __name__ == "__main__":
    main()
