#!/usr/bin/env python3
"""
render_shooter.py — Turns KapibaraUa's REAL GitHub contribution graph into an
animated 16-bit Space Shooter arcade GIF (assets/commit-shooter.gif).

A pixel starfighter patrols under the 53x7 contribution grid, firing laser bolts
that blast active green commit squares into pixel explosions while racking up score.
"""

from __future__ import annotations

import os
import re
import urllib.request
from datetime import date, timedelta
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
OUT_GIF = ROOT / "assets" / "commit-shooter.gif"
USERNAME = os.environ.get("GITHUB_USERNAME", "KapibaraUa")

# Crisp 3x5 pixel bitmap font for retro arcade HUD (zero font dependency across OSes!)
PIXEL_FONT: dict[str, list[str]] = {
    "0": ["111", "101", "101", "101", "111"],
    "1": ["010", "110", "010", "010", "111"],
    "2": ["111", "001", "111", "100", "111"],
    "3": ["111", "001", "111", "001", "111"],
    "4": ["101", "101", "111", "001", "001"],
    "5": ["111", "100", "111", "001", "111"],
    "6": ["111", "100", "111", "101", "111"],
    "7": ["111", "001", "001", "010", "010"],
    "8": ["111", "101", "111", "101", "111"],
    "9": ["111", "101", "111", "001", "111"],
    "A": ["010", "101", "111", "101", "101"],
    "B": ["110", "101", "110", "101", "110"],
    "C": ["111", "100", "100", "100", "111"],
    "D": ["110", "101", "101", "101", "110"],
    "E": ["111", "100", "110", "100", "111"],
    "F": ["111", "100", "110", "100", "100"],
    "G": ["111", "100", "101", "101", "111"],
    "H": ["101", "101", "111", "101", "101"],
    "I": ["111", "010", "010", "010", "111"],
    "K": ["101", "101", "110", "101", "101"],
    "L": ["100", "100", "100", "100", "111"],
    "M": ["101", "111", "111", "101", "101"],
    "N": ["111", "101", "101", "101", "101"],
    "O": ["111", "101", "101", "101", "111"],
    "P": ["111", "101", "111", "100", "100"],
    "R": ["110", "101", "110", "101", "101"],
    "S": ["111", "100", "111", "001", "111"],
    "T": ["111", "010", "010", "010", "010"],
    "U": ["101", "101", "101", "101", "111"],
    "V": ["101", "101", "101", "101", "010"],
    "W": ["101", "101", "111", "111", "101"],
    "X": ["101", "101", "010", "101", "101"],
    "Y": ["101", "101", "010", "010", "010"],
    ":": ["000", "010", "000", "010", "000"],
    "-": ["000", "000", "111", "000", "000"],
    "/": ["001", "001", "010", "100", "100"],
    " ": ["000", "000", "000", "000", "000"],
}

# 9x7 pixel starfighter sprite
SHIP_SPRITE = [
    "....W....",
    "...WWW...",
    "...WCW...",
    "..WWWWW..",
    ".AWWWWAW.",
    "AAWWWWAAA",
    "A..W.W..A",
]

LEVEL_COLORS = {
    0: (22, 27, 34),
    1: (14, 68, 41),
    2: (0, 109, 50),
    3: (38, 166, 65),
    4: (57, 211, 83),
}


def draw_pixel_text(draw: ImageDraw.ImageDraw, x: int, y: int, text: str, color: tuple[int, int, int], scale: int = 2) -> None:
    cx = x
    for ch in text.upper():
        glyph = PIXEL_FONT.get(ch, PIXEL_FONT[" "])
        for r, row in enumerate(glyph):
            for c, bit in enumerate(row):
                if bit == "1":
                    draw.rectangle(
                        (cx + c * scale, y + r * scale, cx + (c + 1) * scale - 1, y + (r + 1) * scale - 1),
                        fill=color,
                    )
        cx += 4 * scale


def fetch_contributions(username: str) -> list[list[int]]:
    """Fetch 53x7 contribution levels (col=week, row=day_of_week Sun..Sat)."""
    url = f"https://github.com/users/{username}/contributions"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            html = resp.read().decode("utf-8", errors="ignore")
    except Exception:
        return fallback_grid()

    pairs = re.findall(r'data-date="(\d{4}-\d{2}-\d{2})"[^>]*data-level="(\d)"', html)
    if not pairs:
        return fallback_grid()

    day_map = {date.fromisoformat(d): int(lvl) for d, lvl in pairs}
    min_d = min(day_map)
    # Align start to Sunday
    start = min_d - timedelta(days=(min_d.weekday() + 1) % 7)
    max_d = max(day_map)
    total_weeks = ((max_d - start).days // 7) + 1
    weeks = min(53, total_weeks)
    # Take the latest `weeks` columns
    start = start + timedelta(days=(total_weeks - weeks) * 7)

    grid = [[0 for _ in range(7)] for _ in range(weeks)]
    for col in range(weeks):
        for row in range(7):
            d = start + timedelta(days=col * 7 + row)
            grid[col][row] = day_map.get(d, 0)
    return grid


def fallback_grid() -> list[list[int]]:
    grid = [[0 for _ in range(7)] for _ in range(53)]
    for c in range(6, 50, 3):
        grid[c][(c * 2) % 7] = (c % 4) + 1
    return grid


def render_gif(grid: list[list[int]], out_path: Path = OUT_GIF) -> None:
    W, H = 880, 212
    cols = len(grid)
    cell = 12
    gap = 4
    step = cell + gap
    grid_w = cols * step - gap
    origin_x = (W - grid_w) // 2
    origin_y = 38

    # Collect active commit targets sorted by column (left->right), bottom-up per column
    targets: list[tuple[int, int, int]] = []
    for c in range(cols):
        for r in range(6, -1, -1):
            if grid[c][r] > 0:
                targets.append((c, r, grid[c][r]))

    # Keep total animation crisp (~110-145 frames, ~7-9s)
    if len(targets) > 45:
        stride = max(1, len(targets) // 42)
        targets = targets[::stride]

    ship_y = origin_y + 7 * step + 22
    ship_x = float(origin_x + 4 * step)

    alive = [row[:] for row in grid]
    lasers: list[dict] = []  # {"x": float, "y": float, "col": int, "row": int, "lvl": int}
    explosions: list[dict] = []  # {"x": int, "y": int, "age": int, "color": tuple}
    score = 0
    remaining = len(targets)
    target_idx = 0
    cooldown = 0

    frames: list[Image.Image] = []
    bg = (13, 17, 23)
    border = (30, 41, 59)
    header_bg = (22, 29, 46)

    # Background star positions (static twinkling)
    stars = [(44 + (i * 73) % (W - 88), 34 + (i * 41) % (H - 48)) for i in range(28)]

    def draw_frame(frame_idx: int, banner_text: str | None = None) -> Image.Image:
        im = Image.new("RGB", (W, H), bg)
        draw = ImageDraw.Draw(im)

        # Outer retro arcade bezel
        draw.rectangle((0, 0, W - 1, H - 1), outline=border, width=2)
        draw.rectangle((2, 2, W - 3, 26), fill=header_bg)
        draw.line((2, 26, W - 3, 26), fill=(45, 59, 84), width=2)

        # Arcade HUD
        draw_pixel_text(draw, 16, 10, f"1UP {score:05d}", (253, 224, 71), scale=2)
        draw_pixel_text(draw, 292, 10, "COMMIT INVADERS // KAPIBARAUA", (56, 189, 248), scale=2)
        draw_pixel_text(draw, W - 148, 10, f"LEFT:{remaining:02d}", (74, 222, 128), scale=2)

        # Twinkling stars in background
        for si, (sx, sy) in enumerate(stars):
            if (frame_idx + si) % 7 != 0:
                c = (51, 65, 85) if (si + frame_idx // 3) % 2 == 0 else (30, 41, 59)
                draw.rectangle((sx, sy, sx + 1, sy + 1), fill=c)

        # Draw contribution grid
        for c in range(cols):
            for r in range(7):
                lvl = alive[c][r]
                x0 = origin_x + c * step
                y0 = origin_y + r * step
                col_rgb = LEVEL_COLORS[lvl]
                draw.rectangle((x0, y0, x0 + cell - 1, y0 + cell - 1), fill=col_rgb)
                if lvl >= 2:
                    # Crisp 2px pixel highlight on active blocks
                    draw.rectangle((x0 + 1, y0 + 1, x0 + cell - 4, y0 + 2), fill=(134, 239, 172))

        # Draw lasers
        for lz in lasers:
            lx, ly = int(lz["x"]), int(lz["y"])
            draw.rectangle((lx - 1, ly - 10, lx + 1, ly + 2), fill=(56, 189, 248))
            draw.rectangle((lx, ly - 8, lx, ly), fill=(254, 240, 138))

        # Draw explosions
        for ex in explosions:
            ex_x, ex_y, age = ex["x"], ex["y"], ex["age"]
            spread = 3 + age * 4
            color = (253, 224, 71) if age < 2 else (251, 113, 133) if age < 4 else (56, 189, 248)
            for dx, dy in [(-1, -1), (1, -1), (-1, 1), (1, 1), (0, -1), (0, 1), (-1, 0), (1, 0)]:
                px = ex_x + dx * spread
                py = ex_y + dy * spread
                draw.rectangle((px - 1, py - 1, px + 1, py + 1), fill=color)

        # Draw pixel starfighter
        sx0 = int(ship_x) - 13
        sy0 = ship_y
        ship_pal = {"W": (248, 250, 252), "C": (56, 189, 248), "A": (245, 158, 11)}
        for sr, srow in enumerate(SHIP_SPRITE):
            for sc, ch in enumerate(srow):
                if ch in ship_pal:
                    draw.rectangle(
                        (sx0 + sc * 3, sy0 + sr * 3, sx0 + (sc + 1) * 3 - 1, sy0 + (sr + 1) * 3 - 1),
                        fill=ship_pal[ch],
                    )
        # Animated thruster flame
        flame_h = 6 if frame_idx % 2 == 0 else 10
        flame_col = (251, 146, 60) if frame_idx % 2 == 0 else (253, 224, 71)
        draw.rectangle((int(ship_x) - 3, sy0 + 21, int(ship_x) + 1, sy0 + 21 + flame_h), fill=flame_col)

        if banner_text:
            bw = len(banner_text) * 8 + 24
            bx = (W - bw) // 2
            by = origin_y + 34
            draw.rectangle((bx, by, bx + bw, by + 26), fill=(15, 23, 42), outline=(253, 224, 71), width=2)
            draw_pixel_text(draw, bx + 12, by + 8, banner_text, (253, 224, 71), scale=2)

        return im

    max_frames = 220
    frame_idx = 0
    while frame_idx < max_frames:
        # Advance ship toward current target
        if target_idx < len(targets):
            tc, tr, tlvl = targets[target_idx]
            tx = origin_x + tc * step + cell / 2
            diff = tx - ship_x
            max_speed = 18.0
            if abs(diff) <= max_speed:
                ship_x = tx
                if cooldown <= 0:
                    lasers.append({"x": ship_x, "y": float(ship_y - 4), "col": tc, "row": tr, "lvl": tlvl})
                    target_idx += 1
                    cooldown = 2
            else:
                ship_x += max_speed if diff > 0 else -max_speed
        if cooldown > 0:
            cooldown -= 1

        # Move lasers upward & detect hits
        next_lasers = []
        for lz in lasers:
            lz["y"] -= 24.0
            target_y = origin_y + lz["row"] * step + cell / 2
            if lz["y"] <= target_y:
                if alive[lz["col"]][lz["row"]] > 0:
                    alive[lz["col"]][lz["row"]] = 0
                    score += lz["lvl"] * 100
                    remaining = max(0, remaining - 1)
                    explosions.append({
                        "x": int(origin_x + lz["col"] * step + cell // 2),
                        "y": int(target_y),
                        "age": 0,
                    })
            else:
                next_lasers.append(lz)
        lasers = next_lasers

        # Age explosions
        next_ex = []
        for ex in explosions:
            ex["age"] += 1
            if ex["age"] <= 5:
                next_ex.append(ex)
        explosions = next_ex

        frames.append(draw_frame(frame_idx))
        frame_idx += 1

        if target_idx >= len(targets) and not lasers and not explosions:
            break

    # Victory blink frames before seamless loop restart
    for v in range(14):
        frames.append(draw_frame(frame_idx + v, banner_text="STAGE CLEAR" if v % 4 < 3 else None))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    # Adaptive quantization per frame for crisp GIF output
    q_frames = [f.quantize(colors=64, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE) for f in frames]
    q_frames[0].save(
        out_path,
        save_all=True,
        append_images=q_frames[1:],
        duration=65,
        loop=0,
        optimize=True,
    )
    print(f"Wrote {out_path} ({out_path.stat().st_size} bytes, {len(frames)} frames, targets={len(targets)})")


if __name__ == "__main__":
    grid = fetch_contributions(USERNAME)
    render_gif(grid)
