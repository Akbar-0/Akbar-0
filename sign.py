"""Draws signatures.svg from signers.json. With a list of open issues, adds their authors first.

Only the GitHub username is used; nothing from the text of an issue is read into the picture.
To remove someone: delete their name from signers.json and run  python3 sign.py
"""
import hashlib
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).parent
SHOWN, COLS = 30, 3
INK, WELL, DIE = "#1c1747", "#ffd84d", "#ffe68c"
LAYERS = ["#1c48d8", "#cf1259", "#0a7a4b", INK]

names = json.loads((HERE / "signers.json").read_text())
if len(sys.argv) > 1:
    for issue in sorted(json.loads(pathlib.Path(sys.argv[1]).read_text()), key=lambda i: i["number"]):
        login = (issue.get("author") or {}).get("login", "")
        if not issue["title"].lower().startswith("sign the chip") or not re.fullmatch(r"[A-Za-z0-9-]{1,39}", login):
            continue
        if login.lower() not in [n.lower() for n in names]:
            names.append(login)
        print(issue["number"])
    (HERE / "signers.json").write_text(json.dumps(names, indent=1) + "\n")


def block(name, x, y, new):
    """A small symmetric pattern made from the username, so everyone's is different."""
    h = hashlib.sha256(name.lower().encode()).digest()
    colour, d = LAYERS[h[0] % 4], ""
    for r in range(5):
        for c in range(3):
            if h[1 + r * 3 + c] % 2:
                for cc in {c, 4 - c}:
                    d += f"M{x + 12 + cc * 8} {y + 10 + r * 8}h8v8h-8z"
    label = name if len(name) <= 12 else name[:11] + "…"
    fit = ' textLength="112" lengthAdjust="spacingAndGlyphs"' if len(label) > 11 else ""
    cls = ' class="new"' if new else ""
    return (f'<g{cls}><rect x="{x}" y="{y}" width="184" height="60" fill="#fff" stroke="{INK}" stroke-width="3"/>'
            f'<path d="{d}" fill="{colour}"/><text x="{x + 62}" y="{y + 37}"{fit}>{label}</text></g>')


shown = names[-SHOWN:]
slots = max(6, len(shown) + 1)
rows = -(-slots // COLS)
H = 24 + rows * 76 + 40
at = lambda i: (28 + (i % COLS) * 200, 30 + (i // COLS) * 76)
body = "".join(block(n, *at(i), i == len(shown) - 1) for i, n in enumerate(shown))
for i in range(len(shown), rows * COLS):
    x, y = at(i)
    cls = ' class="next"' if i == len(shown) else ""
    body += f'<rect{cls} x="{x}" y="{y}" width="184" height="60" fill="none" stroke="{INK}" stroke-width="3" stroke-dasharray="7 6"/>'
    if i == len(shown):
        body += f'<text x="{x + 92}" y="{y + 37}" text-anchor="middle">You?</text>'
count = f"{len(names)} signature{'' if len(names) == 1 else 's'} so far"
(HERE / "signatures.svg").write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 {H}" role="img" aria-label="A chip signed by {len(names)} visitors">
<style>
text{{font:700 19px Archivo,-apple-system,"Segoe UI",Helvetica,Arial,sans-serif;fill:{INK}}}
.next{{animation:m 1s infinite linear}}
.new{{animation:n .6s .3s both}}
@keyframes m{{to{{stroke-dashoffset:-13}}}}
@keyframes n{{from{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{.next,.new{{animation:none}}}}
</style>
<rect width="640" height="{H}" rx="10" fill="{WELL}"/>
<rect x="13" y="13" width="614" height="{H - 50}" fill="{DIE}" stroke="{INK}" stroke-width="4"/>
{body}
<text x="16" y="{H - 13}">{count}</text>
</svg>
''')
