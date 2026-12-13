"""Builds card.svg: ASCII portrait plus a neofetch-style info panel.

    python3 generate.py avatar.jpg      (needs Pillow)

Edit INFO to change the text. The GitHub stats are a snapshot, not live.
"""
import re
import sys
from html import escape, unescape

from PIL import Image, ImageEnhance

COLS, ROWS = 43, 30
RAMP = ".,:;i1tfLCG08@"  # no space: dark hair and beard must stay visible
WIDTH = 62  # characters in the info panel

INFO = [
    "harshaan@babra",
    ("OS", "Linux, macOS"),
    ("Uptime", "27 years"),
    ("Host", "ApyHub"),
    ("Kernel", "Backend & AI Platform Engineer, Team Lead"),
    ("IDE", "JetBrains, VS Code, Zed, Helix"),
    None,
    ("Languages.Programming", "Python, TypeScript, Rust, Go"),
    ("Languages.Computer", "SQL, HTML, CSS, JSON, YAML, TOML"),
    None,
    ("Focus.Work", "RAG, document processing"),
    ("Focus.SideProjects", "RAG chunker, ATS parser"),
    ("Education", "BSc Computer Science, U of Alberta"),
    ("Certification", "CompTIA Security+"),
    None,
    "- Contact",
    ("Website", "harshaan.dev"),
    ("Email", "harshaan.babra@gmail.com"),
    ("LinkedIn", "harshaan-babra"),
    None,
    "- GitHub Stats",
    ("Repos", "31"),
    ("Commits", "2,020"),
    ("Contributions.PastYear", "332"),
]


def portrait(path):
    img = Image.open(path).convert("RGB").resize((COLS, ROWS), Image.LANCZOS)
    bg = img.getpixel((1, ROWS // 3))
    grey = ImageEnhance.Contrast(img.convert("L")).enhance(1.4)
    lines = []
    # everything that differs from the flat blue background
    fg = {(x, y) for y in range(ROWS) for x in range(COLS)
          if sum((p - q) ** 2 for p, q in zip(img.getpixel((x, y)), bg)) ** 0.5 >= 38}
    # keep only the largest connected blob, which drops the yellow specks
    blobs, todo = [], set(fg)
    while todo:
        blob, stack = set(), [todo.pop()]
        while stack:
            x, y = stack.pop()
            blob.add((x, y))
            for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if n in todo:
                    todo.remove(n)
                    stack.append(n)
        blobs.append(blob)
    keep = max(blobs, key=len)
    return ["".join(RAMP[grey.getpixel((x, y)) * (len(RAMP) - 1) // 255] if (x, y) in keep else " "
                    for x in range(COLS)).rstrip() for y in range(ROWS)]


def span(text, cls):
    return f'<tspan class="{cls}">{escape(text)}</tspan>'


def row(item):
    if item is None:
        return span(".", "dim")
    if isinstance(item, str):
        return escape(item) + " " + span("—" * (WIDTH - len(item) - 1), "dim")
    key, value = item
    dots = "." * max(2, WIDTH - len(key) - len(value) - 5)
    keys = span(".", "dim").join(span(k, "key") for k in key.split("."))
    return f'{span(". ", "dim")}{keys}: {span(dots, "dim")} {span(value, "val")}'


def text(x, y, body):
    return f'<text x="{x}" y="{y}" xml:space="preserve">{body}</text>'


def main(avatar):
    art = portrait(avatar)
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 985 560" width="985" height="560" '
        'font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, \'Liberation Mono\', monospace" '
        'font-size="14px" fill="#c9d1d9">',
        "<style>.key{fill:#ffa657}.val{fill:#a5d6ff}.dim{fill:#616e7f}text{white-space:pre}</style>",
        '<rect width="985" height="560" rx="15" fill="#161b22"/>',
    ]
    # textLength pins widths so columns line up whatever monospace font the viewer has
    for i, line in enumerate(art):
        if line:
            out.append(text(18, 34 + i * 17.2, escape(line)).replace("<text ", f'<text textLength="{len(line) * 8.2:.0f}" '))
    for i, item in enumerate(INFO):
        body = row(item)
        width = len(unescape(re.sub("<[^>]+>", "", body))) * 575 / WIDTH
        out.append(text(390, 32 + i * 21, body).replace("<text ", f'<text textLength="{width:.0f}" lengthAdjust="spacingAndGlyphs" '))
    out.append("</svg>")
    open("card.svg", "w").write("\n".join(out) + "\n")


if __name__ == "__main__":
    main(sys.argv[1])
