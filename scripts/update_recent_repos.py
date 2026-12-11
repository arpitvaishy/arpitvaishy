import html
import json
import os
import re
import urllib.request

USERNAME = os.environ.get("GITHUB_REPOSITORY_OWNER", "arpitvaishy")
TOKEN = os.environ.get("GITHUB_TOKEN", "")


def fetch_repos():
    url = f"https://api.github.com/users/{USERNAME}/repos?per_page=100&sort=pushed"
    headers = {
        "User-Agent": "Mozilla/5.0 (compatible; GitHub-Actions-Recent-Repos)",
        "Accept": "application/vnd.github+json",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    originals = [r for r in data if not r.get("fork") and r["name"].lower() != USERNAME.lower()]
    if len(originals) < 6:
        forks = [r for r in data if r.get("fork") and r["name"].lower() != USERNAME.lower()]
        originals.extend(forks)
    return originals[:6]


def lang_color(lang):
    colors = {
        "Python": "#3572A5",
        "Jupyter Notebook": "#DA5B0B",
        "HTML": "#e34c26",
        "JavaScript": "#f1e05a",
        "TypeScript": "#3178c6",
        "Java": "#b07219",
        "PHP": "#4F5D95",
    }
    return colors.get(lang, "#2dd4bf")


def build_svg(repos):
    accents = ["#ec4899", "#2dd4bf", "#a855f7", "#38bdf8", "#f472b6", "#2dd4bf"]
    cards = []
    for idx, r in enumerate(repos):
        col = idx % 2
        row = idx // 2
        x = 16 + col * 438
        y = 54 + row * 72
        accent = accents[idx % len(accents)]
        name = html.escape(r["name"][:28])
        lang = html.escape(r.get("language") or "Code")
        lcol = lang_color(r.get("language"))
        stars = r.get("stargazers_count", 0)
        pushed = (r.get("pushed_at") or "")[:10]

        cards.append(f"""
  <g transform="translate({x}, {y})">
    <rect x="0" y="0" width="424" height="60" rx="10" fill="#131520" stroke="{accent}" stroke-opacity="0.45" stroke-width="1.2" />
    <circle cx="16" cy="22" r="4" fill="{accent}" />
    <text x="28" y="26" class="repo-name">{name}</text>
    <circle cx="16" cy="43" r="3.5" fill="{lcol}" />
    <text x="25" y="47" class="meta">{lang}</text>
    <text x="165" y="47" class="meta">★ {stars}</text>
    <text x="408" y="47" text-anchor="end" class="date">Updated {pushed}</text>
  </g>""")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 894 276" width="100%" height="276">
  <style>
    .hdr {{ font-family: 'JetBrains Mono', ui-monospace, monospace; font-size: 12px; font-weight: 700; fill: #f8fafc; letter-spacing: 0.8px; }}
    .repo-name {{ font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, Roboto, sans-serif; font-size: 14px; font-weight: 700; fill: #f8fafc; }}
    .meta {{ font-family: 'JetBrains Mono', ui-monospace, monospace; font-size: 11px; fill: #94a3b8; }}
    .date {{ font-family: 'JetBrains Mono', ui-monospace, monospace; font-size: 10.5px; fill: #64748b; }}
    @keyframes pulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.3; }} }}
    .live {{ animation: pulse 2s ease-in-out infinite; }}
  </style>
  <rect x="2" y="2" width="890" height="272" rx="14" fill="#0d0e14" stroke="#26293b" stroke-width="1.5" />
  <circle class="live" cx="24" cy="26" r="4.5" fill="#2dd4bf" />
  <text x="37" y="30" class="hdr">RECENTLY PUSHED REPOSITORIES // AUTO-SYNCED</text>
  <text x="872" y="30" text-anchor="end" class="date">@{html.escape(USERNAME)}</text>
  {''.join(cards)}
</svg>
"""


def update_readme(repos):
    readme_path = "README.md"
    if not os.path.exists(readme_path):
        return
    with open(readme_path, "r", encoding="utf-8") as f:
        content = f.read()

    links = " • ".join(f'<a href="{r["html_url"]}">{html.escape(r["name"])}</a>' for r in repos)
    block = f"<!--START_SECTION:recent_repos-->\n<p align=\"center\"><sub>Quick Jump: {links}</sub></p>\n<!--END_SECTION:recent_repos-->"

    pattern = re.compile(r"<!--START_SECTION:recent_repos-->.*?<!--END_SECTION:recent_repos-->", re.DOTALL)
    if pattern.search(content):
        new_content = pattern.sub(block, content)
        with open(readme_path, "w", encoding="utf-8") as f:
            f.write(new_content)


def main():
    repos = fetch_repos()
    os.makedirs("assets", exist_ok=True)
    with open("assets/recent-repos.svg", "w", encoding="utf-8") as f:
        f.write(build_svg(repos))
    update_readme(repos)


if __name__ == "__main__":
    main()
