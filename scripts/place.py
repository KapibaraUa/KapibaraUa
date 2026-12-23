#!/usr/bin/env python3
"""
place.py — Interactive 16x8 r/place Pixel Canvas for KapibaraUa's GitHub Profile.

Visitors click a color link in README.md (Issue title: `place:<COORD>:<COLOR>`,
e.g. `place:J4:cyan` or `place:M6:#ff5500`) -> GitHub Action runs this script,
paints the pixel in `state/place.json`, re-renders `assets/place-canvas.svg`,
and logs the painter on the canvas frame.
"""

from __future__ import annotations

import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATE_PATH = ROOT / "state" / "place.json"
OUT_SVG = ROOT / "assets" / "place-canvas.svg"

COLS = 16  # A..P
ROWS = 8   # 1..8
COL_LABELS = [chr(ord("A") + i) for i in range(COLS)]

PALETTE: dict[str, str] = {
    "red": "#f43f5e",
    "orange": "#f97316",
    "yellow": "#facc15",
    "green": "#4ade80",
    "teal": "#2dd4bf",
    "cyan": "#38bdf8",
    "blue": "#3b82f6",
    "purple": "#a855f7",
    "pink": "#f472b6",
    "brown": "#b45309",
    "white": "#f8fafc",
    "dark": "#161b22",
}

EMPTY = "#161b22"


def seed_state() -> dict:
    """Create a charming starter canvas: UA heart + mini pixel capybara on left, open space on right."""
    grid = [[EMPTY for _ in range(COLS)] for _ in range(ROWS)]

    # Mini pixel Ukraine Heart (cols B..F, rows 2..6)
    ua_heart = [
        (1, 2, "#3b82f6"), (2, 1, "#3b82f6"), (3, 2, "#3b82f6"), (4, 1, "#3b82f6"), (5, 2, "#3b82f6"),
        (1, 3, "#3b82f6"), (2, 2, "#3b82f6"), (3, 3, "#3b82f6"), (4, 2, "#3b82f6"), (5, 3, "#3b82f6"),
        (2, 3, "#3b82f6"), (4, 3, "#3b82f6"),
        (2, 4, "#facc15"), (3, 4, "#facc15"), (4, 4, "#facc15"),
        (3, 5, "#facc15"),
    ]
    for c, r, col in ua_heart:
        grid[r][c] = col

    # Mini pixel Capybara with tangerine & goggles (cols H..M, rows 2..7)
    capy = [
        (10, 1, "#4ade80"),  # leaf
        (10, 2, "#f97316"),  # tangerine
        (8, 3, "#78350f"), (12, 3, "#78350f"),  # ears
        (8, 4, "#b45309"), (9, 4, "#1e293b"), (10, 4, "#38bdf8"), (11, 4, "#1e293b"), (12, 4, "#b45309"),  # goggles!
        (8, 5, "#b45309"), (9, 5, "#b45309"), (10, 5, "#451a03"), (11, 5, "#b45309"), (12, 5, "#b45309"),  # snout
        (9, 6, "#b45309"), (10, 6, "#b45309"), (11, 6, "#b45309"),
    ]
    for c, r, col in capy:
        grid[r][c] = col

    return {
        "pixels_painted": 1,
        "grid": grid,
        "recent": [
            {"ts": "2026-12-24", "user": "KapibaraUa", "coord": "K5", "color": "#38bdf8"}
        ],
    }


def load_state(path: Path = STATE_PATH) -> dict:
    if not path.exists():
        return seed_state()
    return json.loads(path.read_text(encoding="utf-8"))


def save_state(state: dict, path: Path = STATE_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")


def parse_coord(coord: str) -> tuple[int, int]:
    m = re.fullmatch(r"\s*([A-Pa-p])\s*([1-8])\s*", coord)
    if not m:
        raise ValueError(f"Invalid coordinate '{coord}'. Use A1..P8 (e.g. J4).")
    col = ord(m.group(1).upper()) - ord("A")
    row = int(m.group(2)) - 1
    return col, row


def parse_color(color: str) -> str:
    c = color.strip().lower()
    if c in PALETTE:
        return PALETTE[c]
    if re.fullmatch(r"#?[0-9a-f]{6}", c):
        return c if c.startswith("#") else f"#{c}"
    raise ValueError(f"Invalid color '{color}'. Use palette name ({', '.join(PALETTE)}) or #RRGGBB.")


def sanitize_user(user: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_-]", "", user.lstrip("@"))
    return cleaned[:16] or "anon"


def paint_pixel(state: dict, coord: str, color: str, user: str) -> tuple[dict, str]:
    col, row = parse_coord(coord)
    hex_color = parse_color(color)
    handle = sanitize_user(user)
    norm_coord = f"{COL_LABELS[col]}{row + 1}"

    state["grid"][row][col] = hex_color
    state["pixels_painted"] = int(state.get("pixels_painted", 0)) + 1

    recent: list[dict] = state.setdefault("recent", [])
    recent.insert(
        0,
        {
            "ts": datetime.now(timezone.utc).strftime("%m-%d %H:%M"),
            "user": handle,
            "coord": norm_coord,
            "color": hex_color,
        },
    )
    state["recent"] = recent[:4]
    reply = f"`r/place`: @{handle} painted **{norm_coord}** with `{hex_color}`!"
    return state, reply


def render_svg(state: dict) -> str:
    W, H = 880, 326
    cell = 26
    gap = 4
    step = cell + gap
    grid_w = COLS * step - gap  # 16*30 - 4 = 476
    grid_h = ROWS * step - gap  # 8*30 - 4 = 236
    x0 = (W - grid_w) // 2 + 10
    y0 = 54

    parts: list[str] = []

    # Column labels A..P
    for c, lbl in enumerate(COL_LABELS):
        cx = x0 + c * step + cell // 2
        parts.append(
            f'<text x="{cx}" y="{y0 - 9}" text-anchor="middle" fill="#64748b" font-size="10.5" font-weight="700" class="mono">{lbl}</text>'
        )

    # Row labels 1..8 + pixel tiles
    grid = state["grid"]
    for r in range(ROWS):
        ry = y0 + r * step
        parts.append(
            f'<text x="{x0 - 14}" y="{ry + 17}" text-anchor="end" fill="#64748b" font-size="10.5" font-weight="700" class="mono">{r + 1}</text>'
        )
        for c in range(COLS):
            rx = x0 + c * step
            fill = grid[r][c]
            stroke = "#263143" if fill == EMPTY else "#0d1117"
            parts.append(
                f'<rect x="{rx}" y="{ry}" width="{cell}" height="{cell}" fill="{fill}" stroke="{stroke}" stroke-width="1"/>'
            )
            if fill != EMPTY:
                # Subtle crisp top highlight for glossy tile pop
                parts.append(
                    f'<rect x="{rx + 2}" y="{ry + 2}" width="{cell - 4}" height="3" fill="#ffffff" fill-opacity="0.22"/>'
                )

    # Recent painters footer chips
    recent_items = state.get("recent", [])[:4]
    recent_svg: list[str] = []
    rx_pos = 148
    for item in recent_items:
        u = item.get("user", "anon")
        coord = item.get("coord", "A1")
        col = item.get("color", "#38bdf8")
        label = f"@{u} ({coord})"
        w = len(label) * 6.5 + 24
        if rx_pos + w > W - 16:
            break
        recent_svg.append(
            f'<g transform="translate({int(rx_pos)}, 299)">'
            f'<rect x="0" y="0" width="{int(w)}" height="18" fill="#161d2e" stroke="#263143" stroke-width="1"/>'
            f'<rect x="5" y="5" width="8" height="8" fill="{col}"/>'
            f'<text x="18" y="12.5" fill="#cbd5e1" font-size="9.5" font-weight="600" class="mono">{label}</text>'
            f"</g>"
        )
        rx_pos += w + 8

    painted = state.get("pixels_painted", 1)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" shape-rendering="crispEdges" role="img" aria-label="Interactive r/place pixel canvas on KapibaraUa profile">
  <style>
    .mono {{ font-family: 'Cascadia Mono', 'JetBrains Mono', 'Fira Code', ui-monospace, Consolas, monospace; }}
  </style>

  <!-- Outer Frame -->
  <rect x="0" y="0" width="{W}" height="{H}" fill="#0d1117"/>
  <rect x="1" y="1" width="{W - 2}" height="{H - 2}" fill="none" stroke="#1e293b" stroke-width="2"/>

  <!-- Top Arcade Bar -->
  <rect x="2" y="2" width="{W - 4}" height="28" fill="#161d2e"/>
  <rect x="2" y="30" width="{W - 4}" height="2" fill="#29354d"/>
  <rect x="14" y="12" width="8" height="8" fill="#f43f5e"/>
  <rect x="25" y="12" width="8" height="8" fill="#facc15"/>
  <rect x="36" y="12" width="8" height="8" fill="#38bdf8"/>
  <text x="54" y="20" fill="#f8fafc" font-size="11.5" font-weight="700" class="mono" letter-spacing="1">r/place // COMMUNITY PIXEL WALL (16x8)</text>
  <text x="{W - 16}" y="20" text-anchor="end" fill="#4ade80" font-size="10.5" font-weight="700" class="mono">EDITS: {painted}</text>

  <!-- Canvas Inner Backdrop -->
  <rect x="{x0 - 6}" y="{y0 - 6}" width="{grid_w + 12}" height="{grid_h + 12}" fill="#090d14" stroke="#263143" stroke-width="2"/>

  <!-- Grid -->
  {"".join(parts)}

  <!-- Bottom Recent Painters Strip -->
  <line x1="2" y1="292" x2="{W - 2}" y2="292" stroke="#1e293b" stroke-width="1"/>
  <text x="16" y="312" fill="#64748b" font-size="10" font-weight="700" class="mono">RECENT PAINTERS:</text>
  {"".join(recent_svg)}
</svg>
'''


def main() -> None:
    parser = argparse.ArgumentParser(description="Interactive r/place canvas renderer.")
    parser.add_argument("--render-only", action="store_true")
    parser.add_argument("--coord", default="")
    parser.add_argument("--color", default="")
    parser.add_argument("--user", default="KapibaraUa")
    parser.add_argument("--reply-file", type=Path, default=None)
    args = parser.parse_args()

    state = load_state()
    if args.render_only:
        reply = "Rendered r/place canvas."
    else:
        state, reply = paint_pixel(state, args.coord, args.color, args.user)
    save_state(state)
    OUT_SVG.parent.mkdir(parents=True, exist_ok=True)
    OUT_SVG.write_text(render_svg(state), encoding="utf-8")

    if args.reply_file:
        args.reply_file.write_text(reply + "\n", encoding="utf-8")
    print(reply)


if __name__ == "__main__":
    main()
