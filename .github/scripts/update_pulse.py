#!/usr/bin/env python3
"""Generate assets/dev-pulse.svg with live GitHub activity and daily dev vibes."""

from __future__ import annotations

import datetime as dt
import html
import json
import os
import urllib.request
from pathlib import Path

USERNAME = os.environ.get("GITHUB_USERNAME", "Albaaaaaa")
ROOT_DIR = Path(__file__).resolve().parents[2]
OUTPUT_PATH = ROOT_DIR / "assets" / "dev-pulse.svg"

DAILY_VIBES = [
    "Code is like humor. When you have to explain it, it's bad.",
    "First, solve the problem. Then, write the code.",
    "Ship small, learn fast, refactor when it hurts.",
    "Debugging: being the detective in a crime you committed.",
    "Clean UI + solid backend = pure developer happiness.",
    "Every great app started as a messy prototype at 2 AM.",
    "Simplicity is the soul of efficiency. — Austin Freeman",
    "Make it work, make it right, make it fast. — Kent Beck",
    "Coffee -> Code -> Commit -> Repeat.",
    "Good software is built one thoughtful commit at a time.",
]

LANG_COLORS = {
    "Kotlin": "#A97BFF",
    "TypeScript": "#3178C6",
    "JavaScript": "#F1E05A",
    "Dart": "#00B4AB",
    "PHP": "#4F5D95",
    "Python": "#3572A5",
    "Java": "#B07219",
    "HTML": "#E34C26",
    "CSS": "#563D7C",
    "Jupyter Notebook": "#DA5B0B",
}


def fetch_json(url: str) -> object:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": f"{USERNAME}-profile-pulse",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def truncate(text: str, max_len: int) -> str:
    if len(text) <= max_len:
        return text
    return text[: max_len - 1].rstrip() + "…"


def format_pushed_date(iso_str: str) -> str:
    if not iso_str:
        return "recently"
    dt_obj = dt.datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
    wita = dt_obj.astimezone(dt.timezone(dt.timedelta(hours=8)))
    return wita.strftime("%d %b %Y")


def build_svg(user_data: dict, repos: list[dict]) -> str:
    now_wita = dt.datetime.now(dt.timezone(dt.timedelta(hours=8)))
    vibe = DAILY_VIBES[now_wita.timetuple().tm_yday % len(DAILY_VIBES)]

    public_repos = [
        r for r in repos if not r.get("fork") and r.get("name") != USERNAME
    ]
    total_stars = sum(int(r.get("stargazers_count", 0)) for r in repos)
    repo_count = int(user_data.get("public_repos", len(repos)))
    followers = int(user_data.get("followers", 0))

    recent_repos = sorted(
        public_repos,
        key=lambda r: r.get("pushed_at") or "",
        reverse=True,
    )[:3]

    repo_rows = []
    y_start = 104
    row_step = 44
    for idx, repo in enumerate(recent_repos):
        y = y_start + idx * row_step
        name = html.escape(truncate(repo["name"], 44))
        lang = repo.get("language") or "Code"
        lang_color = LANG_COLORS.get(lang, "#94A3B8")
        lang_esc = html.escape(lang)
        stars = int(repo.get("stargazers_count", 0))
        pushed = html.escape(format_pushed_date(repo.get("pushed_at", "")))
        repo_rows.append(
            f"""
    <g transform="translate(28, {y})">
      <rect x="0" y="0" width="804" height="36" rx="9" fill="#161B22" stroke="#30363D" stroke-width="1"/>
      <circle cx="18" cy="18" r="5" fill="{lang_color}"/>
      <text x="34" y="22.5" class="repo-name">{name}</text>
      <text x="485" y="22.5" class="repo-meta">{lang_esc}</text>
      <text x="640" y="22.5" class="repo-meta">★ {stars}</text>
      <text x="786" y="22.5" text-anchor="end" class="repo-date">{pushed}</text>
    </g>"""
        )

    repos_svg = "\n".join(repo_rows)
    synced_str = html.escape(now_wita.strftime("%d %b %Y, %H:%M WITA"))
    vibe_esc = html.escape(truncate(vibe, 82))

    return f"""<svg width="860" height="295" viewBox="0 0 860 295" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Live GitHub Dev Pulse">
  <defs>
    <linearGradient id="pulseBg" x1="0" y1="0" x2="860" y2="295" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#0D1117"/>
      <stop offset="100%" stop-color="#17122B"/>
    </linearGradient>
    <linearGradient id="pulseBorder" x1="0" y1="0" x2="860" y2="295" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#8B5CF6" stop-opacity="0.65"/>
      <stop offset="100%" stop-color="#EC4899" stop-opacity="0.45"/>
    </linearGradient>
    <style>
      .header {{
        font-family: 'Inter', 'Segoe UI', system-ui, sans-serif;
        font-weight: 700;
        font-size: 16px;
        fill: #F8FAFC;
      }}
      .stat-pill {{
        font-family: 'JetBrains Mono', ui-monospace, SFMono-Regular, monospace;
        font-weight: 600;
        font-size: 11.5px;
        fill: #DDD6FE;
      }}
      .section-label {{
        font-family: 'JetBrains Mono', ui-monospace, SFMono-Regular, monospace;
        font-weight: 600;
        font-size: 11.5px;
        fill: #A78BFA;
        letter-spacing: 0.6px;
      }}
      .repo-name {{
        font-family: 'JetBrains Mono', ui-monospace, SFMono-Regular, monospace;
        font-weight: 600;
        font-size: 13px;
        fill: #E2E8F0;
      }}
      .repo-meta {{
        font-family: 'Inter', 'Segoe UI', system-ui, sans-serif;
        font-size: 12px;
        fill: #94A3B8;
      }}
      .repo-date {{
        font-family: 'JetBrains Mono', ui-monospace, SFMono-Regular, monospace;
        font-size: 11.5px;
        fill: #64748B;
      }}
      .vibe {{
        font-family: 'Inter', 'Segoe UI', system-ui, sans-serif;
        font-style: italic;
        font-size: 12.5px;
        fill: #CBD5E1;
      }}
      .sync {{
        font-family: 'JetBrains Mono', ui-monospace, SFMono-Regular, monospace;
        font-size: 11px;
        fill: #64748B;
      }}
      .live-dot {{
        animation: livePulse 2s ease-in-out infinite;
      }}
      @keyframes livePulse {{
        0%, 100% {{ opacity: 1; }}
        50% {{ opacity: 0.3; }}
      }}
    </style>
  </defs>

  <rect x="2" y="2" width="856" height="291" rx="14" fill="url(#pulseBg)" stroke="url(#pulseBorder)" stroke-width="1.5"/>

  <!-- Top header row -->
  <circle cx="34" cy="34" r="5" fill="#10B981" class="live-dot"/>
  <text x="48" y="39" class="header">Live Dev Pulse</text>

  <!-- Summary pills -->
  <g transform="translate(505, 20)">
    <rect x="0" y="0" width="108" height="26" rx="13" fill="#2E1065" stroke="#7C3AED" stroke-opacity="0.5"/>
    <text x="54" y="17" text-anchor="middle" class="stat-pill">Repos: {repo_count}</text>

    <rect x="118" y="0" width="102" height="26" rx="13" fill="#2E1065" stroke="#7C3AED" stroke-opacity="0.5"/>
    <text x="169" y="17" text-anchor="middle" class="stat-pill">Stars: {total_stars}</text>

    <rect x="230" y="0" width="98" height="26" rx="13" fill="#2E1065" stroke="#7C3AED" stroke-opacity="0.5"/>
    <text x="279" y="17" text-anchor="middle" class="stat-pill">Fans: {followers}</text>
  </g>

  <line x1="28" y1="60" x2="832" y2="60" stroke="#30363D" stroke-width="1"/>

  <text x="28" y="86" class="section-label">RECENTLY UPDATED PUBLIC REPOSITORIES</text>
  {repos_svg}

  <!-- Bottom vibe / quote bar -->
  <line x1="28" y1="244" x2="832" y2="244" stroke="#30363D" stroke-width="1"/>
  <text x="28" y="269" class="vibe">⚡ "{vibe_esc}"</text>
  <text x="832" y="269" text-anchor="end" class="sync">Synced: {synced_str}</text>
</svg>
"""


def main() -> None:
    user_data = fetch_json(f"https://api.github.com/users/{USERNAME}")
    repos = fetch_json(
        f"https://api.github.com/users/{USERNAME}/repos?per_page=100&type=owner"
    )
    svg = build_svg(user_data, repos)
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(svg, encoding="utf-8")
    print(f"Wrote {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
