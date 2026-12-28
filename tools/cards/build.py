#!/usr/bin/env python3
"""Draw the profile cards in cards/ from tools/cards/data.json. Standard library only."""
import base64, html, json, re
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent.parent / "cards"
DATA = json.loads((HERE / "data.json").read_text(encoding="utf-8"))
METRICS = json.loads((HERE / "fonts" / "metrics.json").read_text(encoding="utf-8"))

# Colours from esmaileldeeb.vercel.app
DEEP, PANEL, LINE = "#071b1d", "#0a2a2d", "#1b4a4d"
WORLD, BONE, MUTE, COPPER, STEEL, GOLD = "#0a4247", "#f1e7d4", "#93aaa8", "#f0813c", "#5d8583", "#e8b04e"

esc = lambda s: html.escape(str(s), quote=True)
b64 = lambda p: base64.b64encode(p.read_bytes()).decode()
image = lambda n: "data:image/webp;base64," + b64(HERE / "img" / f"{n}.webp")
width = lambda s, font, size: sum(METRICS[font].get(c, .6) for c in s) * size


def fonts(*names):
    return "".join(f"@font-face{{font-family:{n};src:url(data:font/woff2;base64,{b64(HERE / 'fonts' / (n + '.woff2'))})}}" for n in names)


def text(x, y, s, size=14, font="text", fill=BONE, anchor="start", extra=""):
    return f'<text x="{x}" y="{y}" font-family="{font},sans-serif" font-size="{size}" fill="{fill}" text-anchor="{anchor}" {extra}>{esc(s)}</text>'


def card(name, w, h, label, body, css="", bg=PANEL, defs="", frame=True):
    edge = f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="18" fill="none" stroke="{LINE}"/>' if frame else ""
    back = f'<rect width="{w}" height="{h}" rx="18" fill="{bg}"/>' if frame else ""
    still = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
    (OUT / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}">'
        f'<style>{fonts("display", "bold", "text")}{css}{still}</style><defs><clipPath id="c"><rect width="{w}" height="{h}" rx="{18 if frame else 0}"/></clipPath>{defs}</defs>'
        f'{back}<g clip-path="url(#c)">{body}</g>{edge}</svg>\n', encoding="utf-8")


def wolf(x, y, size):
    s = (HERE / "img" / "wolf.svg").read_text(encoding="utf-8")
    inner = re.search(r"<svg[^>]*>(.*)</svg>", s, re.S)[1]
    return f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="26 14 460 482">{inner}</svg>'


def heading(s, x=28, y=42):
    return text(x, y, s, 19, "display") + f'<rect x="{x}" y="{y + 11}" width="26" height="3" rx="1.5" fill="{COPPER}"/>'


def hero():
    n = 12
    dogs = "".join(f'<image class="f" style="animation-delay:{i * 1.2 / n:.2f}s" href="{image(f"dog{i:02d}")}" x="432" y="-4" width="408" height="285"/>' for i in range(1, n))
    first = f'<image href="{image("dog00")}" x="432" y="-4" width="408" height="285"/>'
    css = f".f{{opacity:0;animation:s 1.2s steps(1) infinite}}@keyframes s{{0%{{opacity:1}}{100 / n:.3f}%{{opacity:0}}}}"
    # frame 0 shows whenever no other frame does, so the loop also works with motion turned off
    traces = "M0 252H120L140 232H262L280 250H420M0 24H60L76 40"
    body = (f'<g mask="url(#m)">{first}{dogs}</g><path d="{traces}" fill="none" stroke="{COPPER}" stroke-opacity=".28" stroke-width="1.5"/>'
            f'<circle cx="423" cy="250" r="3" fill="none" stroke="{COPPER}" stroke-opacity=".5" stroke-width="1.5"/>'
            + wolf(32, 40, 40) + text(82, 66, "@Esmaileldeeb", 14, fill="#a9c4c1")
            + text(32, 122, "Esmail Eldeeb", 41, "display") + text(32, 154, "Robots, from the first sketch to the last servo.", 16, "bold", COPPER)
            + text(32, 184, "I design the frame, the circuit board, the firmware and", 14, fill="#dbe3d8")
            + text(32, 204, "the software, then make the whole thing move.", 14, fill="#dbe3d8"))
    defs = ('<linearGradient id="g"><stop offset=".02" stop-color="#000"/><stop offset=".16" stop-color="#fff"/></linearGradient>'
            '<mask id="m" maskUnits="userSpaceOnUse" x="432" y="-4" width="408" height="285"><rect x="432" y="-4" width="408" height="285" fill="url(#g)"/></mask>')
    card("hero", 840, 272, "Esmail Eldeeb. Robots, from the first sketch to the last servo. I design the frame, the circuit board, the firmware and the software, then make the whole thing move.", body, css, WORLD, defs)


def chip(slug, label, primary=False):
    w = round(width(label, "bold", 14) + 56)
    fill, ink = (COPPER, "#1c0d04") if primary else (PANEL, BONE)
    ring = "" if primary else f'<rect x=".5" y=".5" width="{w - 1}" height="37" rx="9" fill="none" stroke="{STEEL}"/>'
    body = f'<rect width="{w}" height="38" rx="9.5" fill="{fill}"/>{ring}' + text(20, 24, label, 14, "bold", ink) + f'<path d="M{w-27} 23.5l8-8m-6 0h6v6" fill="none" stroke="{ink}" stroke-width="1.6"/>'
    card(f"link-{slug}", w, 38, label, body, frame=False)


def stack():
    rows = [["C / C++", "ESP32", "Arduino", "Raspberry Pi", "KiCad", "EasyEDA", "Fusion 360", "OpenSCAD", "3D printing", "CNC"],
            ["Python", "JavaScript", "TypeScript", "React", "Three.js", "PySide6", "OpenCV", "TensorFlow", "Flask", "FastAPI", "MySQL"]]
    body, css = heading("Stack"), ""
    for r, items in enumerate(rows):
        y, x, parts = 78 + r * 52, 0, ""
        for t in items:
            w = round(width(t, "bold", 13.5) + 34)
            pins = "".join(f'<path d="M{x + p} {y - 4}v4M{x + p} {y + 34}v4"/>' for p in range(12, w - 6, 10))
            parts += f'<g stroke="{GOLD}" stroke-width="3">{pins}</g><rect x="{x}" y="{y}" width="{w}" height="34" rx="4" fill="{DEEP}" stroke="{LINE}"/><circle cx="{x + 8}" cy="{y + 8}" r="1.8" fill="{STEEL}"/>' + text(x + w / 2, y + 22, t, 13.5, "bold", BONE, "middle")
            x += w + 26
        trace = f'<path d="M0 {y + 17}H{x}" stroke="{COPPER}" stroke-opacity=".55" stroke-width="2"/>'
        css += f".r{r}{{animation:r{r} {38 + r * 6}s linear infinite}}@keyframes r{r}{{{'from' if r else 'to'}{{transform:translateX(-{x}px)}}}}"
        body += f'<g class="r{r}">{trace}{parts}<g transform="translate({x})">{trace}{parts}</g></g>'
    fade = f'<rect width="70" height="190" fill="url(#l)"/><rect x="770" width="70" height="190" fill="url(#q)"/>'
    stops = lambda a, b: f'<stop offset="0" stop-color="{PANEL}" stop-opacity="{a}"/><stop offset="1" stop-color="{PANEL}" stop-opacity="{b}"/>'
    moving = body.replace(heading("Stack"), "")
    card("stack", 840, 190, "Stack. " + ", ".join(rows[0] + rows[1]), moving + fade + heading("Stack"), css, defs=f'<linearGradient id="l">{stops(1, 0)}</linearGradient><linearGradient id="q">{stops(0, 1)}</linearGradient>')


def field():
    items = [("2nd", "IEEE Region 8 Humanitarian", "Hackathon 2026, Poland"), ("200+", "students taught robotics", "and embedded systems"),
             ("10+", "robotics competitions", "with student teams"), ("10", "Paradox kits designed,", "one per grade, 1 to 10")]
    body = heading("In the field")
    for i, (n, a, b) in enumerate(items):
        x = 28 + i * 202
        body += (f'<path d="M{x - 16} 76v70" stroke="{LINE}"/>' if i else "") + text(x, 104, n, 34, "display", COPPER if i == 0 else BONE) + text(x, 128, a, 13, fill=MUTE) + text(x, 145, b, 13, fill=MUTE)
    card("field", 840, 170, "In the field. " + ". ".join(" ".join(i) for i in items), body)


LANG = [COPPER, BONE, "#2f9aa0", GOLD, "#7fbb45", STEEL]


def languages():
    tot = {}
    for r in DATA["repos"]:
        for k, v in r["languages"].items():
            tot[k] = tot.get(k, 0) + v
    s, top = sum(tot.values()), sorted(tot.items(), key=lambda t: -t[1])
    rows = top[:5] + ([("Other", sum(v for _, v in top[5:]))] if len(top) > 5 else [])
    body, x = heading("Languages"), 28.0
    for (k, v), c in zip(rows, LANG):
        w = 356 * v / s
        body += f'<rect x="{x:.1f}" y="72" width="{max(w - 3, 2):.1f}" height="9" rx="2" fill="{c}"/>'
        x += w
    for i, ((k, v), c) in enumerate(zip(rows, LANG)):
        y = 109 + i * 23
        body += f'<rect x="28" y="{y - 9}" width="9" height="9" rx="2" fill="{c}"/>' + text(47, y, k, 14) + text(384, y, f"{100 * v / s:.1f}%", 13, fill=MUTE, anchor="end")
    n = sum(1 for r in DATA["repos"] if r["languages"])
    card("languages", 412, 262, "Languages. " + ", ".join(f"{k} {100 * v / s:.1f}%" for k, v in rows), body + text(28, 246, f"By code size across {n} public repos", 12, fill=STEEL))


def recent():
    repos = sorted((r for r in DATA["repos"] if r["name"].lower() != DATA["login"].lower()), key=lambda r: r["pushed_at"], reverse=True)[:4]
    body = heading("Recently pushed")
    for i, r in enumerate(repos):
        y, d = 88 + i * 45, date.fromisoformat(r["pushed_at"][:10])
        body += (f'<path d="M28 {y - 20}H384" stroke="{LINE}"/>' if i else "") + text(28, y, r["name"], 14, "bold") + text(28, y + 17, r["language"] or "", 12, fill=MUTE) + text(384, y, f"{d.day} {d:%b %Y}", 12, fill=MUTE, anchor="end")
    card("recent", 412, 262, "Recently pushed. " + ", ".join(r["name"] for r in repos), body)


def section(slug, title):
    body = text(2, 29, title, 23, "display") + f'<path d="M{width(title, "display", 23) + 24:.0f} 21H800L814 35H838" fill="none" stroke="{COPPER}" stroke-width="1.5"/><circle cx="836" cy="35" r="0" />'
    card(slug, 840, 44, title, body.replace('<circle cx="836" cy="35" r="0" />', ""), frame=False)


def project(slug, bg, img, box, kind, title, lines, tags, where, art=""):
    x, y, w, h = box
    pic = art or f'<image href="{image(img)}" x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice"/>'
    body = (pic + f'<rect y="200" width="412" height="40" fill="url(#g)"/><rect y="238" width="412" height="130" fill="{bg}"/>'
            + f'<rect x="16" y="16" width="{width(kind, "bold", 12.5) + 20:.0f}" height="26" rx="7" fill="{DEEP}" fill-opacity=".94"/>' + text(26, 33.5, kind, 12.5, "bold", "#ffd3b5") + text(24, 262, title, 21, "display")
            + "".join(text(24, 286 + i * 19, s, 14, fill="#e4e6da") for i, s in enumerate(lines)) + f'<path d="M24 323H388" stroke="#fff" stroke-opacity=".18"/>'
            + text(24, 346, tags, 12.5, fill="#c9d3cb") + text(374, 346, where, 12.5, "bold", BONE, "end") + f'<path d="M379 345l7-7m-5 0h5v5" fill="none" stroke="{BONE}" stroke-width="1.5"/>')
    card(f"project-{slug}", 412, 366, f"{title}. {' '.join(lines)} {tags}.", body, bg=bg, defs=f'<linearGradient id="g" x2="0" y2="1"><stop stop-color="{bg}" stop-opacity="0"/><stop offset="1" stop-color="{bg}"/></linearGradient>')


def vacuum():
    c = {"r": 74, "x": 206, "y": 138}
    beam = lambda a, l: f'<path class="b" d="M206 138L{206 - l * .38} {138 - l}A{l} {l} 0 0 1 {206 + l * .38} {138 - l}Z" transform="rotate({a} 206 138)" fill="{COPPER}" fill-opacity=".22"/>'
    us = lambda a: f'<g transform="rotate({a} 206 138)"><rect x="184" y="58" width="44" height="14" rx="3" fill="#1a5fa8"/><circle cx="196" cy="65" r="5" fill="#d7dde3"/><circle cx="216" cy="65" r="5" fill="#d7dde3"/></g>'
    return (beam(0, 130) + beam(90, 150) + beam(180, 110) + beam(-90, 150) + f'<ellipse cx="214" cy="148" rx="80" ry="78" fill="#000" fill-opacity=".28"/>'
            f'<circle cx="206" cy="138" r="78" fill="{BONE}"/><circle cx="206" cy="138" r="69" fill="#14292b"/>' + us(0) + us(90) + us(180) + us(-90)
            + '<rect x="122" y="128" width="16" height="44" rx="5" fill="#0b1415" transform="translate(-4 20)"/><rect x="278" y="148" width="16" height="44" rx="5" fill="#0b1415"/>'
            f'<rect x="184" y="98" width="44" height="42" rx="4" fill="#0d6a5c"/><rect x="194" y="104" width="24" height="17" rx="1" fill="#c9d0cd"/><rect x="184" y="148" width="44" height="26" rx="3" fill="#7a1d1d" stroke="{COPPER}"/>')


def bench():
    items = [("Neper's Eye", "114-part sensor board for heavy metals in crops"), ("EXOCARE", "Powered arm support for rehabilitation"),
             ("Voice-controlled rover", "Raspberry Pi 5, LiDAR and a camera"), ("ROV simulator", "3D pilot trainer for MATE ROV 2027"),
             ("8-bit CPU", "MARIE-style processor in Logisim-evolution"), ("NanoSonar", "Arduino distance meter with a live graph")]
    body = heading("On the bench")
    for i, (a, b) in enumerate(items):
        x, y = 28 + (i % 2) * 404, 88 + i // 2 * 48
        body += f'<circle cx="{x + 5}" cy="{y - 5}" r="4" fill="none" stroke="{COPPER}" stroke-width="2"/>' + text(x + 22, y, a, 15, "bold") + text(x + 22, y + 18, b, 13, fill=MUTE)
    card("bench", 840, 226, "On the bench. " + ". ".join(f"{a}: {b}" for a, b in items), body)


def contributions():
    cal = DATA.get("contributions")
    if not cal:
        return
    weeks, days = cal["weeks"], [d for w in cal["weeks"] for d in w]
    active, best = sum(1 for d in days if d["count"]), max(d["count"] for d in days)
    run = longest = 0
    for d in days:
        run = run + 1 if d["count"] else 0
        longest = max(longest, run)
    body = heading("Contributions") + text(28, 108, f'{cal["total"]:,}', 38, "display", COPPER)
    x = 28 + width(f'{cal["total"]:,}', "display", 38) + 14
    body += text(x, 92, "contributions", 14, "bold") + text(x, 109, "in the last year", 13, fill=MUTE)
    for i, (n, s) in enumerate([(longest, "longest streak"), (active, "active days"), (best, "busiest day")]):
        body += text(500 + i * 112, 94, n, 21, "display") + text(500 + i * 112, 111, s, 12.5, fill=MUTE)
    shades, step, last = ["#123b3e", "#8a4b28", "#c0652f", COPPER, "#ffc18f"], 784 / len(weeks), ""
    for i, w in enumerate(weeks):
        m = date.fromisoformat(w[0]["date"])
        if m.day <= 7 and i < len(weeks) - 2:
            body += text(f"{28 + i * step:.1f}", 146, f"{m:%b}", 12, fill=STEEL)
        for d in w:
            row, n = (date.fromisoformat(d["date"]).weekday() + 1) % 7, d["count"]
            lvl = 0 if not n else 1 + min(3, int(4 * (n - 1) / max(best, 4)))
            cx, cy = 34 + i * step, 162 + row * 14
            body += f'<circle cx="{cx:.1f}" cy="{cy}" r="{4.6 if n else 3.4}" fill="{shades[lvl]}"/>' + (f'<circle cx="{cx:.1f}" cy="{cy}" r="1.5" fill="{PANEL}"/>' if n else "")
    card("contributions", 840, 278, f'{cal["total"]} contributions in the last year', body + text(28, 265, "One pad per day. Brighter copper means busier.", 12, fill=STEEL))


def footer():
    s = "Eldeeb means “the wolf” in Egyptian Arabic".replace("“", "'").replace("”", "'")
    w = width(s, "text", 13)
    a = 420 - w / 2
    card("footer", 840, 56, s, f'<path d="M0 28H{a - 62:.0f}M{420 + w / 2 + 20:.0f} 28H840" stroke="{COPPER}" stroke-opacity=".5"/>' + wolf(a - 42, 13, 30) + text(420, 33, s, 13, fill="#7f9b99", anchor="middle"), frame=False)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    hero(); stack(); field(); languages(); recent(); contributions(); bench(); footer()
    for slug, label, main in [("portfolio", "Portfolio", True), ("linkedin", "LinkedIn", False), ("email", "Email", False), ("academy", "Paradox Academy", False)]:
        chip(slug, label, main)
    section("section-work", "Selected work")
    project("kits", "#6b4a06", "rover", (66, 14, 290, 218), "Paradox Academy", "Paradox kits", ["Ten STEM kits you can open in 3D, down to", "every part and wire. Arabic and English."], "Three.js · Arduino · ESP32", "Repo")
    project("simulator", "#0c2b2e", "simulator", (22, 40, 368, 265), "Electronics", "PCB simulator", ["A water analyzer board with a live circuit", "solver, multimeter, scope and faults."], "JavaScript · KiCad · ngspice", "Repo")
    project("vacuum", "#5c213a", "", (0, 0, 0, 0), "Robots", "Robot vacuum", ["Finds its way with four ultrasonic sensors.", "Driven and tuned from a phone."], "ESP32 · C++ · Wi-Fi console", "Repo", vacuum())
    project("farmbot", "#28491f", "farmbot", (82, 8, 316, 228), "2nd place, IEEE Region 8", "FarmBot CNC", ["A gantry robot that farms a bed plant by", "plant, with a twin in the browser."], "3-axis gantry · Digital twin", "Portfolio")
    project("rov", "#0b3c6b", "rov", (60, 6, 316, 228), "In development, MATE 2027", "Deep Void ROV", ["An underwater vehicle and the ground", "station its pilot flies it from."], "Arduino Mega · PySide6", "Portfolio")
    project("warsha", "#19427f", "warsha", (38, 44, 336, 195), "Software", "Warsha", ["Design a part and its circuit together, then", "run the code before you buy anything."], "Electron · OpenSCAD · Three.js", "Portfolio")
    print(f"{len(list(OUT.glob('*.svg')))} cards in {OUT}")
