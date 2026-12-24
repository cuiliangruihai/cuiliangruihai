#!/usr/bin/env python3
"""
Generate live, theme-matched (Obsidian Coral dark & warm paper light) animated SVGs
for cuiliangruihai's GitHub profile using only Python's standard library + GitHub GraphQL API.

Outputs into --out-dir (default: ./dist):
  - stats-dark.svg / stats-light.svg         (Overview telemetry + animated rank ring + top languages)
  - streak-dark.svg / streak-light.svg       (Total contributions + animated flame current streak + longest streak)
  - activity-dark.svg / activity-light.svg   (Last 45 days smooth Bezier area graph)
  - trophies-dark.svg / trophies-light.svg   (6 custom achievement trophies with real ranks)
  - project-<slug>-dark.svg / -light.svg     (6 clickable Bento project cards with live stars/forks/dates)
  - quote-dark.svg / quote-light.svg         (Daily rotating bilingual dev quote + animated oscilloscope wave)
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import math
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

FONT_SANS = "'Inter', 'SF Pro Display', 'Segoe UI', 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', system-ui, -apple-system, sans-serif"
FONT_MONO = "'JetBrains Mono', 'SF Mono', 'Fira Code', ui-monospace, Menlo, Consolas, monospace"

THEMES = {
    "dark": {
        "bg": "#141513",
        "bg_card": "#191a18",
        "bg_elev": "#20221e",
        "border": "#2d2f2a",
        "rule": "#353730",
        "grid": "#242621",
        "accent": "#ff6e61",
        "accent_soft": "#ff9b91",
        "accent_deep": "#8f352e",
        "amber": "#ffb347",
        "gold": "#ffd166",
        "sage": "#7bc47f",
        "sky": "#6ec1e4",
        "lavender": "#b89ce8",
        "text": "#f1efe8",
        "text_sub": "#b4b2a8",
        "text_muted": "#7e7d74",
        "pill_bg": "#261b1a",
        "pill_border": "#5c2c27",
        "track": "#262823",
    },
    "light": {
        "bg": "#f5f2eb",
        "bg_card": "#faf8f3",
        "bg_elev": "#efeae0",
        "border": "#d6d1c4",
        "rule": "#ccc6b8",
        "grid": "#e5e0d4",
        "accent": "#c93b2f",
        "accent_soft": "#e56b60",
        "accent_deep": "#8f2219",
        "amber": "#d47a1f",
        "gold": "#b87a00",
        "sage": "#3b8a42",
        "sky": "#2a7da3",
        "lavender": "#7354b0",
        "text": "#181816",
        "text_sub": "#52514a",
        "text_muted": "#7d7b72",
        "pill_bg": "#f9e7e4",
        "pill_border": "#e3b3ad",
        "track": "#e6e1d5",
    },
}

FEATURED_PROJECTS = [
    {
        "repo": "factor-zoo",
        "tag": "QUANT LAB",
        "title": "Factor Zoo · 量化因子实验室",
        "line1": "A-share quant research workbench: factor mining & validation.",
        "line2": "从因子挖掘、单因子检验到多因子建模与历史回测的完整流水线。",
        "fallback_lang": "Python",
        "fallback_color": "#3572A5",
    },
    {
        "repo": "vocab-internalization",
        "tag": "LOCAL-FIRST",
        "title": "Vocab Internalization · 词汇内化",
        "line1": "Local-first English vocabulary studio built around real context.",
        "line2": "围绕阅读、听力、拼写、口语与运用的五维本地优先学习工作台。",
        "fallback_lang": "Python",
        "fallback_color": "#3572A5",
    },
    {
        "repo": "fuzhou-mindu-bloom",
        "tag": "CREATIVE WEB",
        "title": "Mindu & Bloom · 闽都三宝展陈",
        "line1": "Immersive digital exhibition for Fuzhou intangible heritage.",
        "line2": "福州脱胎漆器、油纸伞与寿山石雕刻的沉浸式交互数字展厅。",
        "fallback_lang": "JavaScript",
        "fallback_color": "#f1e05a",
    },
    {
        "repo": "ddseek-codex-pet",
        "tag": "SPRITE ART",
        "title": "ddseek · Codex v2 动画桌宠",
        "line1": "Open-source animated Codex companion with 9 motion rows.",
        "line2": "开源 Codex v2 精灵桌宠，支持 9 行标准动作与 16 个视线方向。",
        "fallback_lang": "Sprites",
        "fallback_color": "#ff6e61",
    },
    {
        "repo": "bilingual-rime-input-method",
        "tag": "MACOS IME",
        "title": "Bilingual Rime · 双语输入法",
        "line1": "Experimental macOS Rime IME with live bilingual candidates.",
        "line2": "输入拼音同步显示中英候选释义，主操作与 Option 键无缝切换。",
        "fallback_lang": "C++",
        "fallback_color": "#f34b7d",
    },
    {
        "repo": "obsidian-config",
        "tag": "PKM SYSTEM",
        "title": "Obsidian Config · 知识库工作台",
        "line1": "Curated Obsidian vault pack: themes, hotkeys & CSS snippets.",
        "line2": "个人打磨的 Obsidian 配置包，整合主题、快捷键、样式片段与插件。",
        "fallback_lang": "CSS",
        "fallback_color": "#563d7c",
    },
]

QUOTES = [
    (
        "Simplicity is prerequisite for reliability.",
        "简洁是可靠性的前提。",
        "Edsger W. Dijkstra",
    ),
    (
        "Make it work, make it right, make it fast — then make it feel great.",
        "先跑通，再做对，再做快——最后打磨出好手感。",
        "Kent Beck (adapted)",
    ),
    (
        "In theory, theory and practice are the same. In practice, they are not.",
        "理论上理论与实践一致；实践中它们往往不同。",
        "Yogi Berra",
    ),
    (
        "A good tool disappears between your intent and your result.",
        "好工具会隐身于你的意图与结果之间。",
        "Craft Note // ∞",
    ),
    (
        "Reproducibility turns an experiment into engineering.",
        "可复现性，让一次实验真正成为工程。",
        "Quant & Research Log",
    ),
    (
        "Programs must be written for people to read, and only incidentally for machines to execute.",
        "代码首先是写给人读的，顺带才交给机器执行。",
        "Harold Abelson, SICP",
    ),
    (
        "Details are not the details. They make the design.",
        "细节从来不是附属品，细节本身构成了设计。",
        "Charles Eames",
    ),
    (
        "First, solve the problem. Then, write the code.",
        "先厘清问题本身，再落笔写代码。",
        "John Johnson",
    ),
    (
        "Local-first software puts speed, ownership, and permanence back in your hands.",
        "本地优先软件，把速度、所有权与持久性还给使用者。",
        "Ink & Switch Spirit",
    ),
    (
        "Premature abstraction is as costly as premature optimization.",
        "过早抽象与过早优化一样昂贵。",
        "Systems Engineering Note",
    ),
    (
        "Compound small improvements daily; the curve always surprises you later.",
        "每天叠加微小进步，复利曲线终会超出预期。",
        "Build Log // ∞",
    ),
    (
        "Good typography and clear invariants solve half of all software bugs.",
        "清晰的层次与明确的不变量，能消灭一半的混乱。",
        "Design & Code Note",
    ),
]


def graphql_request(query: str, token: str) -> dict[str, Any]:
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query}).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "cuiliangruihai-profile-generator",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    if "errors" in payload and not payload.get("data"):
        raise RuntimeError(f"GraphQL error: {payload['errors']}")
    return payload["data"]


def fetch_github_data(username: str, token: str) -> dict[str, Any]:
    base_query = f"""
    query {{
      user(login: "{username}") {{
        login
        name
        createdAt
        followers {{ totalCount }}
        following {{ totalCount }}
        repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC, orderBy: {{field: PUSHED_AT, direction: DESC}}) {{
          totalCount
          nodes {{
            name
            description
            url
            stargazerCount
            forkCount
            isFork
            pushedAt
            primaryLanguage {{ name color }}
            languages(first: 10, orderBy: {{field: SIZE, direction: DESC}}) {{
              edges {{
                size
                node {{ name color }}
              }}
            }}
          }}
        }}
        contributionsCollection {{
          contributionYears
          totalCommitContributions
          totalPullRequestContributions
          totalIssueContributions
          totalPullRequestReviewContributions
          totalRepositoryContributions
          contributionCalendar {{
            totalContributions
            weeks {{
              contributionDays {{
                date
                contributionCount
              }}
            }}
          }}
        }}
      }}
    }}
    """
    data = graphql_request(base_query, token)["user"]
    years: list[int] = sorted(data["contributionsCollection"]["contributionYears"])

    # Query every contribution year in a single batched GraphQL call for accurate all-time metrics & streaks
    year_blocks = []
    for y in years:
        year_blocks.append(
            f'y{y}: contributionsCollection(from: "{y}-01-01T00:00:00Z", to: "{y}-12-31T23:59:59Z") {{'
            "  totalCommitContributions"
            "  totalPullRequestContributions"
            "  totalIssueContributions"
            "  totalPullRequestReviewContributions"
            "  contributionCalendar {"
            "    totalContributions"
            "    weeks { contributionDays { date contributionCount } }"
            "  }"
            "}"
        )
    years_query = f'query {{ user(login: "{username}") {{ {" ".join(year_blocks)} }} }}'
    years_data = graphql_request(years_query, token)["user"]

    day_map: dict[str, int] = {}
    all_commits = 0
    all_prs = 0
    all_issues = 0
    all_reviews = 0
    all_contribs = 0
    for y in years:
        yd = years_data.get(f"y{y}") or {}
        all_commits += yd.get("totalCommitContributions", 0)
        all_prs += yd.get("totalPullRequestContributions", 0)
        all_issues += yd.get("totalIssueContributions", 0)
        all_reviews += yd.get("totalPullRequestReviewContributions", 0)
        cal = yd.get("contributionCalendar") or {}
        all_contribs += cal.get("totalContributions", 0)
        for w in cal.get("weeks", []):
            for d in w.get("contributionDays", []):
                # Keep max if boundary dates overlap
                day_map[d["date"]] = max(day_map.get(d["date"], 0), d["contributionCount"])

    # Also merge trailing 12-month calendar to guarantee up-to-today entries
    for w in data["contributionsCollection"]["contributionCalendar"]["weeks"]:
        for d in w["contributionDays"]:
            day_map[d["date"]] = max(day_map.get(d["date"], 0), d["contributionCount"])

    today = dt.datetime.now(dt.timezone.utc).date()
    sorted_days = sorted((dt.date.fromisoformat(k), v) for k, v in day_map.items() if dt.date.fromisoformat(k) <= today)

    # Compute longest streak & current streak
    longest_len = 0
    longest_start: dt.date | None = None
    longest_end: dt.date | None = None
    cur_len = 0
    cur_start: dt.date | None = None
    prev_date: dt.date | None = None

    for day_date, count in sorted_days:
        if count > 0:
            if prev_date is not None and (day_date - prev_date).days == 1 and cur_len > 0:
                cur_len += 1
            else:
                cur_len = 1
                cur_start = day_date
            if cur_len >= longest_len:
                longest_len = cur_len
                longest_start = cur_start
                longest_end = day_date
        else:
            cur_len = 0
            cur_start = None
        prev_date = day_date

    # Compute active current streak (allow today == 0 if yesterday > 0)
    day_lookup = dict(sorted_days)
    check_day = today
    if day_lookup.get(check_day, 0) == 0 and day_lookup.get(check_day - dt.timedelta(days=1), 0) > 0:
        check_day = check_day - dt.timedelta(days=1)
    active_streak = 0
    active_end = check_day if day_lookup.get(check_day, 0) > 0 else None
    active_start = active_end
    while day_lookup.get(check_day, 0) > 0:
        active_streak += 1
        active_start = check_day
        check_day -= dt.timedelta(days=1)

    # Last 43 days series (exact 6 weeks + today -> mathematically even 7-day X ticks ending on today!)
    last_43: list[tuple[dt.date, int]] = []
    for offset in range(42, -1, -1):
        d = today - dt.timedelta(days=offset)
        last_43.append((d, day_lookup.get(d, 0)))

    # Languages & repos aggregation
    repos_nodes = data["repositories"]["nodes"]
    lang_bytes: dict[str, int] = {}
    lang_colors: dict[str, str] = {}
    total_stars = 0
    total_forks = 0
    repo_by_name: dict[str, dict[str, Any]] = {}
    for r in repos_nodes:
        repo_by_name[r["name"]] = r
        total_stars += r.get("stargazerCount", 0)
        total_forks += r.get("forkCount", 0)
        if not r.get("isFork"):
            for edge in r["languages"]["edges"]:
                lname = edge["node"]["name"]
                lang_bytes[lname] = lang_bytes.get(lname, 0) + edge["size"]
                if edge["node"].get("color"):
                    lang_colors[lname] = edge["node"]["color"]

    created_date = dt.date.fromisoformat(data["createdAt"][:10])
    years_active = max(1, (today - created_date).days // 365)

    return {
        "username": data["login"],
        "name": data.get("name") or data["login"],
        "created_date": created_date,
        "years_active": years_active,
        "today": today,
        "followers": data["followers"]["totalCount"],
        "following": data["following"]["totalCount"],
        "public_repos": data["repositories"]["totalCount"],
        "total_stars": total_stars,
        "total_forks": total_forks,
        "all_contribs": max(all_contribs, sum(v for _, v in sorted_days)),
        "year_contribs": data["contributionsCollection"]["contributionCalendar"]["totalContributions"],
        "all_commits": all_commits,
        "all_prs": all_prs,
        "all_issues": all_issues,
        "all_reviews": all_reviews,
        "longest_streak": longest_len,
        "longest_start": longest_start,
        "longest_end": longest_end,
        "current_streak": active_streak,
        "current_start": active_start,
        "current_end": active_end,
        "last_43": last_43,
        "lang_bytes": lang_bytes,
        "lang_colors": lang_colors,
        "repo_by_name": repo_by_name,
        "total_days_active": sum(1 for _, v in sorted_days if v > 0),
    }


def fmt_date_short(d: dt.date | None) -> str:
    if not d:
        return "—"
    return d.strftime("%b %d, %Y")


def compute_rank(m: dict[str, Any]) -> tuple[str, float]:
    score = (
        min(m["years_active"] * 8, 40)
        + min(m["public_repos"] * 1.4, 24)
        + min(math.log1p(m["all_contribs"]) * 5.2, 24)
        + min((m["all_prs"] + m["all_issues"]) * 0.4, 8)
        + min(m["total_stars"] * 1.0, 4)
    )
    pct = max(0.35, min(0.95, score / 100.0))
    if score >= 82:
        grade = "S"
    elif score >= 70:
        grade = "A+"
    elif score >= 58:
        grade = "A"
    elif score >= 45:
        grade = "B+"
    else:
        grade = "B"
    return grade, pct


def render_stats_svg(m: dict[str, Any], mode: str) -> str:
    t = THEMES[mode]
    grade, pct = compute_rank(m)
    radius = 44
    circum = 2 * math.pi * radius
    dash_target = circum * (1 - pct)

    # Top languages
    sorted_langs = sorted(m["lang_bytes"].items(), key=lambda x: -x[1])
    total_b = sum(v for _, v in sorted_langs) or 1
    top5 = sorted_langs[:5]
    other_b = sum(v for _, v in sorted_langs[5:])
    lang_entries = [(n, v / total_b * 100.0) for n, v in top5]
    if other_b > 0:
        lang_entries.append(("Other", other_b / total_b * 100.0))

    palette = [t["accent"], t["amber"], t["accent_soft"], t["sky"], t["sage"], t["text_muted"]]

    # Stacked bar segments
    bar_x = 544.0
    bar_w = 424.0
    stacked_rects = []
    cursor_x = bar_x
    for i, (lname, lpct) in enumerate(lang_entries):
        seg_w = max(4.0, bar_w * (lpct / 100.0))
        if i == len(lang_entries) - 1:
            seg_w = max(2.0, bar_x + bar_w - cursor_x)
        stacked_rects.append(
            f'<rect x="{cursor_x:.1f}" y="68" width="{seg_w:.1f}" height="12" fill="{palette[i % len(palette)]}"/>'
        )
        cursor_x += seg_w

    # Individual language progress bars (2 columns x 3 rows)
    lang_rows = []
    for i, (lname, lpct) in enumerate(lang_entries[:6]):
        col = i % 2
        row = i // 2
        lx = 544 + col * 220
        ly = 112 + row * 48
        col_hex = palette[i % len(palette)]
        fill_w = max(8.0, 200.0 * min(1.0, lpct / 60.0))
        lang_rows.append(
            f'<circle cx="{lx + 5}" cy="{ly - 4}" r="4.2" fill="{col_hex}"/>'
            f'<text x="{lx + 16}" y="{ly}" font-family="{FONT_SANS}" font-size="13" font-weight="600" fill="{t["text"]}">{html.escape(lname)}</text>'
            f'<text x="{lx + 200}" y="{ly}" text-anchor="end" font-family="{FONT_MONO}" font-size="12" fill="{t["text_sub"]}">{lpct:.1f}%</text>'
            f'<rect x="{lx}" y="{ly + 9}" width="200" height="6" rx="3" fill="{t["track"]}"/>'
            f'<rect x="{lx}" y="{ly + 9}" width="{fill_w:.1f}" height="6" rx="3" fill="{col_hex}">'
            f'<animate attributeName="width" from="0" to="{fill_w:.1f}" dur="{0.8 + i*0.12:.2f}s" fill="freeze"/>'
            f"</rect>"
        )

    follower_lbl = "1 follower" if m["followers"] == 1 else f"{m['followers']} followers"
    metrics_list = [
        ("Total Contributions", f"{m['all_contribs']:,}", "All-time"),
        ("Public Repositories", f"{m['public_repos']}", f"{len(m['lang_bytes'])} langs"),
        ("PRs & Issues", f"{m['all_prs'] + m['all_issues']}", f"{m['all_prs']} PR · {m['all_issues']} Iss"),
        ("Stars Earned", f"{m['total_stars']}", follower_lbl),
        ("Active Since", f"{m['created_date'].year}", f"{m['years_active']}+ yrs"),
    ]
    metric_svg = []
    my = 90
    for label, val, sub in metrics_list:
        metric_svg.append(
            f'<circle cx="38" cy="{my - 4}" r="3" fill="{t["accent"]}"/>'
            f'<text x="50" y="{my}" font-family="{FONT_SANS}" font-size="13.2" fill="{t["text_sub"]}">{html.escape(label)}</text>'
            f'<text x="242" y="{my}" text-anchor="end" font-family="{FONT_MONO}" font-size="14" font-weight="700" fill="{t["text"]}">{html.escape(val)}</text>'
            f'<text x="252" y="{my}" font-family="{FONT_MONO}" font-size="11" fill="{t["text_muted"]}">{html.escape(sub)}</text>'
        )
        my += 34

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 268" width="1000" height="268" role="img" aria-label="GitHub Overview and Top Languages">
  <defs>
    <clipPath id="stack-clip-{mode}">
      <rect x="544" y="68" width="424" height="12" rx="6"/>
    </clipPath>
    <linearGradient id="ring-grad-{mode}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['accent']}"/>
      <stop offset="100%" stop-color="{t['amber']}"/>
    </linearGradient>
  </defs>
  <style>
    .ring-glow {{ animation: rPulse 3.6s ease-in-out infinite; }}
    @keyframes rPulse {{
      0%, 100% {{ opacity: 0.85; }}
      50% {{ opacity: 1; }}
    }}
  </style>

  <!-- Left card: GitHub Overview -->
  <rect x="0.5" y="0.5" width="490" height="267" rx="16" fill="{t['bg_card']}" stroke="{t['border']}" stroke-width="1"/>
  <text x="28" y="34" font-family="{FONT_MONO}" font-size="12" font-weight="700" letter-spacing="1.8" fill="{t['accent']}">01 // GITHUB TELEMETRY</text>
  <text x="464" y="34" text-anchor="end" font-family="{FONT_MONO}" font-size="11" fill="{t['text_muted']}">@{html.escape(m['username'])}</text>
  <line x1="28" y1="48" x2="464" y2="48" stroke="{t['rule']}" stroke-width="1"/>

  {"".join(metric_svg)}

  <!-- Animated Rank Ring -->
  <g transform="translate(402, 152)">
    <circle cx="0" cy="0" r="{radius}" fill="none" stroke="{t['track']}" stroke-width="8"/>
    <circle cx="0" cy="0" r="{radius}" fill="none" stroke="url(#ring-grad-{mode})" stroke-width="8" stroke-linecap="round"
            stroke-dasharray="{circum:.2f}" stroke-dashoffset="{dash_target:.2f}" transform="rotate(-90)" class="ring-glow">
      <animate attributeName="stroke-dashoffset" from="{circum:.2f}" to="{dash_target:.2f}" dur="1.3s" fill="freeze"/>
    </circle>
    <text x="0" y="6" text-anchor="middle" font-family="{FONT_SANS}" font-size="28" font-weight="800" fill="{t['text']}">{grade}</text>
    <text x="0" y="25" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.5" letter-spacing="1.2" fill="{t['text_muted']}">DEV RANK</text>
  </g>

  <!-- Right card: Top Languages -->
  <rect x="510.5" y="0.5" width="489" height="267" rx="16" fill="{t['bg_card']}" stroke="{t['border']}" stroke-width="1"/>
  <text x="544" y="34" font-family="{FONT_MONO}" font-size="12" font-weight="700" letter-spacing="1.8" fill="{t['accent']}">02 // TOP LANGUAGES</text>
  <text x="968" y="34" text-anchor="end" font-family="{FONT_MONO}" font-size="11" fill="{t['text_muted']}">{len(m['lang_bytes'])} DETECTED</text>
  <line x1="544" y1="48" x2="968" y2="48" stroke="{t['rule']}" stroke-width="1"/>

  <g clip-path="url(#stack-clip-{mode})">
    <rect x="544" y="68" width="424" height="12" fill="{t['track']}"/>
    {"".join(stacked_rects)}
  </g>

  {"".join(lang_rows)}
</svg>
"""


def render_streak_svg(m: dict[str, Any], mode: str) -> str:
    t = THEMES[mode]
    cur_range = (
        f"{fmt_date_short(m['current_start'])} – {fmt_date_short(m['current_end'])}"
        if m["current_streak"] > 0
        else "Ready for next commit"
    )
    long_range = (
        f"{fmt_date_short(m['longest_start'])} – {fmt_date_short(m['longest_end'])}"
        if m["longest_streak"] > 0
        else "—"
    )
    total_range = f"{fmt_date_short(m['created_date'])} – Present"
    ring_r = 44
    ring_c = 2 * math.pi * ring_r

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 194" width="1000" height="194" role="img" aria-label="GitHub Contribution Streak">
  <defs>
    <linearGradient id="st-grad-{mode}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['accent']}"/>
      <stop offset="100%" stop-color="{t['amber']}"/>
    </linearGradient>
    <radialGradient id="st-glow-{mode}" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t['accent']}" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="{t['accent']}" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <style>
    .flame-pulse {{ transform-box: fill-box; transform-origin: center; animation: fPulse 2.4s ease-in-out infinite; }}
    .halo-pulse {{ animation: hPulse 3.5s ease-in-out infinite; }}
    @keyframes fPulse {{
      0%, 100% {{ transform: scale(1); }}
      50% {{ transform: scale(1.12); }}
    }}
    @keyframes hPulse {{
      0%, 100% {{ opacity: 0.65; }}
      50% {{ opacity: 1; }}
    }}
  </style>

  <rect x="0.5" y="0.5" width="999" height="193" rx="16" fill="{t['bg_card']}" stroke="{t['border']}" stroke-width="1"/>
  <!-- Ambient glow behind center streak ring -->
  <circle cx="500" cy="88" r="78" fill="url(#st-glow-{mode})" class="halo-pulse"/>

  <!-- Column dividers -->
  <line x1="333" y1="28" x2="333" y2="166" stroke="{t['rule']}" stroke-width="1"/>
  <line x1="667" y1="28" x2="667" y2="166" stroke="{t['rule']}" stroke-width="1"/>

  <!-- Left: Total Contributions -->
  <text x="166" y="42" text-anchor="middle" font-family="{FONT_MONO}" font-size="11.5" font-weight="600" letter-spacing="1.6" fill="{t['text_muted']}">TOTAL CONTRIBUTIONS</text>
  <text x="166" y="102" text-anchor="middle" font-family="{FONT_SANS}" font-size="44" font-weight="800" fill="{t['text']}">{m['all_contribs']:,}</text>
  <text x="166" y="132" text-anchor="middle" font-family="{FONT_SANS}" font-size="13" font-weight="500" fill="{t['accent']}">{m['total_days_active']} Active Days · 累计活跃天数</text>
  <text x="166" y="158" text-anchor="middle" font-family="{FONT_MONO}" font-size="11.5" fill="{t['text_muted']}">{total_range}</text>

  <!-- Center: Current Streak with Animated Flame Ring -->
  <g transform="translate(500, 82)">
    <circle cx="0" cy="0" r="{ring_r}" fill="none" stroke="{t['track']}" stroke-width="6"/>
    <circle cx="0" cy="0" r="{ring_r}" fill="none" stroke="url(#st-grad-{mode})" stroke-width="6" stroke-linecap="round"
            stroke-dasharray="{ring_c * 0.84:.1f} {ring_c * 0.16:.1f}" transform="rotate(-62)"/>
    <!-- Flame badge at top of ring -->
    <circle cx="0" cy="-44" r="13" fill="{t['bg_card']}"/>
    <path d="M0 -54 C3 -49 7 -47 7 -42 C7 -38 4 -35 0 -35 C-4 -35 -7 -38 -7 -42 C-7 -46 -3 -49 -1 -51 C-1 -48 1 -47 2 -49 C2 -51 1 -53 0 -54 Z"
          fill="{t['accent']}" class="flame-pulse"/>
    <text x="0" y="12" text-anchor="middle" font-family="{FONT_SANS}" font-size="36" font-weight="800" fill="{t['text']}">{m['current_streak']}</text>
  </g>
  <text x="500" y="146" text-anchor="middle" font-family="{FONT_MONO}" font-size="12" font-weight="700" letter-spacing="1.6" fill="{t['accent']}">CURRENT STREAK · 当前连续</text>
  <text x="500" y="168" text-anchor="middle" font-family="{FONT_MONO}" font-size="11.5" fill="{t['text_muted']}">{cur_range}</text>

  <!-- Right: Longest Streak -->
  <text x="834" y="42" text-anchor="middle" font-family="{FONT_MONO}" font-size="11.5" font-weight="600" letter-spacing="1.6" fill="{t['text_muted']}">LONGEST STREAK</text>
  <text x="834" y="102" text-anchor="middle" font-family="{FONT_SANS}" font-size="44" font-weight="800" fill="{t['text']}">{m['longest_streak']}</text>
  <text x="834" y="132" text-anchor="middle" font-family="{FONT_SANS}" font-size="13" font-weight="500" fill="{t['amber']}">Days Record · 最长连续纪录</text>
  <text x="834" y="158" text-anchor="middle" font-family="{FONT_MONO}" font-size="11.5" fill="{t['text_muted']}">{long_range}</text>
</svg>
"""


def smooth_bezier_path(points: list[tuple[float, float]]) -> str:
    if len(points) < 2:
        return ""
    parts = [f"M {points[0][0]:.1f} {points[0][1]:.1f}"]
    for i in range(len(points) - 1):
        p0 = points[i - 1] if i > 0 else points[i]
        p1 = points[i]
        p2 = points[i + 1]
        p3 = points[i + 2] if i + 2 < len(points) else p2
        cp1x = p1[0] + (p2[0] - p0[0]) / 6.0
        cp1y = p1[1] + (p2[1] - p0[1]) / 6.0
        cp2x = p2[0] - (p3[0] - p1[0]) / 6.0
        cp2y = p2[1] - (p3[1] - p1[1]) / 6.0
        # Clamp control points inside chart vertical bounds to avoid overshoot below baseline
        ymin = min(p1[1], p2[1])
        ymax = max(p1[1], p2[1])
        cp1y = max(ymin, min(ymax, cp1y))
        cp2y = max(ymin, min(ymax, cp2y))
        parts.append(f"C {cp1x:.1f} {cp1y:.1f}, {cp2x:.1f} {cp2y:.1f}, {p2[0]:.1f} {p2[1]:.1f}")
    return " ".join(parts)


def render_activity_svg(m: dict[str, Any], mode: str) -> str:
    t = THEMES[mode]
    series = m["last_43"]
    counts = [v for _, v in series]
    window_total = sum(counts)
    peak_val = max(counts) if counts else 0
    y_max = max(4, int(math.ceil(peak_val * 1.25 / 4.0) * 4))

    left, right, top, bottom = 58.0, 962.0, 74.0, 198.0
    width = right - left
    height = bottom - top

    pts: list[tuple[float, float]] = []
    peak_idx = 0
    for i, (_, val) in enumerate(series):
        x = left + (width * i / max(1, len(series) - 1))
        y = bottom - (height * (val / y_max))
        pts.append((x, y))
        if val >= series[peak_idx][1]:
            peak_idx = i

    line_d = smooth_bezier_path(pts)
    area_d = f"{line_d} L {pts[-1][0]:.1f} {bottom:.1f} L {pts[0][0]:.1f} {bottom:.1f} Z"

    # Horizontal gridlines
    grid_svg = []
    for step in range(5):
        gy = bottom - (height * step / 4.0)
        gval = int(round(y_max * step / 4.0))
        grid_svg.append(
            f'<line x1="{left:.0f}" y1="{gy:.1f}" x2="{right:.0f}" y2="{gy:.1f}" stroke="{t["grid"]}" stroke-width="1" stroke-dasharray="3 4"/>'
            f'<text x="{left - 10:.0f}" y="{gy + 4:.1f}" text-anchor="end" font-family="{FONT_MONO}" font-size="10.5" fill="{t["text_muted"]}">{gval}</text>'
        )

    # Evenly spaced weekly X-axis ticks (indices 0, 7, 14, 21, 28, 35, 42 — zero collision!)
    xticks = []
    for i in range(0, len(series), 7):
        d, _ = series[i]
        tx = pts[i][0]
        is_last = i == len(series) - 1
        anchor = "start" if i == 0 else ("end" if is_last else "middle")
        color = t["accent"] if is_last else t["text_muted"]
        weight = "700" if is_last else "400"
        xticks.append(
            f'<text x="{tx:.1f}" y="{bottom + 24:.0f}" text-anchor="{anchor}" font-family="{FONT_MONO}" font-size="10.8" font-weight="{weight}" fill="{color}">{d.strftime("%m-%d")}</text>'
        )

    # Active day dots
    dots = []
    for i, (_, val) in enumerate(series):
        if val > 0:
            px, py = pts[i]
            dots.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="3.4" fill="{t["bg_card"]}" stroke="{t["accent"]}" stroke-width="2"/>')

    peak_x, peak_y = pts[peak_idx]
    peak_date = series[peak_idx][0].strftime("%b %d")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 246" width="1000" height="246" role="img" aria-label="6-Week Contribution Activity Graph">
  <defs>
    <linearGradient id="area-grad-{mode}" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{t['accent']}" stop-opacity="0.34"/>
      <stop offset="100%" stop-color="{t['accent']}" stop-opacity="0.01"/>
    </linearGradient>
    <linearGradient id="line-grad-{mode}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['amber']}"/>
      <stop offset="50%" stop-color="{t['accent']}"/>
      <stop offset="100%" stop-color="{t['accent_soft']}"/>
    </linearGradient>
  </defs>
  <style>
    .peak-ring {{ transform-box: fill-box; transform-origin: center; animation: pRing 2.2s ease-out infinite; }}
    .spline-draw {{ stroke-dasharray: 1800; stroke-dashoffset: 0; animation: sDraw 1.8s ease-out 1; }}
    @keyframes pRing {{
      0% {{ transform: scale(1); opacity: 0.9; }}
      100% {{ transform: scale(3.2); opacity: 0; }}
    }}
    @keyframes sDraw {{
      from {{ stroke-dashoffset: 1800; }}
      to {{ stroke-dashoffset: 0; }}
    }}
  </style>

  <rect x="0.5" y="0.5" width="999" height="245" rx="16" fill="{t['bg_card']}" stroke="{t['border']}" stroke-width="1"/>
  <text x="28" y="34" font-family="{FONT_MONO}" font-size="12" font-weight="700" letter-spacing="1.8" fill="{t['accent']}">03 // ACTIVITY GRAPH</text>
  <text x="232" y="34" font-family="{FONT_SANS}" font-size="12.5" fill="{t['text_muted']}">·  近 6 周代码活跃曲线</text>
  <rect x="696" y="16" width="276" height="24" rx="12" fill="{t['pill_bg']}" stroke="{t['pill_border']}" stroke-width="1"/>
  <text x="834" y="32" text-anchor="middle" font-family="{FONT_MONO}" font-size="11" font-weight="600" fill="{t['accent']}">6W TOTAL: {window_total}  ·  PEAK: {peak_val}/D ({peak_date})</text>
  <line x1="28" y1="50" x2="972" y2="50" stroke="{t['rule']}" stroke-width="1"/>

  {"".join(grid_svg)}
  <path d="{area_d}" fill="url(#area-grad-{mode})"/>
  <path d="{line_d}" fill="none" stroke="url(#line-grad-{mode})" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round" class="spline-draw"/>
  {"".join(dots)}

  <!-- Pulsing beacon on peak day -->
  <circle cx="{peak_x:.1f}" cy="{peak_y:.1f}" r="4.5" fill="{t['amber']}"/>
  <circle cx="{peak_x:.1f}" cy="{peak_y:.1f}" r="4.5" fill="none" stroke="{t['amber']}" stroke-width="1.8" class="peak-ring"/>

  {"".join(xticks)}
</svg>
"""


def render_trophies_svg(m: dict[str, Any], mode: str) -> str:
    t = THEMES[mode]

    def tier(val: int, thresholds: tuple[int, int, int, int]) -> tuple[str, float, str]:
        s, a, b, c = thresholds
        if val >= s:
            return "S", 1.0, t["gold"]
        if val >= a:
            return "A", 0.78 + 0.18 * (val - a) / max(1, s - a), t["accent"]
        if val >= b:
            return "B", 0.52 + 0.24 * (val - b) / max(1, a - b), t["amber"]
        if val >= c:
            return "C", 0.30 + 0.20 * (val - c) / max(1, b - c), t["accent_soft"]
        return "D", 0.22, t["text_muted"]

    trophies = [
        ("VETERAN", f"{m['years_active']}+ yrs", f"Since {m['created_date'].year}", *tier(m["years_active"], (6, 4, 2, 1))),
        ("POLYGLOT", f"{len(m['lang_bytes'])} langs", "Multi-stack", *tier(len(m["lang_bytes"]), (10, 7, 4, 2))),
        ("ARCHITECT", f"{m['public_repos']} repos", "Public builds", *tier(m["public_repos"], (25, 15, 8, 3))),
        ("BUILDER", f"{m['all_contribs']:,}", "Contributions", *tier(m["all_contribs"], (500, 150, 50, 15))),
        ("COLLAB", f"{m['all_prs'] + m['all_issues']}", "PRs & Issues", *tier(m["all_prs"] + m["all_issues"], (40, 20, 10, 3))),
        ("STREAKER", f"{m['longest_streak']}d max", "Peak streak", *tier(m["longest_streak"], (14, 7, 4, 2))),
    ]

    cards = []
    card_w = 154
    gap = 15.2
    for idx, (title, value, sub, rank, fill_ratio, color) in enumerate(trophies):
        x = idx * (card_w + gap)
        cx = x + card_w / 2.0
        prog_w = max(14.0, (card_w - 28) * min(1.0, fill_ratio))
        cards.append(
            f'<g transform="translate({x:.1f}, 0)">'
            f'<rect x="0.5" y="0.5" width="{card_w - 1}" height="175" rx="14" fill="{t["bg_card"]}" stroke="{t["border"]}" stroke-width="1"/>'
            f'<rect x="14" y="1" width="{card_w - 28}" height="2.6" rx="1.3" fill="{color}"/>'
            # Top title + rank pill
            f'<text x="14" y="28" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" letter-spacing="1.2" fill="{t["text_muted"]}">{title}</text>'
            f'<rect x="{card_w - 38}" y="14" width="24" height="19" rx="6" fill="{t["bg_elev"]}" stroke="{color}" stroke-width="1"/>'
            f'<text x="{card_w - 26}" y="27.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="11" font-weight="800" fill="{color}">{rank}</text>'
            # Hex shield emblem
            f'<g transform="translate({card_w/2:.1f}, 76)">'
            f'<polygon points="0,-28 24,-14 24,14 0,28 -24,14 -24,-14" fill="{t["bg"]}" stroke="{color}" stroke-width="1.8"/>'
            f'<polygon points="0,-20 17,-10 17,10 0,20 -17,10 -17,-10" fill="{color}" fill-opacity="0.14"/>'
            # Mini minimalist trophy silhouette inside hex
            f'<path d="M-8 -8 H8 V-1 C8 4 4.5 7.5 0 7.5 C-4.5 7.5 -8 4 -8 -1 Z M-8 -6 H-12 C-12 -1 -10 2 -7 2 M8 -6 H12 C12 -1 10 2 7 2 M0 7.5 V12 M-5 12 H5" '
            f'fill="none" stroke="{color}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>'
            f"</g>"
            # Metric value + subtitle
            f'<text x="{card_w/2:.1f}" y="128" text-anchor="middle" font-family="{FONT_SANS}" font-size="18.5" font-weight="800" fill="{t["text"]}">{html.escape(value)}</text>'
            f'<text x="{card_w/2:.1f}" y="146" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.5" fill="{t["text_muted"]}">{html.escape(sub)}</text>'
            # Bottom animated progress bar
            f'<rect x="14" y="158" width="{card_w - 28}" height="5" rx="2.5" fill="{t["track"]}"/>'
            f'<rect x="14" y="158" width="{prog_w:.1f}" height="5" rx="2.5" fill="{color}">'
            f'<animate attributeName="width" from="0" to="{prog_w:.1f}" dur="{0.75 + idx*0.1:.2f}s" fill="freeze"/>'
            f"</rect>"
            f"</g>"
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 176" width="1000" height="176" role="img" aria-label="GitHub Achievement Trophies">
  {"".join(cards)}
</svg>
"""


def render_project_card_svg(spec: dict[str, str], repo_data: dict[str, Any] | None, mode: str) -> str:
    t = THEMES[mode]
    stars = repo_data.get("stargazerCount", 0) if repo_data else 0
    forks = repo_data.get("forkCount", 0) if repo_data else 0
    prim = (repo_data or {}).get("primaryLanguage") or {}
    lang_name = prim.get("name") or spec["fallback_lang"]
    lang_color = prim.get("color") or spec["fallback_color"]
    pushed_raw = (repo_data or {}).get("pushedAt") or ""
    pushed_lbl = pushed_raw[:7] if len(pushed_raw) >= 7 else "active"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 490 164" width="490" height="164" role="img" aria-label="{html.escape(spec['title'])}">
  <defs>
    <linearGradient id="ptop-{spec['repo']}-{mode}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['accent']}"/>
      <stop offset="65%" stop-color="{t['amber']}"/>
      <stop offset="100%" stop-color="{t['accent']}" stop-opacity="0"/>
    </linearGradient>
  </defs>

  <rect x="0.5" y="0.5" width="489" height="163" rx="15" fill="{t['bg_card']}" stroke="{t['border']}" stroke-width="1"/>
  <rect x="20" y="1" width="210" height="2.8" rx="1.4" fill="url(#ptop-{spec['repo']}-{mode})"/>

  <!-- Tag pill + external arrow -->
  <rect x="22" y="18" width="102" height="21" rx="10.5" fill="{t['pill_bg']}" stroke="{t['pill_border']}" stroke-width="1"/>
  <text x="73" y="32.2" text-anchor="middle" font-family="{FONT_MONO}" font-size="10" font-weight="700" letter-spacing="1.2" fill="{t['accent']}">{html.escape(spec['tag'])}</text>
  <text x="466" y="33" text-anchor="end" font-family="{FONT_MONO}" font-size="14" font-weight="700" fill="{t['accent']}">↗</text>

  <!-- Title -->
  <text x="22" y="66" font-family="{FONT_SANS}" font-size="18" font-weight="700" fill="{t['text']}">{html.escape(spec['title'])}</text>

  <!-- Bilingual description -->
  <text x="22" y="92" font-family="{FONT_SANS}" font-size="12.8" fill="{t['text_sub']}">{html.escape(spec['line1'])}</text>
  <text x="22" y="113" font-family="{FONT_SANS}" font-size="12.5" fill="{t['text_muted']}">{html.escape(spec['line2'])}</text>

  <!-- Bottom metadata footer -->
  <line x1="22" y1="129" x2="468" y2="129" stroke="{t['rule']}" stroke-width="1"/>
  <circle cx="28" cy="146" r="4.8" fill="{lang_color}"/>
  <text x="40" y="150" font-family="{FONT_MONO}" font-size="11.5" font-weight="600" fill="{t['text_sub']}">{html.escape(lang_name)}</text>

  <!-- Crisp vector star & fork icons -->
  <g transform="translate(150, 140)">
    <path d="M5.5 0 L7.1 3.4 L10.8 3.9 L8.1 6.5 L8.8 10.2 L5.5 8.4 L2.2 10.2 L2.9 6.5 L0.2 3.9 L3.9 3.4 Z" fill="{t['amber']}"/>
    <text x="16" y="9.5" font-family="{FONT_MONO}" font-size="11.5" font-weight="600" fill="{t['amber']}">{stars}</text>
  </g>
  <g transform="translate(212, 139)">
    <circle cx="2.5" cy="2.5" r="1.8" fill="none" stroke="{t['text_muted']}" stroke-width="1.3"/>
    <circle cx="9.5" cy="2.5" r="1.8" fill="none" stroke="{t['text_muted']}" stroke-width="1.3"/>
    <circle cx="6" cy="10.2" r="1.8" fill="none" stroke="{t['text_muted']}" stroke-width="1.3"/>
    <path d="M2.5 4.3 V5.8 C2.5 7 6 7 6 8.4 M9.5 4.3 V5.8 C9.5 7 6 7 6 8.4" fill="none" stroke="{t['text_muted']}" stroke-width="1.3"/>
    <text x="16" y="10.5" font-family="{FONT_MONO}" font-size="11.5" fill="{t['text_muted']}">{forks}</text>
  </g>
  <text x="468" y="150" text-anchor="end" font-family="{FONT_MONO}" font-size="11" fill="{t['text_muted']}">UPDATED {pushed_lbl}</text>
</svg>
"""


def render_quote_svg(today: dt.date, mode: str) -> str:
    t = THEMES[mode]
    en, zh, author = QUOTES[today.timetuple().tm_yday % len(QUOTES)]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 122" width="1000" height="122" role="img" aria-label="Daily Dev Signal Quote">
  <defs>
    <linearGradient id="qline-{mode}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['accent']}" stop-opacity="0.2"/>
      <stop offset="50%" stop-color="{t['accent']}"/>
      <stop offset="100%" stop-color="{t['amber']}"/>
    </linearGradient>
  </defs>
  <style>
    .ecg {{
      stroke-dasharray: 240;
      animation: ecgMove 3.4s linear infinite;
    }}
    @keyframes ecgMove {{
      0% {{ stroke-dashoffset: 240; }}
      100% {{ stroke-dashoffset: 0; }}
    }}
  </style>

  <rect x="0.5" y="0.5" width="999" height="121" rx="15" fill="{t['bg_card']}" stroke="{t['border']}" stroke-width="1"/>
  <!-- Left animated oscilloscope pulse -->
  <rect x="20" y="20" width="136" height="82" rx="10" fill="{t['bg']}" stroke="{t['rule']}" stroke-width="1"/>
  <path d="M32 62 H54 L63 42 L73 82 L83 34 L94 74 L103 55 L112 62 H144"
        fill="none" stroke="{t['rule']}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M32 62 H54 L63 42 L73 82 L83 34 L94 74 L103 55 L112 62 H144"
        fill="none" stroke="url(#qline-{mode})" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" class="ecg"/>
  <text x="88" y="94" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.5" letter-spacing="1.4" fill="{t['text_muted']}">DEV SIGNAL</text>

  <!-- Quote content -->
  <text x="182" y="42" font-family="{FONT_SANS}" font-size="16" font-weight="600" fill="{t['text']}">“{html.escape(en)}”</text>
  <text x="182" y="70" font-family="{FONT_SANS}" font-size="13.8" fill="{t['text_sub']}">{html.escape(zh)}</text>
  <text x="182" y="97" font-family="{FONT_MONO}" font-size="11.5" fill="{t['accent']}">— {html.escape(author)}</text>
  <text x="974" y="97" text-anchor="end" font-family="{FONT_MONO}" font-size="11" fill="{t['text_muted']}">SYNCED · {today.isoformat()}</text>
</svg>
"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate dynamic GitHub profile SVGs")
    parser.add_argument("--username", default=os.environ.get("GITHUB_USERNAME", "cuiliangruihai"))
    parser.add_argument("--out-dir", default="dist")
    args = parser.parse_args()

    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not token:
        print("Error: GITHUB_TOKEN or GH_TOKEN environment variable is required.", file=sys.stderr)
        sys.exit(1)

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    metrics = fetch_github_data(args.username, token)

    for mode in ("dark", "light"):
        (out_dir / f"stats-{mode}.svg").write_text(render_stats_svg(metrics, mode), encoding="utf-8")
        (out_dir / f"streak-{mode}.svg").write_text(render_streak_svg(metrics, mode), encoding="utf-8")
        (out_dir / f"activity-{mode}.svg").write_text(render_activity_svg(metrics, mode), encoding="utf-8")
        (out_dir / f"trophies-{mode}.svg").write_text(render_trophies_svg(metrics, mode), encoding="utf-8")
        (out_dir / f"quote-{mode}.svg").write_text(render_quote_svg(metrics["today"], mode), encoding="utf-8")
        for spec in FEATURED_PROJECTS:
            rdata = metrics["repo_by_name"].get(spec["repo"])
            (out_dir / f"project-{spec['repo']}-{mode}.svg").write_text(
                render_project_card_svg(spec, rdata, mode), encoding="utf-8"
            )

    print(
        f"Generated dynamic SVGs for @{metrics['username']} in {out_dir} "
        f"(contribs={metrics['all_contribs']}, longest_streak={metrics['longest_streak']}, "
        f"current_streak={metrics['current_streak']}, repos={metrics['public_repos']})"
    )


if __name__ == "__main__":
    main()
