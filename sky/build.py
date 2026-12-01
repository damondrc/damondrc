"""Paint the profile art: a dusk sky for dark mode and a golden-hour sky for light mode.

The ridge in the banner is real data: contributions per week over the last 24 weeks,
fetched from the GitHub GraphQL API. Standard library only, so it runs anywhere.

    GITHUB_TOKEN=... GH_LOGIN=damondrc python sky/build.py
"""
import json
import math
import os
import random
import urllib.request
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
ASSETS = os.path.join(ROOT, "assets")
LOGIN = os.environ.get("GH_LOGIN", "damondrc")
WEEKS = 24

G = json.load(open(os.path.join(HERE, "glyphs.json")))

NIGHT, DUSK, EMBER, ROSE, STAR, TIDE = "#1B1838", "#4B3B6E", "#F0A35E", "#D98BA0", "#F4EBDD", "#2E4C6D"
REDUCED = "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"


# ------------------------------------------------------------------ data
def fetch_weeks():
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        return None
    query = """query($login:String!){user(login:$login){contributionsCollection{
      contributionCalendar{weeks{contributionDays{contributionCount}}}}}}"""
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
    weeks = body["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return [sum(d["contributionCount"] for d in w["contributionDays"]) for w in weeks][-WEEKS:]


def load_weeks():
    cache = os.path.join(HERE, "data.json")
    try:
        weeks = fetch_weeks()
    except Exception as e:  # keep the last good sky if the API hiccups
        print(f"fetch failed: {e}")
        weeks = None
    if weeks:
        old = json.load(open(cache))["weeks"] if os.path.exists(cache) else None
        if weeks != old:  # only touch the cache when the data moved, so quiet days make no commit
            with open(cache, "w") as f:
                json.dump({"login": LOGIN, "weeks": weeks, "since": date.today().isoformat()}, f, indent=1)
        print(f"fetched {len(weeks)} weeks, total {sum(weeks)}")
        return weeks
    if os.path.exists(cache):
        print("using cached data.json")
        return json.load(open(cache))["weeks"]
    print("no data yet, painting a sample ridge")
    return [3, 2, 1, 0, 2, 4, 6, 9, 12, 14, 16, 15, 13, 12, 14, 17, 20, 24, 26, 22, 18, 21, 25, 19]


# ------------------------------------------------------------------ helpers
def T(key, x, y, fill, anchor="start", opacity=1):
    g = G[key]
    if anchor == "middle":
        x -= g["w"] / 2
    elif anchor == "end":
        x -= g["w"]
    op = f' opacity="{opacity}"' if opacity != 1 else ""
    return f'<path transform="translate({x:.1f} {y:.1f})" d="{g["d"]}" fill="{fill}"{op}/>'


def smooth(pts):
    d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    for i in range(len(pts) - 1):
        p0, p1, p2 = pts[max(i - 1, 0)], pts[i], pts[i + 1]
        p3 = pts[min(i + 2, len(pts) - 1)]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f" C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}"
    return d


def stars(rng, n, w, ymax, avoid=()):
    out = []
    while len(out) < n:
        x, y = rng.uniform(10, w - 10), rng.uniform(10, ymax)
        if any(a[0] <= x <= a[2] and a[1] <= y <= a[3] for a in avoid):
            continue
        r = rng.choice([0.8, 1, 1.2, 1.6])
        out.append(f'<circle class="s" cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="{STAR}" style="animation-delay:-{rng.uniform(0, 6):.1f}s"/>')
    return "".join(out)


def svg(w, h, label, title, style, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{label}">'
            f'<title>{title}</title><style>{style}{REDUCED}</style>{body}</svg>')


# ------------------------------------------------------------------ banner
def banner(weeks, mode):
    W, H = 1200, 420
    dark = mode == "dark"
    rng = random.Random(7)
    top = max(weeks) or 1
    n = len(weeks)
    # quiet weeks rest above the caption; the busiest week stays clear of the tagline
    pts = [(i * W / (n - 1), 372 - math.sqrt(v / top) * 104) for i, v in enumerate(weeks)]

    def ridge_y(x):
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            if x0 <= x <= x1:
                t = (x - x0) / (x1 - x0)
                return y0 + (y1 - y0) * (3 * t * t - 2 * t * t * t)
        return pts[-1][1]

    # the sun sets behind the busiest of the recent weeks, clear of the title
    recent = [p for p in pts if 880 <= p[0] <= 1100] or [(1000, ridge_y(1000))]
    px, _ = min(recent, key=lambda p: p[1])
    SX = px
    py = min(ridge_y(SX + dx) for dx in (-40, 0, 40))
    SY = py - (46 if dark else 92)
    ridge = smooth(pts)
    fill = ridge + f" L{W},{H} L0,{H} Z"
    dots = "".join(f'<circle class="e" cx="{x:.1f}" cy="{y:.1f}" r="2.2" fill="{STAR if dark else "#FFF6E8"}" '
                   f'style="animation-delay:-{i * 0.7:.1f}s"/>' for i, (x, y) in enumerate(pts[1:-1], 1))
    cloud_spec = [(SX - 140, SY - 55, 150, 6), (SX + 100, SY - 77, 95, 5), (SX - 250, SY - 9, 120, 5),
                  (SX + 140, SY - 23, 80, 4), (640, 280, 170, 7), (SX - 70, SY + 33, 70, 4)]
    if not dark:
        cloud_spec = [(x, y - 30, rx, ry) for x, y, rx, ry in cloud_spec[:4]] + [(560, 280, 190, 8), (300, 306, 120, 5)]
    # keep clouds out of the title block (with room for the light-mode drift)
    cloud_spec = [(max(x, 780 + rx), y, rx, ry) if y < 255 else (x, y, rx, ry) for x, y, rx, ry in cloud_spec]
    clouds = "".join(f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{rx}" ry="{ry}" fill="url(#cloud)" filter="url(#soft)"/>'
                     for x, y, rx, ry in cloud_spec)

    if dark:
        sky = f'<stop offset="0" stop-color="{NIGHT}"/><stop offset=".38" stop-color="{DUSK}"/><stop offset=".64" stop-color="#9C6A96"/><stop offset=".8" stop-color="{ROSE}"/><stop offset=".95" stop-color="{EMBER}"/>'
        glow = f'<stop offset="0" stop-color="#FFC27D" stop-opacity=".95"/><stop offset=".3" stop-color="{EMBER}" stop-opacity=".6"/><stop offset=".65" stop-color="{ROSE}" stop-opacity=".25"/><stop offset="1" stop-color="{ROSE}" stop-opacity="0"/>'
        cloud = f'<stop offset="0" stop-color="#6E4F86" stop-opacity=".55"/><stop offset=".55" stop-color="{ROSE}" stop-opacity=".75"/><stop offset="1" stop-color="#FFC58A" stop-opacity=".95"/>'
        ground = f'<stop offset="0" stop-color="{NIGHT}"/><stop offset="1" stop-color="#15122E"/>'
        band, ink, sub = "#4A2F55", STAR, STAR
    else:
        sky = '<stop offset="0" stop-color="#C9C3EC"/><stop offset=".42" stop-color="#E4D2EC"/><stop offset=".72" stop-color="#F7D5D3"/><stop offset=".95" stop-color="#FCD6A6"/>'
        glow = '<stop offset="0" stop-color="#FFEBC4" stop-opacity=".95"/><stop offset=".35" stop-color="#FFD39C" stop-opacity=".55"/><stop offset=".7" stop-color="#F6B9B0" stop-opacity=".2"/><stop offset="1" stop-color="#F6B9B0" stop-opacity="0"/>'
        cloud = '<stop offset="0" stop-color="#FFFFFF" stop-opacity=".75"/><stop offset=".6" stop-color="#FCE3DC" stop-opacity=".85"/><stop offset="1" stop-color="#FFC994" stop-opacity=".9"/>'
        ground = '<stop offset="0" stop-color="#6A5896"/><stop offset="1" stop-color="#433566"/>'
        band, ink, sub = "#B596C4", NIGHT, "#3A3062"

    style = (".sun{animation:sink 26s ease-in-out infinite alternate}"
             ".late,.sky-stars{animation:fade 26s ease-in-out infinite alternate}"
             ".lit{animation:dim 26s ease-in-out infinite alternate}"
             ".s{animation:tw 6s ease-in-out infinite}.e{animation:tw 5s ease-in-out infinite}"
             ".drift{animation:drift 34s ease-in-out infinite alternate}"
             "@keyframes sink{from{transform:translateY(0)}to{transform:translateY(130px)}}"
             "@keyframes fade{from{opacity:0}to{opacity:1}}"
             "@keyframes dim{from{opacity:1}to{opacity:.12}}"
             "@keyframes drift{from{transform:translateX(-26px)}to{transform:translateX(26px)}}"
             "@keyframes tw{0%,100%{opacity:.35}50%{opacity:1}}")

    defs = f'''<defs>
<clipPath id="card"><rect width="{W}" height="{H}" rx="18"/></clipPath>
<clipPath id="ridgeClip"><path d="{fill}"/></clipPath>
<filter id="soft" x="-20%" y="-200%" width="140%" height="500%"><feGaussianBlur stdDeviation="3.5"/></filter>
<filter id="wide" x="-10%" y="-50%" width="120%" height="200%"><feGaussianBlur stdDeviation="9"/></filter>
<filter id="bloom" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="10"/></filter>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">{sky}</linearGradient>
<linearGradient id="late" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{NIGHT}"/><stop offset=".6" stop-color="#2B2552"/><stop offset=".92" stop-color="{DUSK}"/></linearGradient>
<radialGradient id="horizonGlow" cx="{SX:.0f}" cy="300" r="560" gradientUnits="userSpaceOnUse" gradientTransform="translate({SX:.0f} 300) scale(1 .42) translate(-{SX:.0f} -300)">{glow}</radialGradient>
<radialGradient id="skyGlow" cx="{SX:.0f}" cy="{SY:.0f}" r="330" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#FFD9A0" stop-opacity="{.55 if dark else .5}"/><stop offset=".35" stop-color="{EMBER}" stop-opacity="{.22 if dark else .12}"/><stop offset="1" stop-color="{ROSE}" stop-opacity="0"/></radialGradient>
<radialGradient id="sunG" cx=".46" cy=".42" r=".6"><stop offset="0" stop-color="#FFF8EA"/><stop offset=".35" stop-color="#FFE6B8"/><stop offset=".75" stop-color="#FFC07A"/><stop offset="1" stop-color="#F6A066"/></radialGradient>
<linearGradient id="cloud" x1="0" y1="0" x2="0" y2="1">{cloud}</linearGradient>
<radialGradient id="rim" cx="{SX:.0f}" cy="{py:.0f}" r="520" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#FFE2B0"/><stop offset=".3" stop-color="{EMBER}" stop-opacity=".8"/><stop offset="1" stop-color="{ROSE}" stop-opacity=".18"/></radialGradient>
<radialGradient id="ridgeLight" cx="{SX:.0f}" cy="{py:.0f}" r="380" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{band}" stop-opacity=".9"/><stop offset="1" stop-color="{band}" stop-opacity="0"/></radialGradient>
<linearGradient id="ground" x1="0" y1="0" x2="0" y2="1">{ground}</linearGradient>
</defs>'''

    sun_r = 60 if dark else 52
    sun = (f'<circle class="{"lit" if dark else ""}" cx="{SX:.0f}" cy="{SY:.0f}" r="330" fill="url(#skyGlow)"/>'
           f'<circle cx="{SX:.0f}" cy="{SY:.0f}" r="{sun_r + 14}" fill="#FFB877" opacity="{.55 if dark else .45}" filter="url(#bloom)"/>'
           f'<circle cx="{SX:.0f}" cy="{SY:.0f}" r="{sun_r}" fill="url(#sunG)"/>')
    lit_cls = "lit" if dark else ""
    rim = (f'<g class="{lit_cls}"><g clip-path="url(#ridgeClip)"><path d="{ridge}" fill="none" stroke="url(#ridgeLight)" stroke-width="34" filter="url(#wide)"/></g>'
           f'<path d="{ridge}" fill="none" stroke="url(#rim)" stroke-width="5" opacity=".35" filter="url(#soft)"/>'
           f'<path d="{ridge}" fill="none" stroke="url(#rim)" stroke-width="1.8"/></g>')

    if dark:
        sky_layers = (f'<rect width="{W}" height="{H}" fill="url(#sky)"/>'
                      f'<g class="lit"><rect width="{W}" height="{H}" fill="url(#horizonGlow)"/>{clouds}</g>'
                      f'<rect class="late" width="{W}" height="{H}" fill="url(#late)" opacity=".85"/>'
                      f'<g class="sky-stars">{stars(rng, 46, W, 230, avoid=[(50, 60, 760, 255), (SX - 150, SY - 125, SX + 150, SY + 125)])}</g>'
                      f'<g class="sun">{sun}</g>')
    else:
        sky_layers = (f'<rect width="{W}" height="{H}" fill="url(#sky)"/>'
                      f'<rect width="{W}" height="{H}" fill="url(#horizonGlow)"/>'
                      f'{sun}<g class="drift">{clouds}</g>')

    body = (f'{defs}<g clip-path="url(#card)">{sky_layers}'
            f'<path d="{fill}" fill="url(#ground)"/>{rim}'
            f'<path d="{ridge}" fill="none" stroke="{ROSE}" stroke-opacity=".25" stroke-width="1.2"/>{dots}'
            f'{T("name", 64, 150, ink)}{T("tag1", 68, 207, sub, opacity=.96)}{T("tag2", 68, 247, sub, opacity=.96)}'
            f'{T("caption", W - 40, 406, STAR, "end", .82 if dark else .9)}</g>')
    label = ("Damond Rivera. I measure what happens on the web, and build small tools for the hours around it. "
             f"The horizon is my GitHub activity over the last {len(weeks)} weeks.")
    return svg(W, H, label, "Damond Rivera", style, body)


# ------------------------------------------------------------------ pipeline cards
# Three cards, one per repository. A data point leaves the first station, crosses
# the gap into the next card and comes to rest at the last one, on a shared 9s clock.
DOT_KEYS = [
    "0%{transform:translateX(0);opacity:0}3%{opacity:1}22%{transform:translateX(200px);opacity:1}22.1%,100%{transform:translateX(200px);opacity:0}",
    "0%,22%{transform:translateX(0);opacity:0}22.5%{opacity:1}55%{transform:translateX(400px);opacity:1}55.1%,100%{transform:translateX(400px);opacity:0}",
    "0%,55%{transform:translateX(0);opacity:0}55.5%{opacity:1}77%{transform:translateX(200px);opacity:1}86%,100%{transform:translateX(200px);opacity:0}",
]
PULSE_AT = [1, 38.5, 77]


def card(i, mode):
    W, H, LINE, CX = 400, 350, 140, 200
    dark = mode == "dark"
    c = dict(bg1=NIGHT, bg2="#2A2450", edge="#3A3366", line=DUSK, dot=EMBER, name=STAR, repo=ROSE, desc=STAR, ev=STAR, icon=STAR) if dark else \
        dict(bg1="#F1EDF9", bg2="#FBF0EB", edge="#DDD3EC", line="#CFC4E2", dot="#E8894A", name=NIGHT, repo="#A3486F", desc="#3A3062", ev="#E8894A", icon=NIGHT)
    n = i + 1
    t = PULSE_AT[i]
    style = (f".ev{{animation:go 9s linear infinite}}@keyframes go{{{DOT_KEYS[i]}}}"
             f".halo{{transform-origin:{CX}px {LINE}px;animation:pulse 9s ease-out infinite}}"
             f"@keyframes pulse{{0%,{max(t - .1, 0)}%{{transform:scale(1);opacity:.18}}{t + 4}%{{transform:scale(1.8);opacity:.32}}{t + 12}%,100%{{transform:scale(1);opacity:.18}}}}")
    start = CX if i == 0 else 0
    icon = (f'<g transform="translate(354 30)" fill="none" stroke="{c["icon"]}" stroke-opacity=".45" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
            f'<path d="M10 2 H16 V8"/><path d="M16 2 L8 10"/><path d="M13 11 V16 H2 V5 H7"/></g>')
    body = (f'<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{c["bg1"]}"/><stop offset="1" stop-color="{c["bg2"]}"/></linearGradient></defs>'
            f'<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="18" fill="url(#bg)" stroke="{c["edge"]}" stroke-width="1.5"/>{icon}'
            f'{T(f"stage{n}", CX, 92, c["name"], "middle")}'
            f'<line x1="0" y1="{LINE}" x2="{W}" y2="{LINE}" stroke="{c["line"]}" stroke-width="2"/>'
            f'<circle class="halo" cx="{CX}" cy="{LINE}" r="22" fill="{c["dot"]}" opacity=".18"/><circle cx="{CX}" cy="{LINE}" r="9" fill="{c["dot"]}"/>'
            f'{T(f"repo{n}", CX, 198, c["repo"], "middle")}'
            f'{T(f"desc{n}a", CX, 248, c["desc"], "middle", .85 if dark else .92)}{T(f"desc{n}b", CX, 284, c["desc"], "middle", .85 if dark else .92)}'
            f'<circle class="ev" cx="{start}" cy="{LINE}" r="5" fill="{c["ev"]}"/>')
    stage, repo = G[f"stage{n}"]["text"], G[f"repo{n}"]["text"]
    desc = G[f"desc{n}a"]["text"] + " " + G[f"desc{n}b"]["text"]
    return svg(W, H, f"{stage}: {repo}, {desc}. Opens the project.", f"{stage}: {repo}", style, body)


# ------------------------------------------------------------------ stack
def stack(mode):
    W, H = 1200, 400
    dark = mode == "dark"
    bg, head, line, item = ("#221E43", EMBER, DUSK, STAR) if dark else ("#F3EFFA", "#C0612A", "#DAD0EA", NIGHT)
    parts = []
    for i, count in enumerate(G["stack"]):
        x = 60 + i * 285
        parts.append(T(f"head{i}", x, 88, head))
        parts.append(f'<line x1="{x}" y1="114" x2="{x + 240}" y2="114" stroke="{line}" stroke-width="1.5"/>')
        for j in range(count):
            parts.append(T(f"item{i}_{j}", x, 160 + j * 38, item, opacity=.9 if dark else .85))
    names = "; ".join(G[f"head{i}"]["text"] + ": " + ", ".join(G[f"item{i}_{j}"]["text"] for j in range(c)) for i, c in enumerate(G["stack"]))
    return svg(W, H, f"Tools. {names}.", "Tools", "", f'<rect width="{W}" height="{H}" rx="18" fill="{bg}"/>{"".join(parts)}')


# ------------------------------------------------------------------ footer
def footer(mode):
    W, H, HZ = 1200, 214, 126
    MX, MY = 1040, 66
    dark = mode == "dark"
    rng = random.Random(3)
    light_c = "#FBEBD2" if dark else "#FFE7BF"
    rows, y, k = [], HZ + 3, 0
    while y < H - 3:
        spread = 6 + k * 2.6
        for _ in range(rng.randint(2, 4)):
            w = rng.uniform(4, 16 + k * 2.2)
            cx = MX + rng.gauss(0, spread * .55)
            op = max(.9 - k * .055, .1) * rng.uniform(.45, 1)
            rows.append(f'<line class="rp" x1="{cx - w / 2:.1f}" y1="{y:.1f}" x2="{cx + w / 2:.1f}" y2="{y:.1f}" stroke="{light_c}" '
                        f'stroke-opacity="{op:.2f}" stroke-width="{max(1.8 - k * .06, .9):.1f}" stroke-linecap="round" '
                        f'style="animation-delay:-{rng.uniform(0, 5):.1f}s;animation-duration:{rng.uniform(3, 6):.1f}s"/>')
        k += 1
        y += 2.4 + k * .32
    rip = []
    while len(rip) < 44:
        x, yy = rng.uniform(0, W), rng.uniform(HZ + 4, H - 4)
        if abs(x - MX) < 110:
            continue
        w = rng.uniform(10, 46)
        col = (ROSE if rng.random() < .35 else STAR) if dark else ("#FFFFFF" if rng.random() < .6 else "#F6C9B8")
        rip.append(f'<line x1="{x:.0f}" y1="{yy:.0f}" x2="{x + w:.0f}" y2="{yy:.0f}" stroke="{col}" stroke-opacity="{rng.uniform(.04, .10) if dark else rng.uniform(.12, .25):.2f}" stroke-width="1" stroke-linecap="round"/>')
    column = f'<path d="M{MX - 16},{HZ} L{MX + 16},{HZ} L{MX + 70},{H} L{MX - 70},{H} Z" fill="url(#col)" filter="url(#blurcol)"/>'

    if dark:
        sky = f'<stop offset="0" stop-color="{NIGHT}"/><stop offset=".8" stop-color="#2B2552"/><stop offset="1" stop-color="#3A3062"/>'
        water = f'<stop offset="0" stop-color="#2A3B5E"/><stop offset=".5" stop-color="#1F2748"/><stop offset="1" stop-color="{NIGHT}"/>'
        body_sky = stars(rng, 34, W, HZ - 12, avoid=[(50, 40, 640, 108), (970, 0, 1110, 124)])
        orb = (f'<g clip-path="url(#above)"><g class="orb"><circle cx="{MX}" cy="{MY}" r="90" fill="url(#mglow)"/>'
               f'<circle cx="{MX}" cy="{MY}" r="28" fill="url(#moonG)" mask="url(#cres)"/></g></g>')
        ink = STAR
    else:
        sky = '<stop offset="0" stop-color="#CEC8EE"/><stop offset=".55" stop-color="#EFD3DF"/><stop offset="1" stop-color="#FBD3A4"/>'
        water = '<stop offset="0" stop-color="#9AA6CE"/><stop offset=".55" stop-color="#7C86B6"/><stop offset="1" stop-color="#5F6898"/>'
        body_sky = ""
        orb = (f'<g clip-path="url(#above)"><circle cx="{MX}" cy="{HZ - 4}" r="120" fill="url(#sunglow)"/>'
               f'<circle cx="{MX}" cy="{HZ - 4}" r="30" fill="#FFB877" opacity=".5" filter="url(#bloomf)"/>'
               f'<circle cx="{MX}" cy="{HZ - 4}" r="26" fill="url(#sunG)"/></g>')
        ink = NIGHT

    style = (".orb{animation:rise 26s ease-in-out infinite alternate}.s{animation:tw 6s ease-in-out infinite}"
             ".rp{animation:shim 4s ease-in-out infinite}"
             "@keyframes rise{from{transform:translateY(30px)}to{transform:translateY(0)}}"
             "@keyframes tw{0%,100%{opacity:.3}50%{opacity:1}}@keyframes shim{0%,100%{opacity:1}50%{opacity:.35}}")
    defs = f'''<defs>
<clipPath id="card"><rect width="{W}" height="{H}" rx="18"/></clipPath>
<clipPath id="above"><rect width="{W}" height="{HZ}"/></clipPath>
<filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2"/></filter>
<filter id="bloomf" x="-80%" y="-80%" width="260%" height="260%"><feGaussianBlur stdDeviation="8"/></filter>
<filter id="blurcol" x="-50%" y="-20%" width="200%" height="140%"><feGaussianBlur stdDeviation="8 4"/></filter>
<linearGradient id="n" x1="0" y1="0" x2="0" y2="1">{sky}</linearGradient>
<linearGradient id="w" x1="0" y1="0" x2="0" y2="1">{water}</linearGradient>
<linearGradient id="col" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{light_c}" stop-opacity="{.30 if dark else .5}"/><stop offset="1" stop-color="{light_c}" stop-opacity="0"/></linearGradient>
<radialGradient id="mglow"><stop offset="0" stop-color="{STAR}" stop-opacity=".28"/><stop offset=".4" stop-color="{STAR}" stop-opacity=".08"/><stop offset="1" stop-color="{STAR}" stop-opacity="0"/></radialGradient>
<radialGradient id="sunglow"><stop offset="0" stop-color="#FFE3B0" stop-opacity=".8"/><stop offset=".4" stop-color="#FFC98A" stop-opacity=".3"/><stop offset="1" stop-color="#FFC98A" stop-opacity="0"/></radialGradient>
<radialGradient id="sunG" cx=".46" cy=".42" r=".6"><stop offset="0" stop-color="#FFF8EA"/><stop offset=".45" stop-color="#FFE2AE"/><stop offset="1" stop-color="#F8A967"/></radialGradient>
<radialGradient id="wglow" cx="{MX}" cy="{HZ}" r="150" gradientUnits="userSpaceOnUse" gradientTransform="translate({MX} {HZ}) scale(.55 1) translate(-{MX} -{HZ})"><stop offset="0" stop-color="{light_c}" stop-opacity="{.22 if dark else .35}"/><stop offset="1" stop-color="{light_c}" stop-opacity="0"/></radialGradient>
<radialGradient id="moonG" cx=".35" cy=".35" r=".75"><stop offset="0" stop-color="#FFF9EE"/><stop offset="1" stop-color="#EFDDC2"/></radialGradient>
<mask id="cres"><rect width="{W}" height="{H}" fill="#fff"/><circle cx="{MX + 13}" cy="{MY - 7}" r="25" fill="#000"/></mask>
</defs>'''
    body = (f'{defs}<g clip-path="url(#card)"><rect width="{W}" height="{H}" fill="url(#n)"/>{body_sky}{orb}'
            f'<rect y="{HZ}" width="{W}" height="{H - HZ}" fill="url(#w)"/><rect y="{HZ}" width="{W}" height="{H - HZ}" fill="url(#wglow)"/>'
            f'<rect y="{HZ - 1}" width="{W}" height="2" fill="{ROSE}" opacity=".22" filter="url(#soft)"/>'
            f'{"".join(rip)}{column}{"".join(rows)}{T("footer", 64, 86, ink, opacity=.9)}</g>')
    what = "A crescent moon rising over calm water" if dark else "A low sun over calm water"
    return svg(W, H, f'{what}, its light breaking into a path on the surface. {G["footer"]["text"]}', G["footer"]["text"], style, body)


if __name__ == "__main__":
    os.makedirs(ASSETS, exist_ok=True)
    weeks = load_weeks()
    for mode in ("dark", "light"):
        art = {"banner": banner(weeks, mode), "stack": stack(mode), "footer": footer(mode)}
        art.update({f"pipeline-{i + 1}": card(i, mode) for i in range(3)})
        for name, content in art.items():
            suffix = "" if mode == "dark" else "-light"
            with open(os.path.join(ASSETS, f"{name}{suffix}.svg"), "w") as f:
                f.write(content)
    print("sky painted")
