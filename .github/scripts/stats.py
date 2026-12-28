#!/usr/bin/env python3
"""Draw the two "GitHub stats" cards: activity.svg and languages.svg.

Usage: python3 stats.py <github-user> <output-folder>
Environment: GITHUB_TOKEN and HIDE_REPOS, as in update_readme.py. Standard library only.
"""
import os
import sys
import urllib.parse
from html import escape

from contributions import BLUE, GREEN, MERGE, MUTED, PR, PURPLE, icon
from update_readme import api, own_repos

WIDTH, HEIGHT, PAD = 320, 140, 20
MAX_LANGUAGES = 4

# GitHub Octicons (MIT): git-commit.
COMMIT = "M11.93 8.5a4.002 4.002 0 0 1-7.86 0H.75a.75.75 0 0 1 0-1.5h3.32a4.002 4.002 0 0 1 7.86 0h3.32a.75.75 0 0 1 0 1.5Zm-1.43-.75a2.5 2.5 0 1 0-5 0 2.5 2.5 0 0 0 5 0Z"

# The colours GitHub gives each language; any other one is drawn in grey.
COLORS = {
    "Assembly": "#6E4C13", "C": "#555555", "C#": "#178600", "C++": "#f34b7d", "CMake": "#DA3434",
    "CSS": "#663399", "GDScript": "#355570", "HTML": "#e34c26", "Java": "#b07219", "JavaScript": "#f1e05a",
    "Python": "#3572A5", "Shell": "#89e051", "TypeScript": "#3178c6",
}


def total(kind, query):
    found = api(f"/search/{kind}?q={urllib.parse.quote(query)}&per_page=1")
    return found["total_count"]


def card(title, body):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img">
<title>{escape(title)}</title>
<style>
text {{ font: 400 14px -apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans", Helvetica, Arial, sans-serif; fill: {MUTED}; }}
.title {{ font-size: 18px; font-weight: 600; fill: {BLUE}; }}
.value {{ font-weight: 700; }}
.small {{ font-size: 12.5px; }}
</style>
<text x="{PAD}" y="30" class="title">{escape(title)}</text>
{body}
</svg>
'''


def activity(user):
    rows = [
        (COMMIT, BLUE, "Commits", total("commits", f"author:{user}")),
        (PR, GREEN, "Pull requests", total("issues", f"is:pr author:{user}")),
        (MERGE, PURPLE, "Pull requests merged", total("issues", f"is:pr is:merged author:{user}")),
    ]
    parts = []
    for i, (path, color, label, value) in enumerate(rows):
        y = 62 + i * 27
        parts.append(icon(path, PAD, y - 12, color))
        parts.append(f'<text x="{PAD + 24}" y="{y}">{label}</text>')
        parts.append(f'<text x="{WIDTH - PAD}" y="{y}" text-anchor="end" class="value">{value:,}</text>')
    return card("Activity", "".join(parts))


def languages(user):
    sizes = {}
    for repo in own_repos(user):
        for name, size in (api(f"/repos/{repo['full_name']}/languages") or {}).items():
            sizes[name] = sizes.get(name, 0) + size
    top = sorted(sizes.items(), key=lambda kv: -kv[1])[:MAX_LANGUAGES]
    whole = sum(size for _, size in top) or 1

    bar, inner, x = [], WIDTH - 2 * PAD, float(PAD)
    legend = []
    for i, (name, size) in enumerate(top):
        color, width = COLORS.get(name, MUTED), inner * size / whole
        bar.append(f'<rect x="{x:.2f}" y="46" width="{width:.2f}" height="8" fill="{color}"/>')
        x += width
        lx, ly = PAD + (i % 2) * (inner // 2), 82 + (i // 2) * 27
        legend.append(f'<circle cx="{lx + 5}" cy="{ly - 4.5}" r="5" fill="{color}"/>')
        legend.append(f'<text x="{lx + 17}" y="{ly}" class="small">{escape(name)} {100 * size / whole:.1f}%</text>')
    clip = f'<clipPath id="bar"><rect x="{PAD}" y="46" width="{inner}" height="8" rx="4"/></clipPath>'
    return card("Most used languages", f'{clip}<g clip-path="url(#bar)">{"".join(bar)}</g>{"".join(legend)}')


def main():
    user, folder = sys.argv[1], sys.argv[2]
    os.makedirs(folder, exist_ok=True)
    for name, svg in (("activity.svg", activity(user)), ("languages.svg", languages(user))):
        with open(os.path.join(folder, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(svg)
        print(f"{folder}/{name}")


if __name__ == "__main__":
    main()
