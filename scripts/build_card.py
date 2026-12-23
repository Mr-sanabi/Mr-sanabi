"""Draw the profile card: my GitHub repositories as a FileHarbor scan.

Clones each repository, measures its source code and writes
assets/scan-dark.svg and assets/scan-light.svg. Standard library and git only.
"""

import base64
import subprocess
import tempfile
from dataclasses import dataclass
from html import escape
from pathlib import Path

OWNER = "Mr-sanabi"
REPOS = [
    "FileHarbor",
    "pdf-price-list-extractor",
    "product-catalog-data-pipeline",
    "prozorro-tender-monitor",
    "shopify-collection-exporter-lite",
    "website-change-monitor-lite",
]
SOURCE_SUFFIXES = {".rs", ".py", ".ps1"}

ASSETS = Path(__file__).resolve().parent.parent / "assets"

# Colours from FileHarbor: rust-native/src/ui/theme.rs
DARK = {
    "window": "#1b1b1b", "bar": "#232323", "line": "#333333", "header": "#242424",
    "header_text": "#b4b4b4", "sorted": "#ffffff", "text": "#e4e4e4",
    "dim": "#8a8a8a", "input": "#1b1b1b", "accent": "#5b9be6",
    "on_accent": "#0b1a2c", "name_bar": "#46494e", "name_bar_open": "#5b5e63",
    "selected": "#3a3c40", "box_line": "#5a5a5a", "box_track": "#2a2a2a",
    "box_text": "#ffffff", "grad_a": "#7476ee", "grad_b": "#3333f2",
    "chevron": "#a0a0a0", "drive": "#8a93a0", "title": "#1a2130",
}
LIGHT = {
    "window": "#f7f7f7", "bar": "#eeeeee", "line": "#d4d4d4", "header": "#f0f0f0",
    "header_text": "#555555", "sorted": "#000000", "text": "#1e1e1e",
    "dim": "#6e6e6e", "input": "#ffffff", "accent": "#2f7bd6",
    "on_accent": "#ffffff", "name_bar": "#d9dce1", "name_bar_open": "#c4c8ce",
    "selected": "#cfe0f5", "box_line": "#a8a8a8", "box_track": "#f2f2f2",
    "box_text": "#000000", "grad_a": "#a9aaf6", "grad_b": "#6f70f4",
    "chevron": "#6a6a6a", "drive": "#6f7884", "title": "#e3e9f2",
}

WIDTH = 760
ROW = 27
TABLE_TOP = 108
NAME_RIGHT = 400
SIZE_RIGHT = 480
FILES_RIGHT = 540
BOX_LEFT, BOX_WIDTH = 554, 104
DATE_LEFT = 672

# FileHarbor's mascot, standing on the window. Units: 150 x 150, centre at (0, 0).
MASCOT_X = 679
MASCOT_SCALE = 0.286
ROOF = 46  # transparent space above the window
MASCOT_BODY = (
    "M-75.0 -45.0C-75.0 -62.4 -62.4 -75.0 -45.0 -75.0L-30.0 -75.0C-21.3 -75.0 -15.0 -68.7 -15"
    ".0 -60.0L-15.0 -52.8C-15.0 -48.3 -11.7 -45.0 -7.2 -45.0L7.2 -45.0C11.7 -45.0 15.0 -48.3 "
    "15.0 -52.8L15.0 -60.0C15.0 -68.7 21.3 -75.0 30.0 -75.0L45.0 -75.0C62.4 -75.0 75.0 -62.4 "
    "75.0 -45.0L75.0 -30.0C75.0 -21.3 68.7 -15.0 60.0 -15.0L52.8 -15.0C48.3 -15.0 45.0 -11.7 "
    "45.0 -7.2L45.0 60.0C45.0 68.7 38.7 75.0 30.0 75.0L30.0 75.0C21.3 75.0 15.0 68.7 15.0 60."
    "0L15.0 52.8C15.0 48.3 11.7 45.0 7.2 45.0L-7.2 45.0C-11.7 45.0 -15.0 48.3 -15.0 52.8L-15."
    "0 60.0C-15.0 68.7 -21.3 75.0 -30.0 75.0L-30.0 75.0C-38.7 75.0 -45.0 68.7 -45.0 60.0L-45."
    "0 -7.2C-45.0 -11.7 -48.3 -15.0 -52.8 -15.0L-60.0 -15.0C-68.7 -15.0 -75.0 -21.3 -75.0 -30"
    ".0Z"
)
MASCOT_EYE_LEFT = (
    "M-10.1 4.4L-10.3 6.2L-11.0 7.9L-12.2 9.2L-13.7 10.1L-15.3 10.4L-17.0 10.2L-18.6 9.4L-19."
    "8 8.2L-20.7 6.6L-21.1 4.9L-21.1 -20.7L-20.7 -22.4L-19.8 -23.9L-18.6 -25.2L-17.0 -26.0L-1"
    "5.3 -26.3L-13.7 -26.1L-12.2 -25.4L-11.0 -24.3L-10.3 -22.8L-10.1 -21.1Z"
)
MASCOT_EYE_RIGHT = (
    "M21.1 4.9L20.7 6.6L19.8 8.2L18.6 9.4L17.0 10.2L15.3 10.4L13.7 10.1L12.2 9.2L11.0 7.9L10."
    "3 6.2L10.1 4.4L10.1 -21.1L10.3 -22.8L11.0 -24.3L12.2 -25.4L13.7 -26.1L15.3 -26.3L17.0 -2"
    "6.0L18.6 -25.2L19.8 -23.9L20.7 -22.4L21.1 -20.7Z"
)

MASCOT_CSS = (
    # jumps up, watches the rows appear, then blinks and glances down now and then
    ".rise{transform-box:fill-box;animation:rise .55s cubic-bezier(.3,1.35,.5,1) backwards}"
    ".look{animation:watch 2.1s ease-in-out .3s backwards,glance 9s ease-in-out 3.4s infinite}"
    ".blink{transform-box:fill-box;transform-origin:center;animation:blink 4.6s 3s infinite}"
    "@keyframes rise{from{transform:translateY(105%)}}"
    "@keyframes watch{0%,12%{transform:translate(-13px,6px)}70%,88%{transform:translate(-9px,17px)}}"
    "@keyframes glance{0%,38%,62%,100%{transform:none}43%,57%{transform:translate(-12px,15px)}}"
    "@keyframes blink{0%,94%,100%{transform:none}97%{transform:scaleY(.08)}}"
)


@dataclass
class Repo:
    name: str
    size: int
    files: int
    modified: str  # YYYY-MM-DD


def git(*args: str) -> str:
    return subprocess.run(
        ["git", *args], check=True, capture_output=True, text=True, encoding="utf-8"
    ).stdout


def measure(name: str, workdir: Path) -> Repo:
    clone = workdir / name
    git("clone", "--quiet", "--bare", "--depth", "1",
        f"https://github.com/{OWNER}/{name}.git", str(clone))
    sizes = []
    for entry in git("-C", str(clone), "ls-tree", "-r", "-l", "-z", "HEAD").split("\0"):
        if not entry:
            continue
        meta, path = entry.split("\t", 1)
        if Path(path).suffix in SOURCE_SUFFIXES:
            sizes.append(int(meta.split()[3]))
    modified = git("-C", str(clone), "log", "-1", "--format=%cs").strip()
    return Repo(name, sum(sizes), len(sizes), modified)


def text(x, y, value, fill, anchor="start", bold=False):
    weight = ' font-weight="600"' if bold else ""
    return (f'<text x="{x}" y="{y}" fill="{fill}" text-anchor="{anchor}"{weight}>'
            f"{escape(value)}</text>")


def folder(x, y):
    return (f'<path d="M{x} {y + 2.5}a1.5 1.5 0 0 1 1.5-1.5h4l2 2h7a1.5 1.5 0 0 1 1.5 1.5v8h-16z" '
            f'fill="#c9962b"/><rect x="{x}" y="{y + 5}" width="16" height="9" rx="1.5" fill="#f2c14e"/>')


def drive(x, y, c):
    return (f'<rect x="{x + .5}" y="{y + 3.5}" width="16" height="8" rx="2" fill="none" '
            f'stroke="{c["drive"]}"/><circle cx="{x + 13}" cy="{y + 7.5}" r="1.2" fill="#7fd37f"/>')


def row(index, repo, total, c, root=False):
    y = TABLE_TOP + index * ROW
    base = y + 18
    share = repo.size / total
    percent = f"{share * 100:.1f} %"
    indent = 0 if root else 18
    bar_left = 48 + indent
    bar_width = max(1.5, (NAME_RIGHT - 6 - bar_left) * share)
    delay = f'style="animation-delay:{0.5 + index * 0.19:.2f}s"'
    chevron = (f"M{14 + indent} {y + 11.5}l4 4 4-4" if root else f"M{15 + indent} {y + 9.5}l4 4-4 4")
    parts = [f'<g class="row" {delay}>']
    if root:
        parts.append(f'<rect y="{y}" width="{WIDTH}" height="{ROW}" fill="{c["selected"]}"/>')
    parts += [
        f'<path d="{chevron}" fill="none" stroke="{c["chevron"]}" stroke-width="1.3"/>',
        drive(27, y + 6, c) if root else folder(27 + indent, y + 6),
        f'<rect class="bar" {delay} x="{bar_left}" y="{y + 2}" width="{bar_width:.1f}" '
        f'height="{ROW - 4}" fill="{c["name_bar_open" if root else "name_bar"]}"/>',
        text(bar_left + 53, base, percent, c["text"], "end", root),
        text(bar_left + 61, base, repo.name, c["text"], bold=root),
        text(SIZE_RIGHT, base, f"{repo.size / 1024:.1f} KB", c["text"], "end", root),
        text(FILES_RIGHT, base, f"{repo.files:,}", c["text"], "end", root),
        f'<rect x="{BOX_LEFT + .5}" y="{y + 2.5}" width="{BOX_WIDTH}" height="{ROW - 5}" '
        f'fill="{c["box_track"]}" stroke="{c["box_line"]}"/>',
        f'<rect class="bar" {delay} x="{BOX_LEFT + 1}" y="{y + 3}" '
        f'width="{(BOX_WIDTH - 1) * share:.1f}" height="{ROW - 6}" fill="url(#share)"/>',
        text(BOX_LEFT + BOX_WIDTH / 2, base, percent, c["box_text"], "middle", root),
        text(DATE_LEFT, base, ".".join(reversed(repo.modified.split("-"))), c["text"], bold=root),
        "</g>",
    ]
    return "".join(parts)


def mascot():
    feet = -75 * MASCOT_SCALE
    return (
        '<radialGradient id="mascot" gradientUnits="userSpaceOnUse" cx="0" cy="-40" r="120">'
        '<stop stop-color="#ff8547"/><stop offset=".55" stop-color="#ff6a26"/>'
        '<stop offset="1" stop-color="#f25a18"/></radialGradient>'
        f'<clipPath id="roof"><rect y="-{ROOF}" width="{WIDTH}" height="{ROOF}"/></clipPath>'
        f'<g clip-path="url(#roof)"><g transform="translate({MASCOT_X} {feet:.2f}) scale({MASCOT_SCALE})">'
        f'<g class="rise"><path d="{MASCOT_BODY}" fill="url(#mascot)"/><g class="look" fill="#fff">'
        f'<path class="blink" d="{MASCOT_EYE_LEFT}"/><path class="blink" d="{MASCOT_EYE_RIGHT}"/>'
        "</g></g></g></g>"
    )


def font_face(file, weight):
    data = base64.b64encode((ASSETS / "font" / file).read_bytes()).decode()
    return (f"@font-face{{font-family:HarborCardUI;font-weight:{weight};"
            f"src:url(data:font/woff2;base64,{data}) format('woff2')}}")


def draw(repos, c):
    total = sum(r.size for r in repos)
    root = Repo(OWNER, total, sum(r.files for r in repos), max(r.modified for r in repos))
    status_top = TABLE_TOP + (len(repos) + 1) * ROW + 8
    height = status_top + 26
    location = f"github.com\\{OWNER}"
    header_y = TABLE_TOP - 9
    label = "; ".join(f"{r.name} {r.size / 1024:.1f} KB" for r in repos)
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -{ROOF} {WIDTH} {height + ROOF}" '
        f'width="{WIDTH}" height="{height + ROOF}" role="img" aria-label="Source code by repository: {escape(label)}">',
        "<style>", font_face("ui-regular.woff2", 400), font_face("ui-semibold.woff2", 600),
        "text{font:13.5px HarborCardUI,'Segoe UI',sans-serif}text[font-weight]{font-weight:600}"
        ".row{animation:show .25s ease-out backwards}"
        ".bar{transform-box:fill-box;transform-origin:left;animation:grow .7s cubic-bezier(.2,.7,.2,1) backwards}"
        "@keyframes show{from{opacity:0}}@keyframes grow{from{transform:scaleX(0)}}"
        + MASCOT_CSS +
        "@media(prefers-reduced-motion:reduce){.row,.bar,.rise,.look,.blink{animation:none}}</style>",
        f'<defs><linearGradient id="share" gradientUnits="userSpaceOnUse" x1="{BOX_LEFT}" '
        f'x2="{BOX_LEFT + BOX_WIDTH}" y1="0" y2="0"><stop offset=".45" stop-color="{c["grad_a"]}"/>'
        f'<stop offset="1" stop-color="{c["grad_b"]}"/></linearGradient>'
        f'<clipPath id="frame"><rect width="{WIDTH}" height="{height}" rx="8"/></clipPath></defs>',
        mascot(),
        '<g clip-path="url(#frame)">',
        f'<rect width="{WIDTH}" height="{height}" fill="{c["window"]}"/>',
        f'<rect width="{WIDTH}" height="34" fill="{c["title"]}"/>',
        '<g transform="translate(11 9) scale(.25)"><rect width="64" height="64" rx="14" fill="#1550BE"/>'
        '<rect x="12" y="12" width="40" height="8" rx="2" fill="#DCEBFF"/>'
        '<rect x="12" y="28" width="28" height="8" rx="2" fill="#8CC5FF"/>'
        '<rect x="12" y="44" width="16" height="8" rx="2" fill="#4FA0FF"/></g>',
        text(35, 22, f"FileHarbor \u2014 {location}", c["text"]),
        f'<path d="M654 17.5h10M690.5 12.5h9v9h-9zM726 12.5l9 9M735 12.5l-9 9" fill="none" stroke="{c["text"]}"/>',
        f'<rect y="34" width="{WIDTH}" height="46" fill="{c["bar"]}"/>',
        f'<rect x="11.5" y="42.5" width="644" height="29" rx="4" fill="{c["input"]}" stroke="{c["line"]}"/>',
        text(23, 62, location, c["text"]),
        f'<rect x="666" y="42" width="83" height="30" rx="4" fill="{c["accent"]}"/>',
        text(707.5, 62, "Rescan", c["on_accent"], "middle", True),
        f'<rect y="80" width="{WIDTH}" height="{TABLE_TOP - 80}" fill="{c["header"]}"/>',
        f'<path d="M0 {TABLE_TOP - .5}H{WIDTH}M{NAME_RIGHT + .5} 80V{TABLE_TOP}M{SIZE_RIGHT + 6.5} 80V{TABLE_TOP}'
        f'M{FILES_RIGHT + 6.5} 80V{TABLE_TOP}M{BOX_LEFT + BOX_WIDTH + 6.5} 80V{TABLE_TOP}" stroke="{c["line"]}"/>',
        text(12, header_y, "Name", c["header_text"]),
        text(SIZE_RIGHT, header_y, "Source \u2193", c["sorted"], "end"),
        text(FILES_RIGHT, header_y, "Files", c["header_text"], "end"),
        text(BOX_LEFT + BOX_WIDTH / 2, header_y, "% of parent", c["header_text"], "middle"),
        text(DATE_LEFT, header_y, "Modified", c["header_text"]),
        row(0, root, total, c, root=True),
        *(row(i, r, total, c) for i, r in enumerate(repos, 1)),
        f'<rect y="{status_top}" width="{WIDTH}" height="26" fill="{c["header"]}"/>'
        f'<path d="M0 {status_top + .5}H{WIDTH}" stroke="{c["line"]}"/>',
        text(12, status_top + 18, f"{len(repos)} repositories \u00b7 {root.files} source files", c["dim"]),
        "</g></svg>",
    ]
    return "".join(out)


def main():
    with tempfile.TemporaryDirectory() as tmp:
        repos = [measure(name, Path(tmp)) for name in REPOS]
    repos.sort(key=lambda r: r.size, reverse=True)
    for name, palette in (("dark", DARK), ("light", LIGHT)):
        (ASSETS / f"scan-{name}.svg").write_text(draw(repos, palette) + "\n", encoding="utf-8")
    for repo in repos:
        print(f"{repo.name:36}{repo.size:>9,} bytes {repo.files:>4} files  {repo.modified}")


if __name__ == "__main__":
    main()
