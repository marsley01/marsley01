"""Builds every graphic in the profile README, in a light and a dark version.

Run from the repo root:  python scripts/build_assets.py
Needs: pip install fonttools brotli
Edit the text in the CONTENT section, then re-run.

Fonts: Geist and Geist Mono by Vercel (SIL Open Font License), subset and
embedded in each SVG so the type looks the same on every device.
"""
import base64
import io
import math
from functools import lru_cache
from html import escape
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
FONTS = Path(__file__).resolve().parent / "fonts"

THEMES = {
    "dark": dict(bg="#0b0b0c", panel="#141416", inset="#0b0b0c", border="#27272b", text="#f4f4ef",
                 muted="#9a9a93", faint="#64645f", lime="#c6f432", onlime="#0b0b0c", acc="#c6f432",
                 num="#c6f432", green="#c6f432", blue="#6cb6ff", red="#ff7b72", purple="#d2a8ff",
                 amber="#f0b72f", prompt="#c6f432"),
    "light": dict(bg="#f3f2ec", panel="#ffffff", inset="#f3f2ec", border="#dcdad1", text="#0e0e0e",
                  muted="#5d5c57", faint="#8d8c85", lime="#c6f432", onlime="#0e0e0e", acc="#4f6b00",
                  num="#0e0e0e", green="#1a7f37", blue="#0969da", red="#cf222e", purple="#8250df",
                  amber="#9a6700", prompt="#1a7f37"),
}

# ---------------------------------------------------------------- CONTENT

HERO = dict(
    kicker="MARSLEY ANUNDA",
    place="NAIROBI, KE · GMT+3",
    name="I'm Marsley",
    love=("I love ", "building."),
    now="Currently building",
    rotating=["Edyfra.", "Agent Preflight.", "at Codechi.", "always."],
    roles="FRONTEND DEVELOPER @ CODECHI   ·   FOUNDER @ EDYFRA",
    ticker=["EDYFRA", "AGENT PREFLIGHT", "CODECHI", "TRIVO KENYA", "MUNCHIFY", "CYZORA PAY"],
    badge="ALWAYS BUILDING · ALWAYS BUILDING · ",
)

SECTIONS = {  # file name: (number, title, note)
    "major": ("01", "Major projects", "what I build and run"),
    "other": ("02", "Other projects", "things I helped build"),
    "stack": ("03", "What I work with", "what I reach for"),
}

MAJOR = {  # file name: card content
    "edyfra": dict(num="01", cat="EDTECH", role="FOUNDER · 2024 – NOW", name="Edyfra",
                   desc="A study platform for Kenyan students, Form 1 to university. Verified tutors, "
                        "video study rooms, past papers and an AI study assistant. Best Project at a 2025 hackathon.",
                   chips=["Next.js", "FastAPI", "Postgres", "M-Pesa"], link="edyfra.online"),
    "preflight": dict(num="02", cat="OPEN SOURCE", role="CREATOR · 2026", name="Agent Preflight",
                      desc="An open source CLI that checks a repo for the mistakes AI coding agents keep "
                           "making: leaked keys, tables without RLS, unguarded routes, unsigned payment webhooks.",
                      chips=["TypeScript", "Node.js", "npm"], link="github.com/marsley01"),
    "codechi": dict(num="03", cat="SOFTWARE STUDIO", role="FRONTEND DEVELOPER", name="Codechi",
                    desc="The software company I work for. A small Nairobi team building web and mobile "
                         "apps, M-Pesa payments and AI tools for businesses. I build the frontend.",
                    chips=["Next.js", "React", "Tailwind CSS"], link="codechi.net"),
}

OTHER = {
    "trivo": dict(role="BUILT IT · 2026", name="Trivo Kenya",
                  desc="An online store for phones and laptops. Order on WhatsApp, or pay with M-Pesa or on delivery.",
                  link="trivokenya.store"),
    "munchify": dict(role="TEAM MEMBER", name="Munchify",
                     desc="Food, groceries and pharmacy essentials delivered around Maseno, paid with M-Pesa.",
                     link="munchify.co.ke"),
    "cyzora": dict(role="CONTRIBUTOR", name="Cyzora Pay",
                   desc="A payment gateway for Kenyan businesses. One integration covers M-Pesa and more.",
                   link="cyzora.co.ke"),
}

CTA = dict(kicker="WANT TO KNOW MORE?", big="marsleymash.space",
           sub="More projects, and how to reach me.")

ARCH_CLIENT = ("Students & tutors", "browser · PWA")
ARCH_APP = ("Next.js app", ["Vercel · App Router", "Prisma ORM", "Resend · Web Push"])
ARCH_SERVICES = [  # (title, detail, colour key)
    ("Supabase", "Postgres · Auth · row-level security", "green"),
    ("FastAPI service", "Railway · tutor matching · AI agents", "blue"),
    ("Upstash Redis", "rate limiting on API routes", "red"),
    ("Stream", "video study rooms · chat", "purple"),
    ("M-Pesa Daraja", "STK push, then a callback route", "amber"),
]

STACK = [
    ("LANGUAGES", ["TypeScript", "Python", "SQL", "JavaScript"]),
    ("FRONTEND", ["Next.js", "React", "Tailwind CSS", "Framer Motion", "GSAP", "Three.js"]),
    ("BACKEND", ["Node.js", "FastAPI", "Prisma", "Zod", "REST + webhooks"]),
    ("DATA", ["PostgreSQL", "Supabase", "Redis", "RLS policies"]),
    ("PAYMENTS & MESSAGING", ["M-Pesa Daraja", "Stream", "Resend", "Web Push"]),
    ("INFRA", ["Vercel", "Cloudflare Workers", "Railway", "GitHub Actions", "Linux"]),
]

PREFLIGHT = [  # (indent, mark, text, colour)  mark: "x" fail, "ok" pass
    (0, "", "Agent Preflight v0.2 · pre-deploy scan", "muted"),
    (0, "", "", ""),
    (0, "", "Secrets", "text"),
    (1, "x", "HIGH  service role key has a public prefix", "text"),
    (1, "ok", ".env is gitignored", "muted"),
    (0, "", "Database & RLS", "text"),
    (1, "x", "CRITICAL  table profiles has no RLS", "text"),
    (0, "", "Payments", "text"),
    (1, "x", "CRITICAL  webhook skips signature check", "text"),
    (0, "", "", ""),
    (0, "", "3 issues to fix before you deploy", "amber"),
]

# ---------------------------------------------------------------- FONTS

SANS_FILE, MONO_FILE = FONTS / "geist-latin.woff2", FONTS / "geist-mono-latin.woff2"
CHARSET = "".join(chr(i) for i in range(32, 127)) + "·–—•’"


@lru_cache(None)
def font_css():
    out = []
    for fam, path in (("GS", SANS_FILE), ("GM", MONO_FILE)):
        f = TTFont(path)
        opts = subset.Options()
        opts.flavor = "woff2"
        opts.layout_features = ["kern", "liga", "calt"]
        sub = subset.Subsetter(opts)
        sub.populate(text=CHARSET)
        sub.subset(f)
        buf = io.BytesIO()
        f.flavor = "woff2"
        f.save(buf)
        b64 = base64.b64encode(buf.getvalue()).decode()
        out.append(f"@font-face{{font-family:{fam};src:url(data:font/woff2;base64,{b64}) format('woff2');"
                   "font-weight:100 900}")
    return "".join(out)


@lru_cache(None)
def _instance(path, wght):
    return instancer.instantiateVariableFont(TTFont(path), {"wght": wght})


def measure(s, size, wght=400, mono=False, spacing=0.0):
    f = _instance(MONO_FILE if mono else SANS_FILE, wght)
    cmap, hmtx, upm = f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm
    w = sum(hmtx[cmap.get(ord(ch), cmap[ord("?")])][0] for ch in s)
    return w * size / upm + spacing * len(s)


def wrap(s, size, width, wght=400):
    lines, cur = [], ""
    for word in s.split():
        trial = (cur + " " + word).strip()
        if measure(trial, size, wght) > width and cur:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    return lines + [cur]


# ---------------------------------------------------------------- HELPERS

SANS = "GS,-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "GM,ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
EASE = "cubic-bezier(.16,1,.3,1)"


def e(s):
    return escape(str(s), quote=True)


def svg(w, h, label, css, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img" aria-label="{e(label)}"><style>{font_css()}'
            f"text{{font-family:{SANS}}}.m{{font-family:{MONO}}}"
            "@keyframes in{from{opacity:0}to{opacity:1}}"
            "@keyframes up{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}"
            "@keyframes rise{from{transform:translateY(120px)}to{transform:none}}"
            "@keyframes ping{0%{opacity:.9;transform:scale(1)}80%,100%{opacity:0;transform:scale(2.8)}}"
            "@keyframes nudge{0%,60%,100%{transform:none}75%{transform:translate(4px,-4px)}}"
            "@keyframes draw{from{stroke-dashoffset:var(--len)}to{stroke-dashoffset:0}}"
            ".pg{transform-box:fill-box;transform-origin:center;animation:ping 2.2s ease-out infinite}"
            f"{css}</style>{body}</svg>")


def up(d, inner):
    return f'<g style="animation:up .7s {EASE} {d:.2f}s both">{inner}</g>'


def arrow(cx, cy, r, bg, fg, d=0.0):
    """A filled circle with a north-east arrow that nudges now and then."""
    a = r * 0.34
    return (f'<g style="animation:up .7s {EASE} {d:.2f}s both"><circle cx="{cx}" cy="{cy}" r="{r}" fill="{bg}"/>'
            f'<g style="animation:nudge 2.6s ease-in-out {d + 1:.2f}s infinite">'
            f'<path d="M{cx - a:.1f} {cy + a:.1f}L{cx + a:.1f} {cy - a:.1f}M{cx - a * .45:.1f} {cy - a:.1f}H{cx + a:.1f}V{cy + a * .45:.1f}" '
            f'stroke="{fg}" stroke-width="{max(2, r / 9):.1f}" fill="none" stroke-linecap="round" stroke-linejoin="round"/></g></g>')


def star(cx, cy, r, fill):
    pts = []
    for i in range(8):
        rr = r if i % 2 == 0 else r * 0.32
        ang = math.pi / 4 * i - math.pi / 2
        pts.append(f"{cx + rr * math.cos(ang):.1f},{cy + rr * math.sin(ang):.1f}")
    return f'<polygon points="{" ".join(pts)}" fill="{fill}"/>'


def window(x, y, w, h, title, c):
    dots = "".join(f'<circle cx="{x + 20 + i * 16}" cy="{y + 18}" r="5" fill="{col}"/>'
                   for i, col in enumerate((c["red"], c["amber"], c["lime"])))
    return (f'<rect x="{x + .5}" y="{y + .5}" width="{w - 1}" height="{h - 1}" rx="18" fill="{c["panel"]}" stroke="{c["border"]}"/>'
            f'<path d="M{x + .5} {y + 36}h{w - 1}" stroke="{c["border"]}"/>'
            f'{dots}<text x="{x + w / 2}" y="{y + 23}" text-anchor="middle" class="m" font-size="12" fill="{c["faint"]}">{e(title)}</text>')


# ---------------------------------------------------------------- BUILDERS

def hero(c):
    W, H = 880, 440
    b, css = [], ["@keyframes spin{to{transform:rotate(360deg)}}"]
    bx, by, br = 752, 150, 66  # badge centre and radius
    b.append(f'<defs><clipPath id="p"><rect width="{W}" height="{H}" rx="24"/></clipPath>'
             f'<clipPath id="n"><rect x="0" y="70" width="{W}" height="132"/></clipPath>'
             f'<clipPath id="r"><rect x="0" y="262" width="{W}" height="58"/></clipPath>'
             f'<path id="ring" d="M{bx - br} {by}a{br} {br} 0 1 1 {2 * br} 0a{br} {br} 0 1 1 {-2 * br} 0"/></defs>')
    b.append(f'<g clip-path="url(#p)"><rect width="{W}" height="{H}" fill="{c["bg"]}"/>')

    # top row
    b.append(up(.05, f'<text x="40" y="48" class="m" font-size="12.5" font-weight="500" letter-spacing="2" fill="{c["muted"]}">{e(HERO["kicker"])}</text>'))
    pw = measure(HERO["place"], 12.5, 500, mono=True, spacing=2)
    b.append(up(.1, f'<circle cx="{W - 54 - pw:.1f}" cy="44" r="4.5" fill="{c["lime"]}"/>'
                    f'<circle cx="{W - 54 - pw:.1f}" cy="44" r="4.5" fill="none" stroke="{c["lime"]}" class="pg"/>'
                    f'<text x="{W - 40}" y="48" text-anchor="end" class="m" font-size="12.5" font-weight="500" letter-spacing="2" fill="{c["muted"]}">{e(HERO["place"])}</text>'))

    # big name, rising out of a mask
    b.append(f'<g clip-path="url(#n)"><g style="animation:rise 1.1s {EASE} .15s both">'
             f'<text x="34" y="184" font-size="106" font-weight="800" letter-spacing="-5" fill="{c["text"]}">'
             f'{e(HERO["name"])}<tspan fill="{c["lime"]}">.</tspan></text></g></g>')

    # "I love building."
    a, bword = HERO["love"]
    b.append(up(.6, f'<text x="40" y="240" font-size="40" font-weight="500" letter-spacing="-1.4" fill="{c["muted"]}">'
                    f'{e(a)}<tspan fill="{c["text"]}">{e(bword)}</tspan></text>'))

    # "Currently building [rotating word]"
    now_w = measure(HERO["now"] + " ", 30, 500, spacing=-0.8)
    b.append(up(.8, f'<text x="40" y="300" font-size="30" font-weight="500" letter-spacing="-.8" fill="{c["text"]}">{e(HERO["now"])}</text>'))
    px, n = 40 + now_w + 4, len(HERO["rotating"])
    rot = []
    for k, word in enumerate(HERO["rotating"]):
        ww = measure(word, 28, 700, spacing=-0.6) + 28
        a0, a1, a2, a3 = k * 100 / n, k * 100 / n + 3, (k + 1) * 100 / n - 3, (k + 1) * 100 / n
        css.append(f"@keyframes w{k}{{0%,{a0:.1f}%{{opacity:0;transform:translateY(44px)}}"
                   f"{a1:.1f}%,{a2:.1f}%{{opacity:1;transform:none}}"
                   f"{a3:.1f}%,100%{{opacity:0;transform:translateY(-44px)}}}}")
        rot.append(f'<g style="opacity:{1 if k == 0 else 0};animation:w{k} {n * 2.4:.1f}s {EASE} 1.4s infinite">'
                   f'<rect x="{px:.1f}" y="268" width="{ww:.1f}" height="46" rx="10" fill="{c["lime"]}"/>'
                   f'<text x="{px + 14:.1f}" y="301" font-size="28" font-weight="700" letter-spacing="-.6" fill="{c["onlime"]}">{e(word)}</text></g>')
    b.append(up(.9, f'<g clip-path="url(#r)">{"".join(rot)}</g>'))

    b.append(up(1.05, f'<text x="40" y="358" class="m" font-size="12" font-weight="500" letter-spacing="1.6" fill="{c["faint"]}">{e(HERO["roles"])}</text>'))

    # spinning badge
    b.append(up(.6, f'<g style="transform-box:view-box;transform-origin:{bx}px {by}px;animation:spin 18s linear infinite">'
                    f'<text class="m" font-size="12.5" font-weight="600" fill="{c["text"]}">'
                    f'<textPath href="#ring" textLength="{2 * math.pi * br - 4:.1f}" lengthAdjust="spacing">{e(HERO["badge"])}</textPath></text></g>'
                    f'<circle cx="{bx}" cy="{by}" r="48" fill="none" stroke="{c["border"]}"/>'))
    b.append(arrow(bx, by, 36, c["lime"], c["onlime"], d=.7))

    # ticker band
    ty, th = H - 56, 56
    seq, x = [], 0.0
    for item in HERO["ticker"]:
        seq.append(f'<text x="{x:.1f}" y="{ty + 35}" font-size="19" font-weight="700" letter-spacing="1" fill="{c["onlime"]}">{e(item)}</text>')
        x += measure(item, 19, 700, spacing=1) + 22
        seq.append(star(x + 9, ty + 28, 9, c["onlime"]))
        x += 40
    S = x
    css.append(f"@keyframes tick{{to{{transform:translateX(-{S:.1f}px)}}}}")
    band = "".join(f'<g transform="translate({S * i:.1f} 0)">{"".join(seq)}</g>' for i in range(3))
    b.append(f'<rect x="0" y="{ty}" width="{W}" height="{th}" fill="{c["lime"]}"/>'
             f'<g transform="translate(24 0)"><g style="animation:tick 26s linear infinite">{band}</g></g>')
    b.append("</g>")
    b.append(f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="24" fill="none" stroke="{c["border"]}"/>')
    label = ("I'm Marsley. I love building. Currently building Edyfra, Agent Preflight, at Codechi, always. "
             "Frontend developer at Codechi, founder of Edyfra. Nairobi, Kenya.")
    return svg(W, H, label, "".join(css), "".join(b))


def section(c, num, title, note):
    W, H = 880, 112
    tw = 70 + measure(title, 52, 800, spacing=-2.2)
    b = [up(0, f'<rect x="0" y="32" width="54" height="36" rx="9" fill="{c["lime"]}"/>'
               f'<text x="27" y="56" text-anchor="middle" class="m" font-size="15" font-weight="700" fill="{c["onlime"]}">{num}</text>'),
         up(.08, f'<text x="68" y="70" font-size="52" font-weight="800" letter-spacing="-2.2" fill="{c["text"]}">{e(title)}</text>'),
         up(.16, f'<text x="{W}" y="66" text-anchor="end" class="m" font-size="13" letter-spacing="1" fill="{c["faint"]}">{e(note)}</text>'),
         f'<path d="M0 98.5H{W}" stroke="{c["border"]}"/>',
         f'<path d="M0 98.5H{tw:.0f}" stroke="{c["lime"]}" stroke-width="3" '
         f'style="--len:{tw:.0f};stroke-dasharray:{tw:.0f};animation:draw 1.2s {EASE} .3s both"/>']
    return svg(W, H, f"{num}. {title}", "", "".join(b))


def chips(c, items, x, y, size=13, h=32):
    out = []
    for it in items:
        w = measure(it, size, 500, mono=True) + 26
        out.append(f'<rect x="{x + .5:.1f}" y="{y + .5}" width="{w - 1:.1f}" height="{h - 1}" rx="{h / 2}" fill="none" stroke="{c["border"]}"/>'
                   f'<text x="{x + w / 2:.1f}" y="{y + h / 2 + size * .36:.1f}" text-anchor="middle" class="m" font-size="{size}" font-weight="500" fill="{c["text"]}">{e(it)}</text>')
        x += w + 8
    return "".join(out)


def major_card(c, p):
    W, H = 640, 400
    b = [f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="20" fill="{c["panel"]}" stroke="{c["border"]}"/>']
    b.append(up(0, f'<text x="32" y="100" font-size="90" font-weight="800" letter-spacing="-4" fill="none" '
                   f'stroke="{c["num"]}" stroke-width="1.6">{p["num"]}</text>'))
    rw = measure(p["role"], 12, 500, mono=True, spacing=1.4) + 28
    b.append(up(.05, f'<rect x="{W - 34 - rw:.1f}" y="40.5" width="{rw:.1f}" height="30" rx="15" fill="none" stroke="{c["border"]}"/>'
                     f'<text x="{W - 34 - rw / 2:.1f}" y="60" text-anchor="middle" class="m" font-size="12" font-weight="500" letter-spacing="1.4" fill="{c["muted"]}">{e(p["role"])}</text>'))
    b.append(up(.1, f'<text x="36" y="148" class="m" font-size="13" font-weight="600" letter-spacing="2.4" fill="{c["acc"]}">{e(p["cat"])}</text>'))
    b.append(up(.15, f'<text x="33" y="204" font-size="54" font-weight="800" letter-spacing="-2.4" fill="{c["text"]}">{e(p["name"])}</text>'))
    lines = wrap(p["desc"], 18, W - 72)
    b.append(up(.2, "".join(f'<text x="36" y="{240 + i * 25}" font-size="18" fill="{c["muted"]}">{e(l)}</text>'
                            for i, l in enumerate(lines[:4]))))
    b.append(up(.25, chips(c, p["chips"], 36, 338)))
    b.append(arrow(W - 62, H - 60, 26, c["lime"], c["onlime"], d=.3))
    return svg(W, H, f'{p["name"]}. {p["role"]}. {p["desc"]} Built with {", ".join(p["chips"])}. {p["link"]}', "", "".join(b))


def other_card(c, p):
    W, H = 420, 270
    b = [f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="18" fill="{c["panel"]}" stroke="{c["border"]}"/>']
    b.append(up(0, f'<text x="28" y="48" class="m" font-size="12" font-weight="600" letter-spacing="2" fill="{c["acc"]}">{e(p["role"])}</text>'))
    b.append(up(.06, f'<text x="26" y="104" font-size="44" font-weight="800" letter-spacing="-1.8" fill="{c["text"]}">{e(p["name"])}</text>'))
    lines = wrap(p["desc"], 18, W - 56)
    b.append(up(.12, "".join(f'<text x="28" y="{142 + i * 25}" font-size="18" fill="{c["muted"]}">{e(l)}</text>'
                             for i, l in enumerate(lines[:3]))))
    b.append(up(.18, f'<text x="28" y="{H - 30}" class="m" font-size="14" font-weight="500" fill="{c["text"]}">{e(p["link"])}</text>'))
    b.append(arrow(W - 44, H - 36, 18, c["lime"], c["onlime"], d=.2))
    return svg(W, H, f'{p["name"]}. {p["role"]}. {p["desc"]} {p["link"]}', "", "".join(b))


def cta(c):
    W, H = 880, 230
    big = 78.0  # shrink the big line until it clears the arrow
    while measure(CTA["big"], big, 800, spacing=-big * .045) > W - 44 - 200:
        big -= 1
    b = [f'<rect width="{W}" height="{H}" rx="24" fill="{c["lime"]}"/>',
         up(0, f'<text x="44" y="62" class="m" font-size="13" font-weight="600" letter-spacing="2.4" fill="{c["onlime"]}" opacity=".7">{e(CTA["kicker"])}</text>'),
         up(.08, f'<text x="40" y="146" font-size="{big:.0f}" font-weight="800" letter-spacing="{-big * .045:.1f}" fill="{c["onlime"]}">{e(CTA["big"])}</text>'),
         up(.16, f'<text x="44" y="190" font-size="20" font-weight="500" fill="{c["onlime"]}" opacity=".75">{e(CTA["sub"])}</text>'),
         arrow(W - 96, 118, 52, c["onlime"], c["lime"], d=.2)]
    return svg(W, H, f'{CTA["kicker"]} {CTA["big"]}. {CTA["sub"]}', "", "".join(b))


def arch(c):
    W, H = 880, 404
    body, css = [], ["@keyframes flow{to{stroke-dashoffset:-20}}"]
    flow = f'stroke="{c["faint"]}" stroke-width="1.4" fill="none" stroke-dasharray="4 6" style="animation:flow 1.2s linear infinite"'

    def box(x, y, w, h, title, lines, accent=None, d=0.0):
        acc = (f'<rect x="{x + 16}" y="{y + 19}" width="8" height="8" rx="2" fill="{c[accent]}"/>' if accent else "")
        tx = x + (32 if accent else 16)
        sub = "".join(f'<text x="{x + 16}" y="{y + 46 + k * 18}" class="m" font-size="11.5" fill="{c["muted"]}">{e(s)}</text>'
                      for k, s in enumerate(lines))
        return up(d, f'<rect x="{x + .5}" y="{y + .5}" width="{w - 1}" height="{h - 1}" rx="10" fill="{c["panel"]}" stroke="{c["border"]}"/>'
                     f'{acc}<text x="{tx}" y="{y + 28}" font-size="15" font-weight="700" fill="{c["text"]}">{e(title)}</text>{sub}')

    sy, sh, gap, sx, sw = 20, 58, 14, 556, 296
    mid = sy + (5 * sh + 4 * gap) / 2
    ax, aw, ah = 0, 176, 74
    bx, bw, bh = 252, 220, 120
    body.append(f'<path d="M{ax + aw} {mid}H{bx}" {flow}/>')
    for i in range(len(ARCH_SERVICES)):
        cy = sy + i * (sh + gap) + sh / 2
        body.append(f'<path d="M{bx + bw} {mid}C{bx + bw + 44} {mid} {sx - 44} {cy} {sx} {cy}" {flow}/>')
    y1, y2 = sy + sh / 2, sy + (sh + gap) + sh / 2
    body.append(f'<path d="M{sx + sw} {y2}C{sx + sw + 24} {y2} {sx + sw + 24} {y1} {sx + sw} {y1}" {flow}/>')
    body.append(box(ax, mid - ah / 2, aw, ah, ARCH_CLIENT[0], [ARCH_CLIENT[1]], d=0.1))
    body.append(box(bx, mid - bh / 2, bw, bh, ARCH_APP[0], ARCH_APP[1], accent="lime", d=0.2))
    for i, (t, dtl, col) in enumerate(ARCH_SERVICES):
        body.append(box(sx, sy + i * (sh + gap), sw, sh, t, [dtl], accent=col, d=0.3 + i * 0.08))
    body.append(f'<text x="0" y="{H - 6}" class="m" font-size="11" fill="{c["faint"]}">'
                f'edyfra / architecture · dashed lines are requests between services</text>')
    label = ("Edyfra architecture: students and tutors use a Next.js app on Vercel with Prisma, Resend and Web Push. "
             "It talks to Supabase (Postgres, Auth, row-level security), a FastAPI service on Railway for tutor "
             "matching and AI agents, Upstash Redis for rate limiting, Stream for video study rooms and chat, and "
             "M-Pesa Daraja for STK push payments with a callback route.")
    return svg(W, H, label, "".join(css), "".join(body))


def stack(c):
    W, colw, pad = 880, 280, 20
    body, k, y = [], 0, 0
    for row in (STACK[:3], STACK[3:]):
        row_h = 0
        for ci, (label, items) in enumerate(row):
            x0 = ci * (colw + pad)
            body.append(f'<rect x="{x0}" y="{y + 3}" width="8" height="8" rx="2" fill="{c["lime"]}"/>'
                        f'<text x="{x0 + 16}" y="{y + 12}" class="m" font-size="11" font-weight="600" letter-spacing="1.6" fill="{c["muted"]}">{e(label)}</text>')
            cx, cy = x0, y + 26
            for it in items:
                w = measure(it, 13, 500, mono=True) + 26
                if cx + w > x0 + colw:
                    cx, cy = x0, cy + 40
                body.append(f'<g style="animation:up .5s {EASE} {0.05 + k * 0.035:.2f}s both">'
                            f'<rect x="{cx + .5:.1f}" y="{cy + .5}" width="{w - 1:.1f}" height="31" rx="15.5" fill="{c["panel"]}" stroke="{c["border"]}"/>'
                            f'<text x="{cx + w / 2:.1f}" y="{cy + 20.5}" text-anchor="middle" class="m" font-size="13" font-weight="500" fill="{c["text"]}">{e(it)}</text></g>')
                cx += w + 8
                k += 1
            row_h = max(row_h, cy + 32 - y)
        y += row_h + 34
    H = int(y - 34 + 2)
    label = "Stack. " + ". ".join(f"{l.title()}: {', '.join(i)}" for l, i in STACK)
    return svg(W, H, label, "", "".join(body))


def preflight(c):
    W, H = 560, 350
    body = [window(0, 0, W, H, "~/my-app", c)]
    x0, y = 22, 68
    body.append(f'<text x="{x0}" y="{y}" class="m" font-size="14.5" xml:space="preserve">'
                f'<tspan fill="{c["prompt"]}">$</tspan><tspan fill="{c["text"]}"> npx @preflight-agent/cli scan</tspan></text>')
    y += 30
    t = 0.6
    for ind, mark, txt, col in PREFLIGHT:
        if txt:
            mx = x0 + ind * 18
            icon = ""
            if mark == "x":
                icon = f'<path d="M{mx + 1} {y - 10}l8 8m0 -8l-8 8" stroke="{c["red"]}" stroke-width="2" stroke-linecap="round"/>'
            elif mark == "ok":
                icon = (f'<path d="M{mx} {y - 5}l3.5 3.5l6.5 -8" stroke="{c["prompt"]}" stroke-width="2" fill="none" '
                        'stroke-linecap="round" stroke-linejoin="round"/>')
            tx = mx + (18 if mark else 0)
            word, _, rest = txt.partition("  ")
            if rest and word.isupper():
                sev = c["red"] if word == "CRITICAL" else c["amber"]
                inner = f'<tspan fill="{sev}" font-weight="700">{e(word)}</tspan><tspan fill="{c[col]}">  {e(rest)}</tspan>'
            else:
                bold = ' font-weight="700"' if (col == "text" and not ind) else ""
                inner = f'<tspan fill="{c[col]}"{bold}>{e(txt)}</tspan>'
            body.append(f'<g style="animation:in .2s {t:.2f}s both">{icon}<text x="{tx}" y="{y}" class="m" '
                        f'font-size="14" xml:space="preserve">{inner}</text></g>')
            t += 0.28
        y += 23
    label = ("Agent Preflight scanning a project: flags a service role key with a public prefix, a table with no RLS "
             "and a payment webhook that skips its signature check, then reports 3 issues to fix before deploy.")
    return svg(W, H, label, "", "".join(body))


# ---------------------------------------------------------------- BUILD

def jobs():
    yield "hero", hero
    for name, (n, t, note) in SECTIONS.items():
        yield f"section-{name}", lambda c, n=n, t=t, note=note: section(c, n, t, note)
    for name, p in MAJOR.items():
        yield f"card-{name}", lambda c, p=p: major_card(c, p)
    for name, p in OTHER.items():
        yield f"card-{name}", lambda c, p=p: other_card(c, p)
    yield "cta", cta
    yield "edyfra-arch", arch
    yield "stack", stack
    yield "preflight", preflight


if __name__ == "__main__":
    for name, fn in jobs():
        for theme, colours in THEMES.items():
            (OUT / f"{name}-{theme}.svg").write_text(fn(colours), encoding="utf-8")
        print("wrote", name)
