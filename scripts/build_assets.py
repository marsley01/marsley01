"""Builds the README's SVGs in a light and a dark version.

Run from the repo root:  python scripts/build_assets.py
Edit the text in the CONTENT section below, then re-run.
"""
from pathlib import Path
from html import escape

OUT = Path(__file__).resolve().parent.parent / "assets"

THEMES = {
    "dark": dict(panel="#161b22", inset="#0d1117", border="#30363d", text="#e6edf3",
                 muted="#8b949e", faint="#6e7681", green="#3fb950", blue="#58a6ff",
                 amber="#d29922", red="#f85149", purple="#bc8cff"),
    "light": dict(panel="#f6f8fa", inset="#ffffff", border="#d0d7de", text="#1f2328",
                  muted="#59636e", faint="#818b98", green="#1a7f37", blue="#0969da",
                  amber="#9a6700", red="#cf222e", purple="#8250df"),
}

SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"


def e(s):
    return escape(str(s), quote=True)


def svg(w, h, label, css, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img" aria-label="{e(label)}"><style>'
            f"text{{font-family:{SANS}}}.m{{font-family:{MONO}}}"
            "@keyframes in{from{opacity:0}to{opacity:1}}"
            "@keyframes up{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}"
            "@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}"
            f"{css}</style>{body}</svg>")


def window(x, y, w, h, title, c):
    """A panel with a terminal-style title bar."""
    dots = "".join(f'<circle cx="{x + 18 + i * 16}" cy="{y + 17}" r="5" fill="{col}" opacity=".85"/>'
                   for i, col in enumerate((c["red"], c["amber"], c["green"])))
    return (f'<rect x="{x + .5}" y="{y + .5}" width="{w - 1}" height="{h - 1}" rx="10" fill="{c["inset"]}" stroke="{c["border"]}"/>'
            f'<path d="M{x + .5} {y + 34}h{w - 1}" stroke="{c["border"]}"/>'
            f'<path d="M{x + 10.5} {y + .5}h{w - 21}a10 10 0 0 1 10 10v23.5h{-(w - 1)}v-23.5a10 10 0 0 1 10-10z" fill="{c["panel"]}"/>'
            f'{dots}<text x="{x + w / 2}" y="{y + 21}" text-anchor="middle" class="m" font-size="12" fill="{c["muted"]}">{e(title)}</text>')


# ---------------------------------------------------------------- CONTENT

HEADER_LINES = [
    ("cmd", "whoami"),
    ("out", [("I'm Marsley.", "text", True), (" I love building.", "muted", False)]),
    ("cmd", "cat status.txt"),
    ("out", [("currently building. ", "text", False), ("always building.", "green", False)]),
    ("cmd", "ls ~/projects"),
    ("out", [("edyfra/ preflight/ codechi/ trivo/ munchify/ cyzora/", "blue", False)]),
]

STATUS_ROWS = [
    ("BUILDING", "Edyfra · Agent Preflight"),
    ("WORK", "Frontend developer, Codechi"),
    ("BASED IN", "Nairobi · GMT+3"),
    ("WRITES", "TypeScript · Python · SQL"),
    ("MORE", "marsleymash.space"),
]

ARCH_CLIENT = ("Students & tutors", "browser · PWA")
ARCH_APP = ("Next.js app", ["Vercel · App Router", "Prisma ORM", "Resend · Web Push"])
ARCH_SERVICES = [  # (title, detail, colour key)
    ("Supabase", "Postgres · Auth · row-level security", "green"),
    ("FastAPI service", "Railway · tutor matching · AI agents", "blue"),
    ("Upstash Redis", "rate limiting on API routes", "red"),
    ("Stream", "video study rooms · chat", "purple"),
    ("M-Pesa Daraja", "STK push → callback route", "amber"),
]

STACK = [
    ("LANGUAGES", ["TypeScript", "Python", "SQL", "JavaScript"]),
    ("FRONTEND", ["Next.js", "React", "Tailwind CSS", "Framer Motion", "GSAP", "Three.js"]),
    ("BACKEND", ["Node.js", "FastAPI", "Prisma", "Zod", "REST + webhooks"]),
    ("DATA", ["PostgreSQL", "Supabase", "Redis", "RLS policies"]),
    ("PAYMENTS & MESSAGING", ["M-Pesa Daraja", "Stream", "Resend", "Web Push"]),
    ("INFRA", ["Vercel", "Cloudflare Workers", "Railway", "GitHub Actions", "Linux"]),
]

PREFLIGHT = [  # (indent, mark, mark colour, text, text colour)
    (0, "", "", "Agent Preflight v0.2 · pre-deploy scan", "muted"),
    (0, "", "", "", ""),
    (0, "", "", "Secrets", "text"),
    (1, "✗", "red", "HIGH  service role key has a public prefix", "text"),
    (1, "✓", "green", ".env is gitignored", "muted"),
    (0, "", "", "Database & RLS", "text"),
    (1, "✗", "red", "CRITICAL  table profiles has no RLS", "text"),
    (0, "", "", "Payments", "text"),
    (1, "✗", "red", "CRITICAL  webhook skips signature check", "text"),
    (0, "", "", "", ""),
    (0, "", "", "3 issues to fix before you deploy", "amber"),
]

# ---------------------------------------------------------------- BUILDERS

CW = 8.4  # assumed width of one monospace character at 14px


def header(c):
    W, H, TW = 880, 300, 568
    body = [window(0, 0, TW, H, "mash@nairobi: ~", c)]
    css = []
    x0, y, lh = 22, 68, 30
    px = x0 + len("mash@nairobi:~$ ") * CW
    t = 0.5

    def prompt(y):
        return (f'<text x="{x0}" y="{y}" class="m" font-size="14" textLength="{15 * CW:.1f}">'
                f'<tspan fill="{c["green"]}">mash@nairobi</tspan><tspan fill="{c["text"]}">:</tspan>'
                f'<tspan fill="{c["blue"]}">~</tspan><tspan fill="{c["text"]}">$</tspan></text>')

    for i, (kind, val) in enumerate(HEADER_LINES):
        if kind == "cmd":
            n = len(val)
            dur = n * 0.07
            wpx = n * CW
            css.append(f"@keyframes t{i}{{from{{transform:none}}to{{transform:translateX({wpx:.1f}px)}}}}"
                       f"@keyframes h{i}{{0%,99%{{opacity:1}}100%{{opacity:0}}}}")
            body.append(
                f'<g style="animation:in .15s {t:.2f}s both">{prompt(y)}'
                f'<text x="{px:.1f}" y="{y}" class="m" font-size="14" fill="{c["text"]}" textLength="{wpx:.1f}">{e(val)}</text></g>'
                # cover that slides right to "type" the command, with the cursor on its left edge
                f'<g style="opacity:0;animation:t{i} {dur:.2f}s steps({n}) {t + .35:.2f}s both,h{i} {t + .35 + dur + .05:.2f}s linear both">'
                f'<rect x="{px - 1:.1f}" y="{y - 16}" width="{wpx + 40:.1f}" height="22" fill="{c["inset"]}"/>'
                f'<rect x="{px:.1f}" y="{y - 14}" width="8" height="18" fill="{c["text"]}" opacity=".8"/></g>')
            t += .35 + dur + .25
        else:
            spans = "".join(f'<tspan fill="{c[col]}"{" font-weight=\"600\"" if bold else ""}>{e(s)}</tspan>'
                            for s, col, bold in val)
            body.append(f'<text x="{x0}" y="{y}" class="m" font-size="14" xml:space="preserve" '
                        f'style="animation:in .2s {t:.2f}s both">{spans}</text>')
            t += .35
        y += lh
    body.append(f'<g style="animation:in .15s {t:.2f}s both">{prompt(y)}'
                f'<rect x="{px:.1f}" y="{y - 14}" width="8" height="18" fill="{c["text"]}" opacity=".8" '
                f'style="animation:blink 1.1s step-end {t:.2f}s infinite"/></g>')

    # status panel
    sx, sw = TW + 16, W - TW - 16
    body.append(window(sx, 0, sw, H, "status", c))
    ry = 66
    for j, (k, v) in enumerate(STATUS_ROWS):
        d = 0.3 + j * 0.12
        dot = ""
        if j == 0:
            dot = (f'<circle cx="{sx + sw - 26}" cy="{ry - 4}" r="4" fill="{c["green"]}"/>'
                   f'<circle cx="{sx + sw - 26}" cy="{ry - 4}" r="4" fill="none" stroke="{c["green"]}" '
                   f'style="transform-box:fill-box;transform-origin:center;animation:ping 2.4s ease-out infinite"/>')
        body.append(f'<g style="animation:up .5s cubic-bezier(.16,1,.3,1) {d:.2f}s both">'
                    f'<text x="{sx + 20}" y="{ry}" class="m" font-size="10.5" letter-spacing="1.2" fill="{c["faint"]}">{e(k)}</text>'
                    f'<text x="{sx + 20}" y="{ry + 20}" font-size="14.5" fill="{c["text"]}">{e(v)}</text>{dot}</g>')
        if j < len(STATUS_ROWS) - 1:
            body.append(f'<path d="M{sx + 20} {ry + 32.5}h{sw - 40}" stroke="{c["border"]}" stroke-dasharray="2 4"/>')
        ry += 46
    css.append("@keyframes ping{0%{opacity:.8;transform:scale(1)}80%,100%{opacity:0;transform:scale(2.6)}}")
    label = ("I'm Marsley. I love building. Currently building, always building. Projects: Edyfra, Agent Preflight, "
             "Codechi, Trivo Kenya, Munchify, Cyzora. Frontend developer at Codechi, based in Nairobi.")
    return svg(W, H, label, "".join(css), "".join(body))


def arch(c):
    W, H = 880, 404
    body, css = [], ["@keyframes flow{to{stroke-dashoffset:-20}}"]
    flow = f'stroke="{c["faint"]}" stroke-width="1.4" fill="none" stroke-dasharray="4 6" style="animation:flow 1.2s linear infinite"'

    def box(x, y, w, h, title, lines, accent=None, d=0.0):
        acc = (f'<rect x="{x + 16}" y="{y + 19}" width="8" height="8" rx="2" fill="{c[accent]}"/>' if accent else "")
        tx = x + (32 if accent else 16)
        sub = "".join(f'<text x="{x + 16}" y="{y + 46 + k * 18}" class="m" font-size="11.5" fill="{c["muted"]}">{e(s)}</text>'
                      for k, s in enumerate(lines))
        return (f'<g style="animation:up .5s cubic-bezier(.16,1,.3,1) {d:.2f}s both">'
                f'<rect x="{x + .5}" y="{y + .5}" width="{w - 1}" height="{h - 1}" rx="8" fill="{c["panel"]}" stroke="{c["border"]}"/>'
                f'{acc}<text x="{tx}" y="{y + 28}" font-size="14.5" font-weight="600" fill="{c["text"]}">{e(title)}</text>{sub}</g>')

    sy, sh, gap, sx, sw = 20, 58, 14, 556, 296
    mid = sy + (5 * sh + 4 * gap) / 2
    ax, aw, ah = 0, 176, 74
    bx, bw, bh = 252, 220, 120

    edges = [f'<path d="M{ax + aw} {mid}H{bx}" {flow}/>']
    for i in range(len(ARCH_SERVICES)):
        cy = sy + i * (sh + gap) + sh / 2
        edges.append(f'<path d="M{bx + bw} {mid}C{bx + bw + 44} {mid} {sx - 44} {cy} {sx} {cy}" {flow}/>')
    # FastAPI service reads and writes the same Postgres
    y1, y2 = sy + sh / 2, sy + (sh + gap) + sh / 2
    edges.append(f'<path d="M{sx + sw} {y2}C{sx + sw + 24} {y2} {sx + sw + 24} {y1} {sx + sw} {y1}" {flow}/>')
    body += edges

    body.append(box(ax, mid - ah / 2, aw, ah, ARCH_CLIENT[0], [ARCH_CLIENT[1]], d=0.1))
    body.append(box(bx, mid - bh / 2, bw, bh, ARCH_APP[0], ARCH_APP[1], accent="text", d=0.2))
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
    body, k = [], 0
    rows = [STACK[:3], STACK[3:]]
    y = 0
    for row in rows:
        row_h = 0
        for ci, (label, items) in enumerate(row):
            x0 = ci * (colw + pad)
            parts = [f'<text x="{x0}" y="{y + 12}" class="m" font-size="10.5" letter-spacing="1.2" fill="{c["faint"]}">{e(label)}</text>']
            cx, cy = x0, y + 26
            for it in items:
                w = len(it) * 7.3 + 22
                if cx + w > x0 + colw:
                    cx, cy = x0, cy + 36
                parts.append(f'<g style="animation:up .45s cubic-bezier(.16,1,.3,1) {0.05 + k * 0.04:.2f}s both">'
                             f'<rect x="{cx + .5}" y="{cy + .5}" width="{w - 1:.1f}" height="27" rx="6" fill="{c["panel"]}" stroke="{c["border"]}"/>'
                             f'<text x="{cx + w / 2:.1f}" y="{cy + 18.5}" text-anchor="middle" class="m" font-size="12" fill="{c["text"]}">{e(it)}</text></g>')
                cx += w + 8
                k += 1
            body += parts
            row_h = max(row_h, cy + 28 - y)
        y += row_h + 30
    H = int(y - 30 + 2)
    label = "Stack. " + ". ".join(f"{l.title()}: {', '.join(i)}" for l, i in STACK)
    return svg(W, H, label, "", "".join(body))


def preflight(c):
    W, H = 560, 350
    body = [window(0, 0, W, H, "~/my-app", c)]
    x0, y = 20, 64
    body.append(f'<text x="{x0}" y="{y}" class="m" font-size="14.5" xml:space="preserve">'
                f'<tspan fill="{c["green"]}">$</tspan><tspan fill="{c["text"]}"> npx @preflight-agent/cli scan</tspan></text>')
    y += 30
    t = 0.6
    for ind, mark, mcol, txt, tcol in PREFLIGHT:
        if txt:
            mx = x0 + ind * 18
            m = f'<tspan fill="{c[mcol]}">{e(mark)} </tspan>' if mark else ""
            word, _, rest = txt.partition("  ")
            if rest and word.isupper():
                sev = c["red"] if word == "CRITICAL" else c["amber"]
                inner = f'<tspan fill="{sev}" font-weight="600">{e(word)}</tspan><tspan fill="{c[tcol]}">  {e(rest)}</tspan>'
            else:
                inner = f'<tspan fill="{c[tcol]}"{" font-weight=\"600\"" if (tcol == "text" and not ind) else ""}>{e(txt)}</tspan>'
            body.append(f'<text x="{mx}" y="{y}" class="m" font-size="14.5" xml:space="preserve" '
                        f'style="animation:in .2s {t:.2f}s both">{m}{inner}</text>')
            t += 0.28
        y += 23
    label = ("Agent Preflight scanning a project: flags a service role key with a public prefix, a table with no RLS "
             "and a payment webhook that skips its signature check, then reports 3 issues to fix before deploy.")
    return svg(W, H, label, "", "".join(body))


if __name__ == "__main__":
    for name, fn in (("header", header), ("edyfra-arch", arch), ("stack", stack), ("preflight", preflight)):
        for theme, colours in THEMES.items():
            path = OUT / f"{name}-{theme}.svg"
            path.write_text(fn(colours), encoding="utf-8")
            print("wrote", path.relative_to(OUT.parent))
