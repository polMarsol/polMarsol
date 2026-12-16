#!/usr/bin/env python3
"""Builds the animated SVG sections of the GitHub profile README.

Run locally:   python scripts/build.py
In Actions:    the workflow passes GH_TOKEN so the activity grid uses real data.
Edit the CONTENT block below to change any text.
"""
import json
import os
import re
import random
import urllib.request
from datetime import date, datetime, timedelta
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
USER = "polMarsol"

# ----------------------------------------------------------------------------
# CONTENT
# ----------------------------------------------------------------------------
NAME = "POL MARSOL"
HEADLINE = "Machine Learning Engineer — Deep Learning for Healthcare"
SUBLINES = [
    "Explainable clinical diagnosis · neural anomaly detection · NLP for early dyslexia screening",
    "MSc Artificial Intelligence (UPC · UB · URV) · BSc Computer Engineering, top of cohort (UdL)",
]
PROMPT = "open polmarsol.me"

ABOUT = (
    "Computer Engineer from the Universitat de Lleida, currently studying the Master in "
    "Artificial Intelligence (UPC · UB · URV). I build machine learning systems for "
    "real-world settings — clinical diagnosis and industrial quality control — together "
    "with the APIs, dashboards and mobile apps that put them in front of users."
)

# (hash, title, body, date) — newest first
COMMITS = [
    ("a3f9c21", "Started the MSc in Artificial Intelligence · UPC · UB · URV", None, "2026 – present"),
    ("7d41e08", "Graduated in Computer Engineering · UdL", "Final average 8.47/10 · bachelor's thesis NECODYS graded 10/10", "2022 – 2026"),
    ("5c2b9a4", "Software Developer – AI & ML @ ENGISOFT Cloud Services",
     "ML models for medical diagnosis and industrial anomaly detection; clinical dashboard with a Flask backend and REST APIs for real-time inference", "Oct 2025 – Jun 2026"),
    ("1e8f3d7", "Full Stack Developer (internship) @ bonÀrea",
     "Lottery management module for the corporate intranet (HTML frontend, Java backend)", "Jul – Aug 2024"),
    ("0b6a2f9", "Started Computer Engineering @ Universitat de Lleida", None, "2022"),
]

STACK = [
    ("languages", ["Python", "Java", "Kotlin", "Dart", "C", "JavaScript", "TypeScript", "PHP", "Bash"]),
    ("ai / ml", ["scikit-learn", "TensorFlow / Keras", "XGBoost", "LightGBM", "CatBoost", "SHAP", "Optuna", "OpenCV", "NLP"]),
    ("mobile", ["Android · Jetpack Compose", "Flutter", "TFLite"]),
    ("backend", ["FastAPI", "Flask", "Spring", "REST APIs", "Next.js", "React"]),
    ("data", ["PostgreSQL", "Firebase", "Supabase", "SQLite"]),
    ("infra", ["AWS", "Docker", "Git", "GitHub Actions"]),
    ("spoken", ["Catalan · native", "Spanish · native", "English · B2"]),
]

# (name, tag, description, stack)
PROJECTS = [
    ("PatoInspector", "industry · private",
     "Real-time, cold-start anomaly detection for industrial quality control. PatchCore on a pretrained WideResNet50, trained on only 10 defect-free images.",
     "Python · PatchCore · WideResNet50 · Computer Vision"),
    ("Pleural Disease ML Diagnosis", "industry · private",
     "Multiclass classifier for four pleural conditions from clinical tabular data, with SHAP explainability.",
     "Python · XGBoost · LightGBM · CatBoost · SHAP · Optuna"),
    ("Tissue Anomaly Detection", "industry · private",
     "Unsupervised convolutional U-Net autoencoder that locates fabric defects from reconstruction-error heat maps.",
     "Python · Keras · U-Net · OpenCV"),
    ("NECODYS", "research",
     "Clinical mobile app for early dyslexia risk detection in children aged 3–6 through oral discourse analysis. Bachelor's thesis, developed with the IRB research group (UdL).",
     "Flutter · FastAPI · Python · NLP · PostgreSQL · Firebase"),
    ("NeuroSport", "personal",
     "Injury-risk and overtraining prediction for endurance athletes, offline-first, with personalised recommendations.",
     "Kotlin · Jetpack Compose · FastAPI · LSTM · TFLite"),
    ("FLL Scoreboard", "personal",
     "Gamified leaderboard for FIRST LEGO League teams, integrated with GitHub, with score charts and a virtual betting system.",
     "Python · JavaScript · GitHub API · GitHub Actions"),
]

# ----------------------------------------------------------------------------
# THEME — blues taken from the profile picture
# ----------------------------------------------------------------------------
THEMES = {
    "dark": dict(
        levels=["#161b22", "#0c2d6b", "#1158c7", "#388bfd", "#a5d6ff"],
        text="#e6edf3", muted="#7d8590", border="#30363d", panel="#0d1117",
        accent="#58a6ff", accent2="#a5d6ff",
    ),
    "light": dict(
        levels=["#ebeef2", "#b6e3ff", "#54aeff", "#0969da", "#0a3069"],
        text="#1f2328", muted="#656d76", border="#d0d7de", panel="#f6f8fa",
        accent="#0969da", accent2="#0a3069",
    ),
}

W = 880
PAD = 24
FONT = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', 'DejaVu Sans Mono', monospace"
CW = 0.6  # monospace advance width, in em


def tw(s, size):
    return len(s) * size * CW


def wrap(text, width_chars):
    lines, cur = [], ""
    for word in text.split():
        if cur and len(cur) + 1 + len(word) > width_chars:
            lines.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}" if cur else word
    if cur:
        lines.append(cur)
    return lines


def svg(height, body, t, title):
    lv = t["levels"]
    css = f"""
  text {{ font-family: {FONT}; }}
  .tx {{ fill: {t['text']}; }} .mu {{ fill: {t['muted']}; }} .ac {{ fill: {t['accent']}; }}
  .f {{ animation: fade .5s ease-out both; }}
  .r {{ animation: rise .55s cubic-bezier(.2,.7,.2,1) both; }}
  .c {{ animation: lit .45s ease-out both; }}
  .k {{ animation: blink 1.1s steps(1) infinite; }}
  @keyframes fade {{ from {{ opacity: 0; }} }}
  @keyframes rise {{ from {{ opacity: 0; transform: translateY(8px); }} }}
  @keyframes lit  {{ from {{ fill: {lv[0]}; opacity: .35; }} }}
  @keyframes blink {{ 50% {{ opacity: 0; }} }}
  @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
"""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{height}" '
        f'viewBox="0 0 {W} {height}" role="img" aria-label="{escape(title)}">\n'
        f"<title>{escape(title)}</title>\n<style>{css}</style>\n{body}\n</svg>\n"
    )


def d(sec):
    return f'style="animation-delay:{sec:.2f}s"'


def section_head(t, y, label, cmd, delay=0.0):
    x = PAD
    out = [
        f'<g class="f" {d(delay)}>',
        f'<rect x="{x}" y="{y-9}" width="9" height="9" rx="1.5" fill="{t["accent"]}"/>',
        f'<text x="{x+18}" y="{y}" font-size="15" font-weight="700" class="tx">{escape(label)}</text>',
        f'<text x="{x+18+tw(label,15)+14}" y="{y}" font-size="13" class="mu">$ {escape(cmd)}</text>',
        f'<line x1="{x}" y1="{y+14}" x2="{W-PAD}" y2="{y+14}" stroke="{t["border"]}" stroke-width="1"/>',
        "</g>",
    ]
    return "\n".join(out)


# ----------------------------------------------------------------------------
# HEADER — pixel avatar + name drawn in contribution squares
# ----------------------------------------------------------------------------
GLYPHS = {
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    " ": ["000", "000", "000", "000", "000", "000", "000"],
}


def avatar_levels(n=36):
    """Pixelates assets/avatar.png into an n x n grid of 0-4 levels inside a circle."""
    from PIL import Image

    im = Image.open(OUT / "avatar.png").convert("RGB")
    w, h = im.size
    cx, cy, r = w * 0.5, h * 0.497, min(w, h) * 0.425
    box = (int(cx - r), int(cy - r), int(cx + r), int(cy + r))
    small = im.crop(box).resize((n, n), Image.BOX)
    grid = []
    for j in range(n):
        row = []
        for i in range(n):
            dx, dy = i + 0.5 - n / 2, j + 0.5 - n / 2
            if dx * dx + dy * dy > (n / 2) ** 2:
                row.append(None)
                continue
            rr, gg, bb = (v / 255 for v in small.getpixel((i, j)))
            lum = 0.3 * rr + 0.59 * gg + 0.11 * bb
            if lum > 0.62:
                lv = 4
            elif bb > 0.5:
                lv = 3
            elif bb > 0.35 or lum > 0.35:
                lv = 2
            elif lum > 0.2:
                lv = 1
            else:
                lv = 0
            row.append(lv)
        grid.append(row)
    return grid


def build_header(t):
    rnd = random.Random(7)
    lv = t["levels"]
    parts = []

    # small window caption
    parts.append(f'<text x="{PAD}" y="18" font-size="11" class="mu f">~/{USER}/README.md</text>')

    # avatar geometry
    n, pitch, size = 36, 6, 5
    ax = PAD
    # name grid: one 7-row band per line, drawn like a contribution graph
    lines = NAME.split()
    bands = []
    for word in lines:
        cols = []
        for k, ch in enumerate(word):
            g = GLYPHS[ch]
            for c in range(len(g[0])):
                cols.append([g[r][c] == "1" for r in range(7)])
            if k < len(word) - 1:
                cols.append([False] * 7)
        bands.append(cols)
    gx = ax + n * pitch + 34
    pitch2 = 13.2
    ncols = int((W - PAD - gx) / pitch2)
    padc, padr = 2, 1
    nrows = padr * 2 + 7 * len(bands) + (len(bands) - 1)
    s2 = pitch2 * 0.82
    gy = 34
    ay = gy + (nrows * pitch2 - n * pitch) / 2
    lit = {}
    for b, cols in enumerate(bands):
        r0 = padr + b * 8
        for ci, col in enumerate(cols):
            for ri in range(7):
                if col[ri]:
                    lit[(padc + ci, r0 + ri)] = ci
    for c in range(ncols):
        for r in range(nrows):
            if (c, r) in lit:
                level = 4
                delay = 0.9 + c * 0.04 + (r // 8) * 0.5 + (r % 8) * 0.01
            else:
                level = rnd.choices([0, 1], weights=[87, 13])[0]
                delay = 0.1 + rnd.random() * 0.7
            parts.append(
                f'<rect class="c" {d(delay)} x="{gx+c*pitch2:.1f}" y="{gy+r*pitch2:.1f}" width="{s2:.1f}" height="{s2:.1f}" rx="2" fill="{lv[level]}"/>'
            )
    # avatar is drawn after the grid size is known
    for j, row in enumerate(avatar_levels(n)):
        for i, level in enumerate(row):
            if level is None:
                continue
            delay = 0.15 + rnd.random() * 1.1
            parts.append(
                f'<rect class="c" {d(delay)} x="{ax+i*pitch}" y="{ay+j*pitch:.1f}" width="{size}" height="{size}" rx="1" fill="{lv[level]}"/>'
            )

    # text block
    ty = gy + nrows * pitch2 + 42
    tx0 = PAD
    parts.append(f'<line class="f" {d(2.4)} x1="{PAD}" y1="{ty-24:.0f}" x2="{W-PAD}" y2="{ty-24:.0f}" stroke="{t["border"]}"/>')
    parts.append(f'<text class="tx r" {d(2.6)} x="{tx0}" y="{ty:.0f}" font-size="18" font-weight="700">{escape(HEADLINE)}</text>')
    for k, line in enumerate(SUBLINES):
        parts.append(f'<text class="mu r" {d(2.8+k*0.15)} x="{tx0}" y="{ty+26+k*21:.0f}" font-size="13">{escape(line)}</text>')
    py = ty + 26 + (len(SUBLINES) - 1) * 21
    parts.append(f'<text class="r" {d(3.2)} x="{W-PAD-tw("$ "+PROMPT+"  ",13)-8:.0f}" y="{ty:.0f}" font-size="13"><tspan class="ac">$</tspan><tspan class="tx" dx="{13*CW:.1f}">{escape(PROMPT)}</tspan></text>')
    cx = W - PAD - 8
    parts.append(f'<rect class="k" x="{cx:.0f}" y="{ty-11:.0f}" width="8" height="14" fill="{t["accent"]}"/>')

    height = int(py + 22)
    return svg(height, "\n".join(parts), t, "Pol Marsol Torras — Machine Learning Engineer, Deep Learning for Healthcare")


# ----------------------------------------------------------------------------
# ABOUT — git log timeline
# ----------------------------------------------------------------------------
def build_about(t):
    parts = [section_head(t, 28, "about", "git log --oneline")]
    y = 70
    for k, line in enumerate(wrap(ABOUT, 104)):
        parts.append(f'<text class="mu r" {d(0.2+k*0.08)} x="{PAD}" y="{y}" font-size="13">{escape(line)}</text>')
        y += 20
    y += 22
    lx = PAD + 6
    first_y = y - 5
    rows = []
    delay = 0.6
    for k, (h, title, body, when) in enumerate(COMMITS):
        g = [f'<g class="r" {d(delay)}>']
        g.append(f'<circle cx="{lx}" cy="{y-5}" r="{5 if k == 0 else 4}" fill="{t["accent"] if k == 0 else t["levels"][3]}" stroke="{t["panel"] if False else "none"}"/>')
        x = PAD + 26
        g.append(f'<text x="{x}" y="{y}" font-size="13" class="ac">{h}</text>')
        x += tw(h + " ", 13)
        if k == 0:
            head = "(HEAD -> main)"
            g.append(f'<text x="{x}" y="{y}" font-size="13" font-weight="700" fill="{t["accent2"]}">{escape(head)}</text>')
            x += tw(head + " ", 13)
        g.append(f'<text x="{x}" y="{y}" font-size="13" class="tx">{escape(title)}</text>')
        g.append(f'<text x="{W-PAD}" y="{y}" font-size="12" class="mu" text-anchor="end">{escape(when)}</text>')
        y += 22
        if body:
            for line in wrap(body, 92):
                g.append(f'<text x="{PAD+26+tw("1234567 ",13)}" y="{y-2}" font-size="12" class="mu">{escape(line)}</text>')
                y += 18
            y += 4
        g.append("</g>")
        rows.append("\n".join(g))
        delay += 0.25
        last_y = y - 22
    parts.append(f'<line class="f" {d(0.5)} x1="{lx}" y1="{first_y}" x2="{lx}" y2="{y-27}" stroke="{t["border"]}" stroke-width="2"/>')
    parts.extend(rows)
    return svg(y + 4, "\n".join(parts), t, "About Pol Marsol Torras")


# ----------------------------------------------------------------------------
# STACK — chips by category
# ----------------------------------------------------------------------------
def build_stack(t):
    parts = [section_head(t, 28, "stack", "ls ~/stack")]
    y = 66
    label_w = 120
    delay = 0.2
    for k, (label, items) in enumerate(STACK):
        parts.append(f'<text class="mu f" {d(delay)} x="{PAD}" y="{y+16}" font-size="11" letter-spacing="1">{escape(label.upper())}</text>')
        x = PAD + label_w
        for item in items:
            cw = tw(item, 12) + 34
            if x + cw > W - PAD:
                x = PAD + label_w
                y += 32
            lvl = t["levels"][3] if k % 2 == 0 else t["levels"][2]
            parts.append(
                f'<g class="r" {d(delay)}>'
                f'<rect x="{x}" y="{y}" width="{cw:.0f}" height="24" rx="5" fill="{t["panel"]}" stroke="{t["border"]}"/>'
                f'<rect x="{x+10}" y="{y+9}" width="6" height="6" rx="1" fill="{lvl}"/>'
                f'<text x="{x+24}" y="{y+16.5}" font-size="12" class="tx">{escape(item)}</text></g>'
            )
            x += cw + 8
            delay += 0.04
        y += 38
    return svg(y + 2, "\n".join(parts), t, "Tech stack")


# ----------------------------------------------------------------------------
# ACTIVITY — contribution heatmap (real data in GitHub Actions)
# ----------------------------------------------------------------------------
LEVEL_MAP = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}


def fetch_calendar():
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not token:
        return None
    q = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{
      totalContributions weeks{contributionDays{date contributionCount contributionLevel}}}}}}"""
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": q, "variables": {"u": USER}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            data = json.load(r)
        cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    except Exception as e:  # keep the build alive; draw the empty grid instead
        print("activity: could not fetch calendar:", e)
        return None
    days = [dd for w in cal["weeks"] for dd in w["contributionDays"]]
    return cal["totalContributions"], days


def streaks(days):
    longest = cur = 0
    for dd in days:
        cur = cur + 1 if dd["contributionCount"] > 0 else 0
        longest = max(longest, cur)
    current = 0
    for k, dd in enumerate(reversed(days)):
        if dd["contributionCount"] > 0:
            current += 1
        elif k == 0:
            continue  # today may still be empty
        else:
            break
    return current, longest


def build_activity(t, cal):
    lv = t["levels"]
    parts = [section_head(t, 28, "activity", "git log --since='1 year ago'")]
    if cal:
        total, days = cal
    else:
        total, today = None, date.today()
        start = today - timedelta(days=364 + (today.weekday() + 1) % 7)
        days = [{"date": (start + timedelta(days=i)).isoformat(), "contributionCount": 0, "contributionLevel": "NONE"}
                for i in range((today - start).days + 1)]
    first = datetime.fromisoformat(days[0]["date"]).date()
    offset = (first.weekday() + 1) % 7  # GitHub weeks start on Sunday
    pitch, size = 11.6, 9.6
    gx, gy = PAD + 30, 84
    last_month = None
    for idx, dd in enumerate(days):
        pos = idx + offset
        col, row = pos // 7, pos % 7
        level = LEVEL_MAP.get(dd["contributionLevel"], 0)
        dt = datetime.fromisoformat(dd["date"]).date()
        if row == 0 or idx == 0:
            if dt.month != last_month and dt.day <= 7 and col < 52:
                parts.append(f'<text class="mu f" x="{gx+col*pitch:.1f}" y="{gy-8}" font-size="10">{dt.strftime("%b")}</text>')
            last_month = dt.month if dt.day <= 7 else last_month
        parts.append(
            f'<rect class="c" {d(0.2+col*0.03+row*0.01)} x="{gx+col*pitch:.1f}" y="{gy+row*pitch:.1f}" width="{size}" height="{size}" rx="2" fill="{lv[level]}"/>'
        )
    for r, lab in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        parts.append(f'<text class="mu f" x="{PAD}" y="{gy+r*pitch+8:.1f}" font-size="10">{lab}</text>')

    # stats panel
    px = gx + 54 * pitch + 6
    if cal:
        cur, longest = streaks(days)
        stats = [(f"{total:,}", "contributions this year"), (str(cur), "day current streak"), (str(longest), "day longest streak")]
    else:
        stats = [("—", "contributions this year"), ("—", "day current streak"), ("—", "day longest streak")]
    for k, (num, lab) in enumerate(stats):
        yy = gy + 10 + k * 30
        parts.append(
            f'<g class="r" {d(1.6+k*0.15)}><text x="{px}" y="{yy}" font-size="15" font-weight="700" class="tx">{num}</text>'
            f'<text x="{px}" y="{yy+14}" font-size="10" class="mu">{lab}</text></g>'
        )
    ly = gy + 7 * pitch + 22
    parts.append(f'<text class="mu f" x="{gx}" y="{ly}" font-size="10">less</text>')
    for k in range(5):
        parts.append(f'<rect class="c" {d(1.8+k*0.08)} x="{gx+32+k*13}" y="{ly-9}" width="10" height="10" rx="2" fill="{lv[k]}"/>')
    parts.append(f'<text class="mu f" x="{gx+32+5*13+4}" y="{ly}" font-size="10">more</text>')
    note = f"synced {date.today().isoformat()}" if cal else "waiting for the first sync"
    parts.append(f'<text class="mu f" x="{gx+53*pitch}" y="{ly}" font-size="10" text-anchor="end">{note}</text>')
    return svg(ly + 14, "\n".join(parts), t, "GitHub activity")


# ----------------------------------------------------------------------------
# PROJECTS — cards
# ----------------------------------------------------------------------------
def build_projects(t):
    parts = [section_head(t, 28, "projects", "ls ~/work")]
    gap = 16
    cw = (W - 2 * PAD - gap) / 2
    chars = int((cw - 32) / (12 * CW))
    y = 62
    delay = 0.2
    for i in range(0, len(PROJECTS), 2):
        row = PROJECTS[i:i + 2]
        wrapped = [wrap(p[2], chars) for p in row]
        stack_lines = [wrap(p[3], int((cw - 46) / (11 * CW))) for p in row]
        h = 58 + max(len(w) for w in wrapped) * 18 + max(len(s) for s in stack_lines) * 16 + 10
        for j, (p, desc, stk) in enumerate(zip(row, wrapped, stack_lines)):
            name, tag, _, _ = p
            x = PAD + j * (cw + gap)
            g = [f'<g class="r" {d(delay)}>']
            g.append(f'<rect x="{x}" y="{y}" width="{cw:.0f}" height="{h}" rx="8" fill="{t["panel"]}" stroke="{t["border"]}"/>')
            g.append(f'<rect x="{x+16}" y="{y+19}" width="8" height="8" rx="1.5" fill="{t["accent"]}"/>')
            g.append(f'<text x="{x+32}" y="{y+27}" font-size="14" font-weight="700" class="tx">{escape(name)}</text>')
            tgw = tw(tag, 10) + 14
            g.append(f'<rect x="{x+cw-16-tgw:.0f}" y="{y+14}" width="{tgw:.0f}" height="18" rx="9" fill="none" stroke="{t["border"]}"/>')
            g.append(f'<text x="{x+cw-16-tgw/2:.0f}" y="{y+26.5}" font-size="10" class="mu" text-anchor="middle">{escape(tag)}</text>')
            yy = y + 52
            for line in desc:
                g.append(f'<text x="{x+16}" y="{yy}" font-size="12" class="mu">{escape(line)}</text>')
                yy += 18
            yy += 6
            for k, line in enumerate(stk):
                g.append(f'<text x="{x+16}" y="{yy}" font-size="11" class="ac">{"&gt;" if k == 0 else " "} {escape(line)}</text>')
                yy += 16
            g.append("</g>")
            parts.append("\n".join(g))
            delay += 0.18
        y += h + gap
    return svg(y, "\n".join(parts), t, "Selected projects")


# ----------------------------------------------------------------------------
# FOOTER — strip of squares
# ----------------------------------------------------------------------------
def build_footer(t):
    rnd = random.Random(3)
    lv = t["levels"]
    pitch, size = 11.6, 9.6
    n = int((W - 2 * PAD) / pitch)
    parts = []
    for i in range(n):
        level = rnd.choices([0, 1, 2, 3, 4], weights=[40, 25, 17, 11, 7])[0]
        parts.append(f'<rect class="c" {d(i*0.02)} x="{PAD+i*pitch:.1f}" y="8" width="{size}" height="{size}" rx="2" fill="{lv[level]}"/>')
    parts.append(f'<text class="mu f" {d(1.2)} x="{W/2}" y="44" font-size="11" text-anchor="middle">Pol Marsol Torras · polmarsol.me</text>')
    return svg(56, "\n".join(parts), t, "Footer")


def main():
    OUT.mkdir(exist_ok=True)
    cal = fetch_calendar()
    for name, t in THEMES.items():
        for section, fn in [
            ("header", build_header), ("about", build_about), ("stack", build_stack),
            ("projects", build_projects), ("footer", build_footer),
        ]:
            (OUT / f"{section}-{name}.svg").write_text(fn(t), encoding="utf-8")
        (OUT / f"activity-{name}.svg").write_text(build_activity(t, cal), encoding="utf-8")
    if cal:
        # GitHub caches README images by URL; a new version tag forces it to show the fresh grid
        readme = ROOT / "README.md"
        stamp = datetime.utcnow().strftime("%Y%m%d%H%M")
        text = re.sub(r"assets/activity-(dark|light)\.svg(\?v=\d+)?", rf"assets/activity-\1.svg?v={stamp}", readme.read_text(encoding="utf-8"))
        readme.write_text(text, encoding="utf-8")
    print("built", sorted(p.name for p in OUT.glob("*.svg")))


if __name__ == "__main__":
    main()
