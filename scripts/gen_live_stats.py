import json, os, urllib.request, urllib.error, html, datetime

TOKEN = os.environ.get("GITHUB_TOKEN", "")
USER = "alpin1zz"
OUT_DIR = "/tmp/live-stats"
os.makedirs(OUT_DIR, exist_ok=True)

COLORS = {
    "JavaScript": "#f1e05a", "TypeScript": "#3178c6", "Python": "#3572A5",
    "Go": "#00ADD8", "PHP": "#4F5D95", "Java": "#b07219", "C": "#555555",
    "C++": "#f34b7d", "C#": "#178600", "Ruby": "#701516", "Rust": "#dea584",
    "Kotlin": "#A97BFF", "Swift": "#F05138", "Dart": "#00B4AB", "Shell": "#89e051",
    "HTML": "#e34c26", "CSS": "#563d7c", "Lua": "#000080", "SQL": "#e38c00",
    "Vue": "#41b883", "Svelte": "#ff3e00", "Jupyter Notebook": "#DA5B0B",
}
THEMES = {
    "": {"text": "#24292f", "sub": "#57606a", "panel": "#ffffff44", "stroke": "#d0d7de77", "track": "#d0d7de44"},
    "-dark": {"text": "#e6edf3", "sub": "#8b949e", "panel": "#0d111766", "stroke": "#30363d", "track": "#21262d"},
}
FONT = "Segoe UI,Helvetica,Arial,sans-serif"
W = 480

def esc(s):
    return html.escape(str(s), quote=True)

def api(url):
    req = urllib.request.Request(url, headers={
        "Authorization": f"Bearer {TOKEN}" if TOKEN else "",
        "User-Agent": "live-stats",
        "Accept": "application/vnd.github+json",
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())

repos = []
page = 1
while True:
    batch = api(f"https://api.github.com/users/{USER}/repos?per_page=100&page={page}")
    if not batch:
        break
    repos.extend(batch)
    if len(batch) < 100:
        break
    page += 1
repos = [r for r in repos if not r.get("fork")]

langs = {}
for r in repos:
    try:
        for name, b in api(r["languages_url"]).items():
            langs[name] = langs.get(name, 0) + b
    except Exception:
        pass

total = sum(langs.values())
top = sorted(langs.items(), key=lambda x: -x[1])[:10]
now = datetime.datetime.now(datetime.timezone.utc).strftime("%d %b %Y %H:%M UTC")

def lang_svg(sfx):
    t = THEMES[sfx]
    h = 70 + len(top) * 30 + 44 if top else 110
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}">']
    p.append(f'<rect x="0.5" y="0.5" width="{W-1}" height="{h-1}" rx="14" fill="{t["panel"]}" stroke="{t["stroke"]}"/>')
    p.append(f'<text x="20" y="36" font-family="{FONT}" font-size="14" font-weight="700" letter-spacing="1.5" fill="{t["text"]}">LANGUAGE DISTRIBUTION</text>')
    p.append(f'<text x="{W-20}" y="36" text-anchor="end" font-family="{FONT}" font-size="10" fill="{t["sub"]}">{len(repos)} repos</text>')
    if not top:
        p.append(f'<text x="{W/2}" y="66" text-anchor="middle" font-family="{FONT}" font-size="12" fill="{t["sub"]}">No public language data yet</text>')
    y = 62
    for name, b in top:
        pct = (b / total * 100) if total else 0
        c = COLORS.get(name, "#8b949e")
        p.append(f'<text x="20" y="{y+9}" font-family="{FONT}" font-size="12" font-weight="600" fill="{t["text"]}">{esc(name)}</text>')
        p.append(f'<rect x="140" y="{y}" width="270" height="9" rx="4.5" fill="{t["track"]}"/>')
        p.append(f'<rect x="140" y="{y}" width="{max(3, round(270 * pct / 100))}" height="9" rx="4.5" fill="{c}"/>')
        p.append(f'<text x="{W-20}" y="{y+9}" text-anchor="end" font-family="{FONT}" font-size="12" font-weight="600" fill="{t["text"]}">{pct:.1f}%</text>')
        y += 30
    if top:
        p.append(f'<line x1="20" y1="{y+8}" x2="{W-20}" y2="{y+8}" stroke="{t["stroke"]}"/>')
    p.append(f'<text x="20" y="{y+26}" font-family="{FONT}" font-size="10" fill="{t["sub"]}">alpin1zz · auto-updated {esc(now)}</text>')
    p.append("</svg>")
    return "\n".join(p)

def fmt_date(iso):
    return datetime.datetime.strptime(iso[:10], "%Y-%m-%d").strftime("%d %b %Y") if iso else ""

def project_svg(sfx):
    t = THEMES[sfx]
    if not repos:
        return None
    r = sorted(repos, key=lambda x: x.get("pushed_at") or "", reverse=True)[0]
    name = r["name"]
    desc = r.get("description") or "No description"
    desc = desc if len(desc) <= 72 else desc[:69] + "..."
    lang = r.get("language") or "Other"
    c = COLORS.get(lang, "#8b949e")
    stars = r.get("stargazers_count", 0)
    forks = r.get("forks_count", 0)
    updated = fmt_date(r.get("pushed_at"))
    H = 158
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">']
    p.append(f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="14" fill="{t["panel"]}" stroke="{t["stroke"]}"/>')
    p.append(f'<text x="20" y="34" font-family="{FONT}" font-size="11" font-weight="700" letter-spacing="1.5" fill="{t["sub"]}">LATEST PROJECT</text>')
    p.append(f'<text x="20" y="62" font-family="{FONT}" font-size="17" font-weight="700" fill="{t["text"]}">{esc(name)}</text>')
    p.append(f'<text x="20" y="88" font-family="{FONT}" font-size="11" fill="{t["sub"]}">{esc(desc[:72])}</text>')
    p.append(f'<circle cx="26" cy="118" r="5" fill="{c}"/>')
    p.append(f'<text x="38" y="122" font-family="{FONT}" font-size="11" font-weight="600" fill="{t["text"]}">{esc(lang)}</text>')
    p.append(f'<text x="170" y="122" font-family="{FONT}" font-size="11" fill="{t["sub"]}">★ {stars}</text>')
    p.append(f'<text x="240" y="122" font-family="{FONT}" font-size="11" fill="{t["sub"]}">⑂ {forks}</text>')
    p.append(f'<text x="{W-20}" y="122" text-anchor="end" font-family="{FONT}" font-size="11" fill="{t["sub"]}">updated {esc(updated)}</text>')
    p.append("</svg>")
    return "\n".join(p)

for sfx in THEMES:
    with open(f"{OUT_DIR}/lang-stats{sfx}.svg", "w") as f:
        f.write(lang_svg(sfx))
    svg = project_svg(sfx)
    if svg:
        with open(f"{OUT_DIR}/project-card{sfx}.svg", "w") as f:
            f.write(svg)
    print(f"{OUT_DIR}/lang-stats{sfx}.svg yazildi")
print("top diller:", [(n, round(b / total * 100, 1)) for n, b in top])
