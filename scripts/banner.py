# Builds the ANSI .nfo banner and the badges at the top of README.md, in the
# style of the free-kittens profile, with a font and colours of its own.
# GitHub shows it in colour inside an ```ansi code block.
# Run: python3 scripts/banner.py         (rewrites the banner in README.md)
#      python3 scripts/banner.py --check (fails if README.md is out of date)
import itertools
import os
import sys

# A 5x7 dot-matrix font, like the display on a thermometer. Each lit pixel is
# drawn as two full blocks and each unlit one as two light shades, so the word
# sits on a small LCD panel. The free-kittens profile uses a graffiti tag and
# engineering-baseline a block font with box-drawing shadows; this one is
# deliberately different from both.
GLYPHS = {
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
}
WORD = "DIRIGERA"
W = 96

# Green and cyan, like an LCD. Rules and frames are green, accents cyan.
GREEN, BRIGHT, CYAN, DIM, WHITE, GREY = "0;32", "1;32", "0;36", "2;32", "1;37", "2;37"
# Lit pixels shade from white to cyan, top to bottom.
SHADES = [WHITE, BRIGHT, BRIGHT, GREEN, GREEN, CYAN, CYAN]

DASHBOARDS = [
    ("dirigera-overview.json", "plugs, lights, climate, batteries and devices"),
    ("motorhome-mold.json", "mold risk for one temperature and humidity sensor"),
]

REPO = "free-kittens/dirigera-exporter"
BADGES = [
    f"[![test](https://img.shields.io/github/actions/workflow/status/{REPO}/test.yml?branch=main&label=test&style=flat-square&color=2ea043)](https://github.com/{REPO}/actions/workflows/test.yml)",
    f"[![image](https://img.shields.io/github/actions/workflow/status/{REPO}/image.yml?branch=main&label=image&style=flat-square&color=2ea043)](https://github.com/{REPO}/actions/workflows/image.yml)",
    f"[![release](https://img.shields.io/github/v/release/{REPO}?display_name=tag&sort=semver&style=flat-square&color=2ea043)](https://github.com/{REPO}/releases)",
    f"[![license](https://img.shields.io/github/license/{REPO}?style=flat-square&color=1b9aaa)](LICENSE)",
    "[![conventional commits](https://img.shields.io/badge/conventional%20commits-1.0.0-1b9aaa?style=flat-square)](https://www.conventionalcommits.org)",
]

ESC = "\x1b["


def c(code, s):
    return f"{ESC}{code}m{s}{ESC}0m"


def paint(cells):
    """Join (colour, text) cells, with one escape sequence per run of a colour."""
    out = ""
    for code, grp in itertools.groupby(cells, key=lambda cell: cell[0]):
        txt = "".join(cell[1] for cell in grp)
        out += txt if code is None else c(code, txt)
    return out


def panel():
    """The word on an LCD panel inside a green frame, W characters wide."""
    rows = []
    for r in range(7):
        bits = "0".join(GLYPHS[ch][r] for ch in WORD)
        rows.append(bits)
    inner = 2 * len(rows[0])
    blank = "0" * len(rows[0])
    lines = [c(GREEN, "┌" + "─" * inner + "┐")]
    for r, bits in enumerate([blank] + rows + [blank]):
        shade = SHADES[r - 1] if 0 < r <= 7 else WHITE
        cells = [(shade, "██") if b == "1" else (DIM, "░░") for b in bits]
        lines.append(c(GREEN, "│") + paint(cells) + c(GREEN, "│"))
    lines.append(c(GREEN, "└" + "─" * inner + "┘"))
    pad = " " * ((W - inner - 2) // 2)
    return [pad + line for line in lines]


def center(s, visible):
    return " " * ((W - visible) // 2) + s


def section(name):
    return c(GREEN, "══") + c(CYAN, "[ ") + c(BRIGHT, name) + c(CYAN, " ]") + c(GREEN, "═" * (W - 6 - len(name)))


def field(k, v, col=WHITE):
    return c(GREY, f"{k:<8}:") + " " + c(col, v)


def row(k1, v1, k2, v2, col2=WHITE):
    return "  " + field(k1, v1) + " " * (38 - 10 - len(v1)) + field(k2, v2, col2)


def banner():
    bar = "▀" * 34
    top = (c(CYAN, "·  ·  ") + c(GREEN, "────════") + c(CYAN, "░▒▓") + c(GREEN, bar)
           + c(CYAN, "▓▒░") + c(GREEN, "════────") + c(CYAN, "  ·  ·"))
    top_vis = 6 + 8 + 3 + len(bar) + 3 + 8 + 6
    sub = "p r o m e t h e u s   e x p o r t e r"
    mid1 = c(CYAN, "· ·") + "   " + c(WHITE, sub) + "   " + c(CYAN, "· ·")
    mid1_vis = 3 + 3 + len(sub) + 3 + 3
    words = ["hub", "metrics", "graphs"]
    bot = (c(GREEN, "────════") + c(CYAN, "▓▒░") + "   " + c(CYAN, "  ─▶  ").join(c(WHITE, w) for w in words)
           + "   " + c(BRIGHT, "=^.^=") + "   " + c(CYAN, "░▒▓") + c(GREEN, "════────"))
    bot_vis = 8 + 3 + 3 + sum(map(len, words)) + 6 * (len(words) - 1) + 3 + 5 + 3 + 3 + 8

    lines = ["```ansi", "", center(top, top_vis), center(mid1, mid1_vis), ""]
    lines += panel()
    lines += ["", center(bot, bot_vis), ""]
    lines.append(c(GREEN, "═" * W))
    lines.append(row("HUB", "ikea dirigera", "OUTPUT", "prometheus :8000", CYAN))
    lines.append(row("READS", "plugs / sensors / lights", "IMAGE", "linux/amd64 + arm64", CYAN))
    lines.append(section("DASHBOARDS"))
    for name, what in DASHBOARDS:
        lines.append("  " + c(BRIGHT, f"{name:<30}") + c("0;37", what))
    lines.append("")
    lines.append(c(GREEN, "─" * W))
    left, right = "  dirigera-exporter.nfo", "free-kittens // purr // eof  "
    lines.append(c(GREY, left + " " * (W - len(left) - len(right)) + right))
    lines.append("```")
    lines.append("")
    lines.append(" ".join(BADGES))
    return "\n".join(lines) + "\n"


def main():
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "README.md")
    readme = open(path, encoding="utf-8").read()
    # The banner is everything before the first Markdown heading.
    body = readme[readme.index("# Dirigera Prometheus exporter"):]
    new = banner() + "\n" + body
    if "--check" in sys.argv:
        if new != readme:
            sys.exit("README.md banner is out of date: run python3 scripts/banner.py")
        print("banner OK")
        return
    open(path, "w", encoding="utf-8").write(new)


if __name__ == "__main__":
    main()
