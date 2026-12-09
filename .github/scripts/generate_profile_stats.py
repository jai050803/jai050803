import json
import os
import urllib.request
from collections import Counter
from xml.sax.saxutils import escape

API = "https://api.github.com"
USERNAME = "jai050803"
COLORS = ["#58a6ff", "#a371f7", "#3fb950", "#f0883e"]


def get_json(path):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "profile-readme-stats",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(f"{API}{path}", headers=headers)
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.load(response)


def make_svg():
    user = get_json(f"/users/{USERNAME}")
    repos = get_json(f"/users/{USERNAME}/repos?per_page=100&type=owner&sort=updated")
    own_repos = [repo for repo in repos if not repo["fork"]]
    stars = sum(repo["stargazers_count"] for repo in own_repos)
    languages = Counter(repo["language"] or "Other" for repo in own_repos)
    top_languages = languages.most_common(4)

    metrics = [
        ("PUBLIC REPOSITORIES", user["public_repos"]),
        ("FOLLOWERS", user["followers"]),
        ("FOLLOWING", user["following"]),
        ("REPOSITORY STARS", stars),
    ]
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="900" height="270" viewBox="0 0 900 270" role="img" aria-labelledby="title desc">',
        '<title id="title">Jai GitHub profile at a glance</title>',
        '<desc id="desc">Public repository, follower, following, star, and primary language statistics.</desc>',
        '<rect width="900" height="270" rx="18" fill="#0d1117"/>',
        '<rect x="1" y="1" width="898" height="268" rx="17" fill="none" stroke="#30363d"/>',
        '<text x="30" y="42" fill="#f0f6fc" font-family="Arial, sans-serif" font-size="21" font-weight="700">GitHub at a glance</text>',
    ]

    for index, (label, value) in enumerate(metrics):
        x = 30 + (index % 2) * 225
        y = 90 + (index // 2) * 88
        parts.extend([
            f'<text x="{x}" y="{y}" fill="#8b949e" font-family="Arial, sans-serif" font-size="11" font-weight="700" letter-spacing="1">{label}</text>',
            f'<text x="{x}" y="{y + 34}" fill="#f0f6fc" font-family="Arial, sans-serif" font-size="27" font-weight="700">{value:,}</text>',
        ])

    parts.append('<text x="510" y="42" fill="#f0f6fc" font-family="Arial, sans-serif" font-size="16" font-weight="700">Top languages by repository</text>')
    total = sum(languages.values()) or 1
    for index, (language, count) in enumerate(top_languages):
        y = 82 + index * 43
        width = round(300 * count / total)
        color = COLORS[index % len(COLORS)]
        parts.extend([
            f'<text x="510" y="{y}" fill="#c9d1d9" font-family="Arial, sans-serif" font-size="13">{escape(language)}</text>',
            f'<text x="850" y="{y}" fill="#8b949e" font-family="Arial, sans-serif" font-size="12" text-anchor="end">{count} repos</text>',
            f'<rect x="510" y="{y + 8}" width="340" height="8" rx="4" fill="#21262d"/>',
            f'<rect x="510" y="{y + 8}" width="{max(8, round(340 * count / total))}" height="8" rx="4" fill="{color}"/>',
        ])
    parts.append('<text x="30" y="250" fill="#8b949e" font-family="Arial, sans-serif" font-size="11">Based on public GitHub profile and owned repositories</text>')
    parts.append('</svg>')
    return "\n".join(parts) + "\n"


with open("profile-stats.svg", "w", encoding="utf-8") as output:
    output.write(make_svg())
