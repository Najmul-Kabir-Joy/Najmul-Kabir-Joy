#!/usr/bin/env python3
"""Build the animated SVG assets used by the profile README.

Reads public data for one GitHub account through the GraphQL API and writes
self-contained SVG files into ../assets. It needs only the Python standard
library and talks to api.github.com and nothing else.

    GITHUB_TOKEN=<token> python3 scripts/build_profile.py

Everything you are likely to want to change is in the "Settings" block below.
"""
import datetime as dt
import json
import math
import os
import random
import sys
import urllib.request
from collections import Counter
from pathlib import Path
from xml.sax.saxutils import escape

# --------------------------------------------------------------------------
# Settings
# --------------------------------------------------------------------------
LOGIN = (
    os.environ.get("PROFILE_LOGIN")
    or os.environ.get("GITHUB_REPOSITORY_OWNER")
    or "Najmul-Kabir-Joy"
)
DISPLAY_NAME = "Md. Najmul Kabir"
GREETING = "HI THERE, I'M"

# Lines the hero types out, one after another.
TYPED_LINES = [
    "Full-Stack AI Product Engineer",
    "5+ years building SaaS products",
    "Voice AI · Conversational AI · Automation",
    "Based in Dhaka, Bangladesh",
]

# Section headings: file name -> label.
HEADINGS = {
    "about": "About me",
    "projects": "What I'm building",
    "stack": "Tech stack",
    "stats": "GitHub at a glance",
    "connect": "Let's connect",
}

# Link buttons: file name, label, icon.
BUTTONS = [
    ("linkedin", "LinkedIn", "linkedin"),
    ("receptionist", "My AI Receptionist", "mic"),
    ("relayops", "RelayOps", "chat"),
    ("repos", "Repositories", "repo"),
]

# Flagship product cards. Both source repositories are private, so these
# cards describe the products and link to their public sites. Keep every
# claim limited to what is actually built.
FLAGSHIPS = [
    {
        "slug": "my-ai-receptionist",
        "title": "My AI Receptionist",
        "icon": "mic",
        "status": "Live demo",
        "subtitle": "Voice AI for business calls and appointments",
        "blurb": "Answers calls, handles questions about the business, and "
        "books, reschedules or cancels appointments in Google Calendar.",
        "highlights": [
            "Real-time voice: speech-to-text, LLM, text-to-speech",
            "Phone calls over SIP and calls from the browser",
            "Confirmed, idempotent calendar bookings",
            "Multi-tenant dashboard secured by Postgres RLS",
        ],
        "tags": ["Next.js", "Python", "LiveKit", "OpenAI", "Supabase"],
    },
    {
        "slug": "relayops",
        "title": "RelayOps",
        "icon": "chat",
        "status": "Early release",
        "subtitle": "AI customer operations for social-commerce SMBs",
        "blurb": "Answers Facebook Messenger customers in Bangla, English and "
        "Banglish, captures structured orders and escalates to staff.",
        "highlights": [
            "Duplicate-safe webhooks, in-order replies, retries",
            "Server re-checks prices and stock before orders",
            "Product matching from customer photos",
            "Human takeover that blocks stale AI replies",
        ],
        "tags": ["Next.js", "Express", "Prisma", "OpenAI", "Gemini"],
    },
]

# Smaller cards for public side projects. `repo` must be one of your public
# repositories; the language shown on the card is read from GitHub.
PROJECTS = [
    {
        "repo": "movie-watchlist",
        "title": "Movie Watchlist",
        "blurb": "Search TMDB, browse regional releases and keep a personal "
        "watchlist. Storybook stories, Vitest tests.",
        "tags": ["React", "Zustand", "Vitest"],
    },
    {
        "repo": "muskil-aasan-mobile",
        "title": "Muskil Aasan",
        "blurb": "Mobile prototype of a micro-job marketplace for Dhaka: "
        "post a task, compare offers and track the job.",
        "tags": ["Expo", "React Native"],
    },
]

FOOTER_TEXT = "Thanks for stopping by"

# --------------------------------------------------------------------------
# Theme
# --------------------------------------------------------------------------
BG = "#0d1117"
LINE = "#30363d"
TRACK = "#21262d"
TEXT = "#e6edf3"
SOFT = "#c9d1d9"
MUTED = "#8b949e"
A1, A2, A3, HOT = "#38bdf8", "#818cf8", "#c084fc", "#f472b6"
# Headings sit directly on the page, so they must read on light and dark themes.
HEAD_1, HEAD_2 = "#3b82f6", "#8b5cf6"
LEVEL_FILL = ["#161b22", "#1d3566", "#2f5cc0", "#6878f2", "#b18cff"]
SNAKE_FILL = ["#fb7185", "#f472b6", "#e879f9", "#c084fc", "#a78bfa"]
SANS = "'Segoe UI',-apple-system,BlinkMacSystemFont,'Helvetica Neue',Ubuntu,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

ACCENT_DEF = (
    f'<linearGradient id="acc" x1="0" y1="0" x2="1" y2="0">'
    f'<stop offset="0" stop-color="{A1}"/><stop offset=".55" stop-color="{A2}"/>'
    f'<stop offset="1" stop-color="{A3}"/></linearGradient>'
)
REDUCED_MOTION = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def esc(text):
    return escape(str(text), {'"': "&quot;"})


def num(value):
    """Short, stable number formatting for SVG attributes."""
    return f"{value:.2f}".rstrip("0").rstrip(".")


def svg(width, height, title, body, defs="", css=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" fill="none" role="img" aria-label="{esc(title)}">'
        f"<title>{esc(title)}</title><defs>{ACCENT_DEF}{defs}</defs>"
        f"<style>{css}{REDUCED_MOTION}</style>{body}</svg>\n"
    )


def card(width, height):
    """Shared card background. Returns (defs, body)."""
    defs = (
        f'<clipPath id="cc"><rect width="{width}" height="{height}" rx="14"/></clipPath>'
        f'<radialGradient id="glow" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" '
        f'gradientTransform="translate({width - 20} -10) scale(210)">'
        f'<stop offset="0" stop-color="{A2}" stop-opacity=".2"/>'
        f'<stop offset="1" stop-color="{A2}" stop-opacity="0"/></radialGradient>'
    )
    body = (
        f'<g clip-path="url(#cc)"><rect width="{width}" height="{height}" fill="{BG}"/>'
        f'<rect width="{width}" height="{height}" fill="url(#glow)"/></g>'
        f'<rect x=".5" y=".5" width="{width - 1}" height="{height - 1}" rx="13.5" stroke="{LINE}"/>'
    )
    return defs, body


CARD_CSS = (
    f".t{{font:700 17px {SANS};fill:url(#acc)}}"
    f".l{{font:500 13.5px {SANS};fill:{SOFT}}}"
    f".v{{font:700 14px {SANS};fill:{TEXT}}}"
    f".m{{font:400 12px {SANS};fill:{MUTED}}}"
    ".f{animation:f .7s ease both}"
    "@keyframes f{from{opacity:0;transform:translateY(6px)}}"
)

ICONS = {
    "calendar": '<rect x="2" y="3" width="12" height="11" rx="2"/><path d="M2 7h12M5.5 1.5v3M10.5 1.5v3"/>',
    "pulse": '<path d="M1.5 8.5h3l2-5.5 3 10 2-4.5h3"/>',
    "flame": '<path d="M8.2 1.5c.2 2.4 3.3 3.7 3.3 7.1a3.5 3.5 0 0 1-7 0c0-1.3.5-2.3 1.2-3.1.2 1 .7 1.6 1.3 1.7C6.9 5.3 7 3.3 8.2 1.5z"/>',
    "repo": '<rect x="3" y="2" width="10" height="12" rx="1.6"/><path d="M6 2v12M8.5 5.5h2.2M8.5 8h2.2"/>',
    "clock": '<circle cx="8" cy="8" r="6"/><path d="M8 4.6V8l2.4 1.5"/>',
    "globe": '<circle cx="8" cy="8" r="6.2"/><ellipse cx="8" cy="8" rx="2.7" ry="6.2"/><path d="M1.8 8h12.4"/>',
    "mic": '<rect x="5.5" y="1.5" width="5" height="8.5" rx="2.5"/><path d="M3 7.5a5 5 0 0 0 10 0M8 12.5v2M5.5 14.5h5"/>',
    "chat": '<path d="M2 3.5A1.5 1.5 0 0 1 3.5 2h9A1.5 1.5 0 0 1 14 3.5v6a1.5 1.5 0 0 1-1.5 1.5H6l-3.5 3z"/><path d="M5 5.5h6M5 8h4"/>',
    "check": '<path d="M3 8.5l3 3 7-7"/>',
    "linkedin": '<rect x="1.5" y="1.5" width="13" height="13" rx="2.5"/><path d="M5 7v4.5M8 11.5V7m0 2.2c0-1.3.8-2.2 1.9-2.2s1.6.8 1.6 2v2.5"/><circle cx="5" cy="4.8" r=".35" fill="currentColor"/>',
}


def icon(name, x, y, size=16, color=A1):
    return (
        f'<g transform="translate({x} {y}) scale({num(size / 16)})" stroke="{color}" color="{color}" '
        f'stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</g>'
    )


# --------------------------------------------------------------------------
# GitHub data
# --------------------------------------------------------------------------
def gql(query):
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not token:
        sys.exit("Set GITHUB_TOKEN to a GitHub token before running this script.")
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": "profile-readme-builder"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        payload = json.load(response)
    if payload.get("errors"):
        sys.exit(f"GitHub API error: {payload['errors']}")
    return payload["data"]


def fetch():
    base = gql(
        """{ user(login:"%s"){
          createdAt
          contributionsCollection{
            contributionYears
            contributionCalendar{ totalContributions
              weeks{ contributionDays{ date weekday contributionCount contributionLevel } } } }
          repositories(first:100, ownerAffiliations:OWNER, isFork:false, privacy:PUBLIC){
            totalCount
            nodes{ name primaryLanguage{ name color } } } } }"""
        % LOGIN
    )["user"]
    years = base["contributionsCollection"]["contributionYears"]
    parts = " ".join(
        f'y{y}: contributionsCollection(from:"{y}-01-01T00:00:00Z", to:"{y}-12-31T23:59:59Z")'
        "{ contributionCalendar{ weeks{ contributionDays{ date contributionCount } } } }"
        for y in years
    )
    history = gql('{ user(login:"%s"){ %s } }' % (LOGIN, parts))["user"]
    return {"base": base, "history": history}


def summarise(data):
    base = data["base"]
    calendar = base["contributionsCollection"]["contributionCalendar"]
    days = {}
    for year in data["history"].values():
        for week in year["contributionCalendar"]["weeks"]:
            for day in week["contributionDays"]:
                days[day["date"]] = day["contributionCount"]
    for week in calendar["weeks"]:
        for day in week["contributionDays"]:
            days[day["date"]] = day["contributionCount"]

    longest = run = 0
    previous = None
    for date in sorted(days):
        current = dt.date.fromisoformat(date)
        if days[date] > 0:
            run = run + 1 if previous and (current - previous).days == 1 else 1
            previous = current
            longest = max(longest, run)

    repos = base["repositories"]["nodes"]
    languages = Counter()
    colors = {}
    for repo in repos:
        language = repo["primaryLanguage"]
        if language:
            languages[language["name"]] += 1
            colors[language["name"]] = language["color"] or MUTED
    counted = sum(languages.values()) or 1
    top = [
        {"name": name, "share": 100 * count / counted, "color": colors[name]}
        for name, count in languages.most_common(6)
    ]
    return {
        "total": sum(days.values()),
        "last_year": calendar["totalContributions"],
        "active_days": sum(1 for count in days.values() if count),
        "longest_streak": longest,
        "public_repos": base["repositories"]["totalCount"],
        "since": base["createdAt"][:4],
        "languages": top,
        "weeks": calendar["weeks"],
        "repo_language": {
            repo["name"]: repo["primaryLanguage"] for repo in repos if repo["primaryLanguage"]
        },
    }


# --------------------------------------------------------------------------
# Hero and footer
# --------------------------------------------------------------------------
def wave(baseline, amplitude, period, bottom, total=2400):
    half = period / 2
    path = f"M0 {baseline}Q{num(half / 2)} {baseline - amplitude} {num(half)} {baseline}"
    x = half
    while x < total:
        x += half
        path += f"T{num(x)} {baseline}"
    return path + f"V{bottom}H0Z"


def waves(bottom, layers):
    out = []
    for baseline, amplitude, period, opacity, seconds, reverse in layers:
        start, end = ("-1200 0", "0 0") if reverse else ("0 0", "-1200 0")
        out.append(
            f'<path d="{wave(baseline, amplitude, period, bottom)}" fill="url(#wg)" opacity="{opacity}">'
            f'<animateTransform attributeName="transform" type="translate" from="{start}" to="{end}" '
            f'dur="{seconds}s" repeatCount="indefinite"/></path>'
        )
    return "".join(out)


def banner_defs(width, height, radius):
    return (
        f'<clipPath id="rc"><rect width="{width}" height="{height}" rx="{radius}"/></clipPath>'
        '<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#0a0f1f"/><stop offset=".5" stop-color="#0f1838"/>'
        '<stop offset="1" stop-color="#1d1246"/></linearGradient>'
        '<linearGradient id="wg" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="600" y2="0" spreadMethod="reflect">'
        f'<stop offset="0" stop-color="{A1}"/><stop offset=".5" stop-color="{A2}"/>'
        f'<stop offset="1" stop-color="{A3}"/></linearGradient>'
        '<linearGradient id="ng" gradientUnits="userSpaceOnUse" x1="250" y1="0" x2="950" y2="0" spreadMethod="reflect">'
        f'<stop offset="0" stop-color="{A1}"/><stop offset=".45" stop-color="{A2}"/>'
        f'<stop offset=".8" stop-color="{A3}"/><stop offset="1" stop-color="{HOT}"/>'
        '<animate attributeName="x1" values="250;1650" dur="10s" repeatCount="indefinite"/>'
        '<animate attributeName="x2" values="950;2350" dur="10s" repeatCount="indefinite"/></linearGradient>'
        f'<filter id="blur" filterUnits="userSpaceOnUse" x="-300" y="-300" width="{width + 600}" height="{height + 600}">'
        '<feGaussianBlur stdDeviation="62"/></filter>'
        '<filter id="soft" x="-20%" y="-60%" width="140%" height="220%"><feGaussianBlur stdDeviation="14"/></filter>'
        '<pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse">'
        '<path d="M40 0H0V40" stroke="#fff" stroke-opacity=".055"/></pattern>'
        '<radialGradient id="fade" cx=".5" cy=".42" r=".62"><stop offset="0" stop-color="#fff"/>'
        '<stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
        f'<mask id="gm"><rect width="{width}" height="{height}" fill="url(#fade)"/></mask>'
    )


def stars(rnd, count, width, max_y):
    out = []
    for _ in range(count):
        x, y = rnd.uniform(24, width - 24), rnd.uniform(14, max_y)
        radius = rnd.choice([0.8, 1, 1.2, 1.7])
        out.append(
            f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{radius}" fill="#fff" opacity=".5">'
            f'<animate attributeName="opacity" values=".08;.9;.08" dur="{rnd.uniform(2.2, 5.5):.1f}s" '
            f'begin="-{rnd.uniform(0, 5):.1f}s" repeatCount="indefinite"/></circle>'
        )
    return "".join(out)


def blob(cx, cy, radius, color, opacity, drift, seconds):
    return (
        f'<circle cx="{cx}" cy="{cy}" r="{radius}" fill="{color}" opacity="{opacity}">'
        f'<animateTransform attributeName="transform" type="translate" values="0 0;{drift};0 0" '
        f'dur="{seconds}s" repeatCount="indefinite"/></circle>'
    )


def typing(lines, centre, baseline, size):
    """Typewriter effect. Text width is forced with textLength so the reveal
    and the cursor line up whatever monospace font the viewer has."""
    char = round(size * 0.61, 1)
    type_s, hold_s, delete_s, gap_s = 0.075, 1.8, 0.035, 0.5
    clock = 0.7
    slots = []
    for line in lines:
        start = clock
        typed = start + len(line) * type_s
        held = typed + hold_s
        clock = held + len(line) * delete_s + gap_s
        slots.append((start, held))
    total = clock

    def animate(attribute, points):
        values = ";".join(num(value) for _, value in points)
        times = ";".join(f"{min(moment / total, 1):.5f}" for moment, _ in points)
        return (
            f'<animate attributeName="{attribute}" dur="{total:.2f}s" repeatCount="indefinite" '
            f'calcMode="discrete" values="{values}" keyTimes="{times}"/>'
        )

    defs, body = [], []
    left0 = centre - len(lines[0]) * char / 2
    cursor = [(0, left0 + 4)]
    for index, (line, (start, held)) in enumerate(zip(lines, slots)):
        count = len(line)
        width = count * char
        left = centre - width / 2
        reveal = [(0, 0)]
        if index:
            cursor.append((start - gap_s / 2, left + 4))
        for step in range(1, count + 1):
            moment = start + step * type_s
            reveal.append((moment, step * char))
            cursor.append((moment, left + step * char + 4))
        for step in range(1, count + 1):
            moment = held + step * delete_s
            reveal.append((moment, (count - step) * char))
            cursor.append((moment, left + (count - step) * char + 4))
        # Without animation support the first line stays fully visible.
        fallback = width if index == 0 else 0
        defs.append(
            f'<clipPath id="ty{index}"><rect x="{num(left)}" y="{baseline - size}" width="{num(fallback)}" '
            f'height="{size * 1.5}">{animate("width", reveal)}</rect></clipPath>'
        )
        body.append(
            f'<text x="{num(left)}" y="{baseline}" textLength="{num(width)}" lengthAdjust="spacing" '
            f'clip-path="url(#ty{index})" font-family="{MONO}" font-size="{size}" font-weight="500" '
            f'fill="{SOFT}" xml:space="preserve">{esc(line)}</text>'
        )
    body.append(
        f'<rect x="{num(left0 + len(lines[0]) * char + 4)}" y="{baseline - size * 0.82:.1f}" width="3" '
        f'height="{size:.0f}" rx="1.5" fill="{A1}">{animate("x", cursor)}'
        '<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;.5;.5;1" dur=".9s" '
        'repeatCount="indefinite"/></rect>'
    )
    return "".join(defs), "".join(body)


def hero():
    width, height = 1200, 360
    rnd = random.Random(21)
    type_defs, type_body = typing(TYPED_LINES, 600, 236, 28)
    name = esc(DISPLAY_NAME)
    name_attrs = (
        f'x="600" y="170" text-anchor="middle" font-family="{SANS}" font-size="80" '
        'font-weight="800" letter-spacing=".5" word-spacing="6"'
    )
    body = (
        '<g clip-path="url(#rc)">'
        f'<rect width="{width}" height="{height}" fill="url(#bg)"/>'
        '<g filter="url(#blur)">'
        + blob(170, 50, 180, A1, 0.25, "80 34", 17)
        + blob(1040, 80, 200, A3, 0.25, "-90 26", 21)
        + blob(640, 350, 170, HOT, 0.13, "50 -34", 19)
        + "</g>"
        f'<rect width="{width}" height="{height}" fill="url(#grid)" mask="url(#gm)"/>'
        + stars(rnd, 48, width, 250)
        + f'<g font-family="{MONO}" font-weight="700" font-size="112" fill="#fff" opacity=".05">'
        '<text x="52" y="218">&lt;/&gt;'
        '<animateTransform attributeName="transform" type="translate" values="0 0;0 -10;0 0" dur="7s" repeatCount="indefinite"/></text>'
        '<text x="1148" y="218" text-anchor="end">{ }'
        '<animateTransform attributeName="transform" type="translate" values="0 -10;0 0;0 -10" dur="7s" repeatCount="indefinite"/></text></g>'
        + waves(height, [(304, 24, 600, 0.22, 23, False), (320, 17, 400, 0.32, 17, True), (336, 12, 600, 0.75, 12, False)])
        + f'<text x="600" y="88" text-anchor="middle" font-family="{MONO}" font-size="17" '
        f'letter-spacing="7" fill="#7dd3fc">{esc(GREETING)}</text>'
        f'<text {name_attrs} fill="url(#ng)" filter="url(#soft)" opacity=".55">{name}</text>'
        f'<text {name_attrs} fill="url(#ng)">{name}</text>'
        + type_body
        + "</g>"
        f'<rect x=".5" y=".5" width="{width - 1}" height="{height - 1}" rx="21.5" stroke="#fff" stroke-opacity=".09"/>'
    )
    title = f"{DISPLAY_NAME}: {TYPED_LINES[0]}"
    return svg(width, height, title, body, banner_defs(width, height, 22) + type_defs)


def footer():
    width, height = 1200, 132
    rnd = random.Random(8)
    body = (
        '<g clip-path="url(#rc)">'
        f'<rect width="{width}" height="{height}" fill="url(#bg)"/>'
        '<g filter="url(#blur)">'
        + blob(250, 0, 150, A1, 0.2, "70 16", 18)
        + blob(980, 20, 160, A3, 0.2, "-70 12", 22)
        + "</g>"
        + stars(rnd, 22, width, 70)
        + waves(height, [(98, 16, 600, 0.22, 23, True), (108, 12, 400, 0.32, 17, False), (118, 9, 600, 0.75, 12, True)])
        + f'<text x="600" y="62" text-anchor="middle" font-family="{SANS}" font-size="30" '
        f'font-weight="700" fill="url(#ng)">{esc(FOOTER_TEXT)}</text>'
        "</g>"
        f'<rect x=".5" y=".5" width="{width - 1}" height="{height - 1}" rx="21.5" stroke="#fff" stroke-opacity=".09"/>'
    )
    return svg(width, height, FOOTER_TEXT, body, banner_defs(width, height, 22))


# --------------------------------------------------------------------------
# Headings and buttons
# --------------------------------------------------------------------------
def heading(label):
    width, height = 1200, 64
    text = label.upper()
    spacing = 4.5
    text_width = len(text) * (24 * 0.64 + spacing) - spacing
    left = 600 - text_width / 2 - 34
    right = 600 + text_width / 2 + 34
    defs = (
        f'<linearGradient id="hg" x1="0" x2="1"><stop offset="0" stop-color="{HEAD_1}"/>'
        f'<stop offset="1" stop-color="{HEAD_2}"/></linearGradient>'
        f'<linearGradient id="ll" x1="0" x2="1"><stop offset="0" stop-color="{HEAD_1}" stop-opacity="0"/>'
        f'<stop offset="1" stop-color="{HEAD_1}"/></linearGradient>'
        f'<linearGradient id="lr" x1="0" x2="1"><stop offset="0" stop-color="{HEAD_2}"/>'
        f'<stop offset="1" stop-color="{HEAD_2}" stop-opacity="0"/></linearGradient>'
    )
    body = (
        f'<rect x="{num(left - 300)}" y="31" width="300" height="2" rx="1" fill="url(#ll)"/>'
        f'<rect x="{num(right)}" y="31" width="300" height="2" rx="1" fill="url(#lr)"/>'
        f'<rect x="{num(left - 5)}" y="27" width="10" height="10" rx="2" transform="rotate(45 {num(left)} 32)" fill="{HEAD_1}"/>'
        f'<rect x="{num(right - 5)}" y="27" width="10" height="10" rx="2" transform="rotate(45 {num(right)} 32)" fill="{HEAD_2}"/>'
        f'<text x="600" y="41" text-anchor="middle" textLength="{num(text_width)}" lengthAdjust="spacing" '
        f'font-family="{SANS}" font-size="24" font-weight="700" fill="url(#hg)">{esc(text)}</text>'
    )
    return svg(width, height, label, body, defs)


def button(label, icon_name):
    width, height = 224, 52
    text_width = round(len(label) * 8.3)
    start = (width - (20 + 11 + text_width)) / 2
    defs = (
        f'<clipPath id="pill"><rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="25"/></clipPath>'
        '<linearGradient id="shine" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
        '<stop offset=".5" stop-color="#fff" stop-opacity=".16"/>'
        '<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
    )
    body = (
        f'<rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="25" fill="{BG}" '
        'stroke="url(#acc)" stroke-width="1.6"/>'
        '<g clip-path="url(#pill)"><rect x="-90" y="0" width="70" height="52" fill="url(#shine)" transform="skewX(-20)">'
        '<animate attributeName="x" values="-90;-90;300" keyTimes="0;.55;1" dur="4.5s" repeatCount="indefinite"/></rect></g>'
        + icon(icon_name, num(start), 16, 20)
        + f'<text x="{num(start + 31)}" y="31.5" textLength="{text_width}" lengthAdjust="spacing" '
        f'font-family="{SANS}" font-size="16" font-weight="600" fill="{TEXT}">{esc(label)}</text>'
    )
    return svg(width, height, label, body, defs)


# --------------------------------------------------------------------------
# Data cards
# --------------------------------------------------------------------------
def stats_card(stats):
    width, height = 440, 200
    defs, frame = card(width, height)
    rows = [
        ("calendar", "Last 12 months", f"{stats['last_year']:,}"),
        ("pulse", "Active days", f"{stats['active_days']:,}"),
        ("flame", "Longest streak", f"{stats['longest_streak']} days"),
        ("repo", "Public repositories", f"{stats['public_repos']:,}"),
        ("clock", "On GitHub since", stats["since"]),
    ]
    body = [frame, '<text class="t" x="26" y="40">GitHub Activity</text>']
    for index, (icon_name, label, value) in enumerate(rows):
        y = 73 + index * 26
        body.append(
            f'<g class="f" style="animation-delay:{0.15 + index * 0.12:.2f}s">'
            + icon(icon_name, 26, y - 12.5)
            + f'<text class="l" x="52" y="{y}">{esc(label)}</text>'
            f'<text class="v" x="264" y="{y}" text-anchor="end">{esc(value)}</text></g>'
        )
    radius = 50
    circumference = 2 * math.pi * radius
    cx, cy = 350, 112
    body.append(
        f'<circle cx="{cx}" cy="{cy}" r="{radius}" stroke="{TRACK}" stroke-width="9"/>'
        f'<circle class="ring" cx="{cx}" cy="{cy}" r="{radius}" stroke="url(#acc)" stroke-width="9" '
        f'stroke-linecap="round" stroke-dasharray="{circumference:.1f}" transform="rotate(-90 {cx} {cy})"/>'
        f'<g class="f" style="animation-delay:.5s"><text x="{cx}" y="{cy + 3}" text-anchor="middle" '
        f'font-family="{SANS}" font-size="25" font-weight="800" fill="{TEXT}">{stats["total"]:,}</text>'
        f'<text class="m" x="{cx}" y="{cy + 22}" text-anchor="middle" style="font-size:10.5px">contributions</text></g>'
    )
    css = CARD_CSS + (
        ".ring{animation:ring 1.6s .2s cubic-bezier(.3,.7,.2,1) both}"
        f"@keyframes ring{{from{{stroke-dashoffset:{circumference:.1f}}}}}"
    )
    return svg(width, height, "GitHub activity summary", "".join(body), defs, css)


def languages_card(stats):
    width, height = 440, 200
    defs, frame = card(width, height)
    bar_x, bar_y, bar_w, bar_h = 26, 62, 388, 12
    defs += (
        f'<clipPath id="bar"><rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="6">'
        f'<animate attributeName="width" from="0" to="{bar_w}" dur="1.1s" fill="freeze"/></rect></clipPath>'
    )
    body = [
        frame,
        '<text class="t" x="26" y="40">Top Languages</text>',
        f'<text class="m" x="{width - 26}" y="40" text-anchor="end">by repository</text>',
        f'<rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="6" fill="{TRACK}"/>',
        '<g clip-path="url(#bar)">',
    ]
    x = bar_x
    total_share = sum(language["share"] for language in stats["languages"]) or 1
    for language in stats["languages"]:
        segment = bar_w * language["share"] / total_share
        body.append(
            f'<rect x="{num(x)}" y="{bar_y}" width="{num(segment + 0.5)}" height="{bar_h}" fill="{language["color"]}"/>'
        )
        x += segment
    body.append("</g>")
    for index, language in enumerate(stats["languages"]):
        column, row = index % 2, index // 2
        lx, ly = 26 + column * 204, 108 + row * 31
        body.append(
            f'<g class="f" style="animation-delay:{0.2 + index * 0.1:.2f}s">'
            f'<circle cx="{lx + 6}" cy="{ly - 4.5}" r="5.5" fill="{language["color"]}"/>'
            f'<text class="l" x="{lx + 20}" y="{ly}">{esc(language["name"])}</text>'
            f'<text class="v" x="{lx + 184}" y="{ly}" text-anchor="end">{language["share"]:.1f}%</text></g>'
        )
    return svg(width, height, "Most used languages", "".join(body), defs, CARD_CSS)


LEVELS = {
    "NONE": 0,
    "FIRST_QUARTILE": 1,
    "SECOND_QUARTILE": 2,
    "THIRD_QUARTILE": 3,
    "FOURTH_QUARTILE": 4,
}


def snake_route(grid, columns):
    """Greedy walk that eats every active cell, then loops back to the start
    along the row below the grid so the animation repeats seamlessly. Cells
    grow back as the snake passes under their column on the way home."""
    start = (-1, 3)
    position = start
    route = [position]
    eaten = {}
    remaining = {cell for cell, level in grid.items() if level}
    while remaining:
        target = min(
            remaining,
            key=lambda cell: (abs(cell[0] - position[0]) + abs(cell[1] - position[1]), cell),
        )
        while position != target:
            column, row = position
            if column != target[0]:
                column += 1 if target[0] > column else -1
            else:
                row += 1 if target[1] > row else -1
            position = (column, row)
            route.append(position)
            if position in remaining:
                remaining.discard(position)
                eaten[position] = len(route) - 1
    homeward = len(route) - 1
    while position[1] < 7:
        position = (position[0], position[1] + 1)
        route.append(position)
    passed = {position[0]: len(route) - 1}
    while position[0] > -1:
        position = (position[0] - 1, position[1])
        route.append(position)
        passed[position[0]] = len(route) - 1
    while position[1] > start[1]:
        position = (position[0], position[1] - 1)
        route.append(position)
    regrow = {cell: passed.get(cell[0], homeward) for cell in eaten}
    return route, eaten, regrow


def snake_card(stats):
    cell, pitch = 12, 16
    weeks = stats["weeks"]
    columns = len(weeks)
    x0, y0 = 30, 78
    width = x0 * 2 + columns * pitch - (pitch - cell)
    height = y0 + 8 * pitch + 14
    defs, frame = card(width, height)

    grid = {(c, r): 0 for c in range(columns) for r in range(7)}
    for column, week in enumerate(weeks):
        for day in week["contributionDays"]:
            grid[(column, day["weekday"])] = LEVELS.get(day["contributionLevel"], 0)

    route, eaten, regrow = snake_route(grid, columns)
    steps = len(route) - 1
    step_s = 0.11
    loop_s = max(steps * step_s, 1)

    body = [
        frame,
        '<text class="t" x="30" y="40">Contribution Graph</text>',
        f'<text class="m" x="{width - 30}" y="40" text-anchor="end">'
        f'{stats["last_year"]:,} contributions in the last year</text>',
    ]
    month, last_label = None, -9
    for column, week in enumerate(weeks):
        first = dt.date.fromisoformat(week["contributionDays"][0]["date"])
        if first.month != month:
            if month is not None and column - last_label >= 3:
                body.append(
                    f'<text class="m" x="{x0 + column * pitch}" y="66" style="font-size:10.5px">{first.strftime("%b")}</text>'
                )
                last_label = column
            month = first.month

    for (column, row), level in sorted(grid.items()):
        x, y = x0 + column * pitch, y0 + row * pitch
        rect = f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="3" fill="{LEVEL_FILL[level]}"'
        if (column, row) in eaten and steps:
            gone = eaten[(column, row)] / steps
            back = regrow[(column, row)] / steps
            fill = LEVEL_FILL[level]
            body.append(
                rect + f'><animate attributeName="fill" dur="{loop_s:.2f}s" repeatCount="indefinite" '
                f'calcMode="discrete" values="{fill};{LEVEL_FILL[0]};{fill}" keyTimes="0;{gone:.4f};{back:.4f}"/></rect>'
            )
        else:
            body.append(rect + "/>")

    # Relative path so each segment rests on the start cell before it moves.
    path, run_axis, run_length = "M0 0", None, 0
    for (c0, r0), (c1, r1) in zip(route, route[1:]):
        axis, delta = ("h", (c1 - c0) * pitch) if c1 != c0 else ("v", (r1 - r0) * pitch)
        if axis == run_axis and (delta > 0) == (run_length > 0):
            run_length += delta
        else:
            if run_axis:
                path += f"{run_axis}{run_length}"
            run_axis, run_length = axis, delta
    if run_axis:
        path += f"{run_axis}{run_length}"

    sx = x0 + route[0][0] * pitch + cell / 2
    sy = y0 + route[0][1] * pitch + cell / 2
    sizes = [14, 13, 12, 11, 10]
    for index in reversed(range(len(sizes))):
        size = sizes[index]
        body.append(
            f'<rect x="{num(sx - size / 2)}" y="{num(sy - size / 2)}" width="{size}" height="{size}" '
            f'rx="{num(size * 0.32)}" fill="{SNAKE_FILL[index]}">'
            f'<animateMotion dur="{loop_s:.2f}s" begin="{index * step_s:.2f}s" repeatCount="indefinite" '
            f'calcMode="paced" path="{path}"/></rect>'
        )
    return svg(width, height, "Contribution graph with a snake eating the active days", "".join(body), defs, CARD_CSS)


def wrap(text, limit, max_lines):
    lines, current = [], ""
    for word in text.split():
        candidate = f"{current} {word}".strip()
        if len(candidate) <= limit:
            current = candidate
        else:
            lines.append(current)
            current = word
    lines.append(current)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = lines[-1][: limit - 1].rstrip(" ,.;:") + "…"
    return lines


def project_card(project, language):
    width, height = 440, 158
    defs, frame = card(width, height)
    body = [
        frame,
        icon("repo", 22, 21, 18),
        f'<text class="t" x="50" y="36" style="font-size:16.5px">{esc(project["title"])}</text>',
        f'<path d="M{width - 38} 34l11-11m-8 0h8v8" stroke="{MUTED}" stroke-width="1.6" '
        'stroke-linecap="round" stroke-linejoin="round"/>',
    ]
    for index, line in enumerate(wrap(project["blurb"], 58, 3)):
        body.append(
            f'<text x="22" y="{66 + index * 19}" font-family="{SANS}" font-size="13" fill="#9aa4af">{esc(line)}</text>'
        )
    if language:
        body.append(
            f'<circle cx="28" cy="131" r="5.5" fill="{language.get("color") or MUTED}"/>'
            f'<text class="l" x="41" y="135.5" style="font-size:12.5px">{esc(language["name"])}</text>'
        )
    right = width - 22
    for tag in reversed(project.get("tags", [])):
        text_width = round(len(tag) * 6.5, 1)
        chip = text_width + 18
        right -= chip
        body.append(
            f'<rect x="{num(right)}" y="120" width="{num(chip)}" height="22" rx="11" fill="{A2}" fill-opacity=".12" '
            f'stroke="{A2}" stroke-opacity=".4"/>'
            f'<text x="{num(right + 9)}" y="135" textLength="{num(text_width)}" lengthAdjust="spacing" '
            f'font-family="{MONO}" font-size="10.5" fill="#a5b4fc">{esc(tag)}</text>'
        )
        right -= 6
    return svg(width, height, f'{project["title"]}: {project["blurb"]}', "".join(body), defs, CARD_CSS)


def chips(tags, x, y):
    out = []
    for tag in tags:
        text_width = round(len(tag) * 6.5, 1)
        chip = text_width + 18
        out.append(
            f'<rect x="{num(x)}" y="{y}" width="{num(chip)}" height="22" rx="11" fill="{A2}" fill-opacity=".12" '
            f'stroke="{A2}" stroke-opacity=".4"/>'
            f'<text x="{num(x + 9)}" y="{y + 15}" textLength="{num(text_width)}" lengthAdjust="spacing" '
            f'font-family="{MONO}" font-size="10.5" fill="#a5b4fc">{esc(tag)}</text>'
        )
        x += chip + 6
    return "".join(out)


def flagship_card(project):
    width, height = 440, 292
    defs, frame = card(width, height)
    status = project["status"].upper()
    status_width = round(len(status) * 6.6, 1)
    pill = status_width + 30
    pill_x = width - 22 - pill
    body = [
        frame,
        icon(project["icon"], 22, 20, 20),
        f'<text class="t" x="52" y="36" style="font-size:18px">{esc(project["title"])}</text>',
        f'<rect x="{num(pill_x)}" y="20" width="{num(pill)}" height="22" rx="11" fill="#34d399" fill-opacity=".1" '
        'stroke="#34d399" stroke-opacity=".45"/>',
        f'<circle cx="{num(pill_x + 12)}" cy="31" r="3.2" fill="#34d399">'
        '<animate attributeName="opacity" values="1;.35;1" dur="2.4s" repeatCount="indefinite"/></circle>',
        f'<text x="{num(pill_x + 21)}" y="35" textLength="{num(status_width)}" lengthAdjust="spacing" '
        f'font-family="{MONO}" font-size="10.5" font-weight="600" fill="#6ee7b7">{esc(status)}</text>',
        f'<text x="22" y="62" font-family="{SANS}" font-size="12.5" font-weight="600" fill="#a5b4fc">'
        f'{esc(project["subtitle"])}</text>',
    ]
    for index, line in enumerate(wrap(project["blurb"], 60, 3)):
        body.append(
            f'<text x="22" y="{88 + index * 19}" font-family="{SANS}" font-size="13" fill="#9aa4af">{esc(line)}</text>'
        )
    body.append(f'<path d="M22 138.5H{width - 22}" stroke="{LINE}"/>')
    for index, line in enumerate(project["highlights"]):
        y = 162 + index * 23
        body.append(
            f'<g class="f" style="animation-delay:{0.15 + index * 0.12:.2f}s">'
            + icon("check", 22, y - 12, 15, "#34d399")
            + f'<text class="l" x="44" y="{y}" style="font-size:13px">{esc(line)}</text></g>'
        )
    body.append(chips(project["tags"], 22, 252))
    body.append(
        f'<path d="M{width - 36} 270l10-10m-7 0h7v7" stroke="{MUTED}" stroke-width="1.6" '
        'stroke-linecap="round" stroke-linejoin="round"/>'
    )
    title = f'{project["title"]}: {project["subtitle"]}. {project["blurb"]}'
    return svg(width, height, title, "".join(body), defs, CARD_CSS)


# --------------------------------------------------------------------------
def main():
    cache = os.environ.get("PROFILE_DATA_CACHE")
    if cache and Path(cache).exists():
        data = json.loads(Path(cache).read_text())
    else:
        data = fetch()
        if cache:
            Path(cache).write_text(json.dumps(data))
    stats = summarise(data)

    files = {
        "hero.svg": hero(),
        "footer.svg": footer(),
        "stats.svg": stats_card(stats),
        "languages.svg": languages_card(stats),
        "snake.svg": snake_card(stats),
    }
    for name, label in HEADINGS.items():
        files[f"heading-{name}.svg"] = heading(label)
    for name, label, icon_name in BUTTONS:
        files[f"button-{name}.svg"] = button(label, icon_name)
    for project in FLAGSHIPS:
        files[f"flagship-{project['slug']}.svg"] = flagship_card(project)
    for project in PROJECTS:
        language = stats["repo_language"].get(project["repo"])
        files[f"project-{project['repo'].lower()}.svg"] = project_card(project, language)

    ASSETS.mkdir(exist_ok=True)
    changed = 0
    for name, content in files.items():
        target = ASSETS / name
        if not target.exists() or target.read_text() != content:
            target.write_text(content)
            changed += 1
    # Remove cards and buttons that are no longer configured, so a refresh can
    # never bring back an old project or link.
    removed = 0
    for stale in ASSETS.glob("*.svg"):
        if stale.name not in files:
            stale.unlink()
            removed += 1
    summary = {key: stats[key] for key in ("total", "last_year", "active_days", "longest_streak", "public_repos", "since")}
    print(f"{len(files)} assets built, {changed} changed, {removed} removed. {summary}")


if __name__ == "__main__":
    main()
