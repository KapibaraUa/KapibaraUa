#!/usr/bin/env python3
"""
build_hero.py — Generates the 16-bit pixel-art cartridge hero banner (assets/hero-pixel.svg)
with Artem's real avatar converted into a crisp 16-bit RPG pixel portrait and an animated
pixel-art Odesa night sea + lighthouse + bobbing capybara diorama.
"""

from __future__ import annotations

from pathlib import Path
from PIL import Image, ImageEnhance

ROOT = Path(__file__).resolve().parent.parent
AVATAR_SRC = Path(
    r"C:\Users\artem\.gemini\antigravity\brain\151a0f27-3ec5-4522-b0f6-8ebb1b647c1b\.user_uploaded\media_1798069979404_f51318ac.jpg"
)
OUT_SVG = ROOT / "assets" / "hero-pixel.svg"


def build_pixel_avatar_rects(avatar_path: Path, x0: int, y0: int, grid: int = 35, px: int = 4) -> str:
    """Convert the uploaded meme portrait into a crisp 16-bit quantized SVG pixel mosaic."""
    im = Image.open(avatar_path).convert("RGB")
    w, h = im.size
    # Square crop framing head + giant round white Adidas orb + shrugging hands
    size = int(min(w, h) * 0.88)
    left = int((w - size) * 0.56)
    top = int(h * 0.01)
    im = im.crop((left, top, left + size, top + size))
    im = ImageEnhance.Sharpness(im).enhance(1.4)
    im = ImageEnhance.Contrast(im).enhance(1.18)
    im = ImageEnhance.Color(im).enhance(1.12)
    small = im.resize((grid, grid), Image.Resampling.BILINEAR)
    # Quantize to 28 crisp retro colors (keeps face, black stripes & white orb super readable)
    quant = small.quantize(colors=28, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB")

    rects: list[str] = []
    # Merge horizontal runs of identical colors for compact SVG
    for row in range(grid):
        col = 0
        while col < grid:
            r, g, b = quant.getpixel((col, row))
            run = 1
            while col + run < grid and quant.getpixel((col + run, row)) == (r, g, b):
                run += 1
            color = f"#{r:02x}{g:02x}{b:02x}"
            rects.append(
                f'<rect x="{x0 + col * px}" y="{y0 + row * px}" width="{run * px}" height="{px}" fill="{color}"/>'
            )
            col += run
    return "\n      ".join(rects)


def px_grid_to_rects(rows: list[str], palette: dict[str, str], x0: int, y0: int, px: int) -> str:
    rects: list[str] = []
    for r_idx, row in enumerate(rows):
        c = 0
        n = len(row)
        while c < n:
            ch = row[c]
            if ch in palette:
                run = 1
                while c + run < n and row[c + run] == ch:
                    run += 1
                rects.append(
                    f'<rect x="{x0 + c * px}" y="{y0 + r_idx * px}" width="{run * px}" height="{px}" fill="{palette[ch]}"/>'
                )
                c += run
            else:
                c += 1
    return "\n      ".join(rects)


def build_hero_svg() -> str:
    avatar_rects = build_pixel_avatar_rects(AVATAR_SRC, x0=30, y0=40, grid=35, px=4)

    # Hand-crafted 16-bit pixel Odesa lighthouse on pier (4px pixel unit)
    lighthouse_art = [
        "....YY....",
        "...YWWY...",
        "...RRRR...",
        "...WWWW...",
        "...RRRR...",
        "..WWWWWW..",
        "..RRRRRR..",
        "..WWWWWW..",
        "..RRRRRR..",
        ".WWWWWWWW.",
        ".DDDDDDDD.",
        "DDDDDDDDDD",
    ]
    lh_pal = {
        "Y": "#fde047",
        "W": "#fef3c7",
        "R": "#f43f5e",
        "D": "#334155",
    }
    lighthouse_rects = px_grid_to_rects(lighthouse_art, lh_pal, x0=790, y0=84, px=4)

    # Hand-crafted 16-bit pixel Capybara wearing mini aviator goggles + tangerine on head (4px unit)
    capy_art = [
        "......G.......",
        ".....OOO......",
        "....OOYOO.....",
        "..BB.....BB...",
        ".BCCCCCCCCCB..",
        ".BKKKKWKKKKB..",
        ".BKGGKKKGGKB..",
        ".BKKKKKKKKKB..",
        "BCCCCCCCCCCCB.",
        "BCCCCCNNCCCCB.",
        "BCCCCCCCCCCCB.",
        ".BCCCCCCCCCB..",
    ]
    capy_pal = {
        "G": "#4ade80",  # tangerine leaf
        "O": "#f97316",  # tangerine
        "Y": "#fdba74",  # tangerine highlight
        "B": "#78350f",  # dark fur outline
        "C": "#b45309",  # warm capybara brown
        "K": "#1e293b",  # goggle frame
        "W": "#38bdf8",  # goggle glint / bridge
        "N": "#451a03",  # cute snout
    }
    capy_rects = px_grid_to_rects(capy_art, capy_pal, x0=672, y0=106, px=4)

    # Pixel Crescent Moon (4px unit)
    moon_art = [
        "..YYY.",
        ".YY...",
        "YY....",
        "YY....",
        ".YY...",
        "..YYY.",
    ]
    moon_rects = px_grid_to_rects(moon_art, {"Y": "#fef08a"}, x0=656, y0=50, px=4)

    # Pixel skill cartridge chips
    chips = [
        ("PYTHON", "#38bdf8", "#0c2233"),
        ("TYPESCRIPT", "#60a5fa", "#111f38"),
        ("C# / .NET", "#c084fc", "#231538"),
        ("FFMPEG", "#4ade80", "#0f291e"),
        ("GEMINI AI", "#fbbf24", "#2b210d"),
    ]
    chip_svg_parts: list[str] = []
    cx = 200
    cy = 148
    for label, fg, bg in chips:
        w = len(label) * 7 + 16
        chip_svg_parts.append(
            f'<g transform="translate({cx},{cy})">'
            f'<rect x="0" y="0" width="{w}" height="22" fill="{bg}" stroke="{fg}" stroke-width="1.5"/>'
            f'<rect x="2" y="2" width="{w - 4}" height="2" fill="{fg}" fill-opacity="0.25"/>'
            f'<text x="{w // 2}" y="15" text-anchor="middle" fill="{fg}" font-size="10.5" font-weight="700" class="mono">{label}</text>'
            f"</g>"
        )
        cx += w + 8
    chips_svg = "\n    ".join(chip_svg_parts)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 220" width="880" height="220" shape-rendering="crispEdges" role="img" aria-label="KapibaraUa 16-bit Pixel Cartridge">
  <defs>
    <clipPath id="dioramaClip">
      <rect x="640" y="36" width="212" height="148"/>
    </clipPath>
    <linearGradient id="skyGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#0b1021"/>
      <stop offset="65%" stop-color="#15203b"/>
      <stop offset="100%" stop-color="#1e293b"/>
    </linearGradient>
    <linearGradient id="beamGrad" x1="100%" y1="50%" x2="0%" y2="50%">
      <stop offset="0%" stop-color="#fde047" stop-opacity="0.65"/>
      <stop offset="100%" stop-color="#fde047" stop-opacity="0"/>
    </linearGradient>
  </defs>

  <style>
    .mono {{ font-family: 'Cascadia Mono', 'JetBrains Mono', 'Fira Code', ui-monospace, Consolas, monospace; }}

    @keyframes bobCapy {{
      0%, 100% {{ transform: translateY(0px); }}
      50% {{ transform: translateY(-4px); }}
    }}
    @keyframes waveA {{
      0% {{ transform: translateX(0px); }}
      100% {{ transform: translateX(-32px); }}
    }}
    @keyframes waveB {{
      0% {{ transform: translateX(-32px); }}
      100% {{ transform: translateX(0px); }}
    }}
    @keyframes beamPulse {{
      0%, 100% {{ opacity: 0.9; }}
      50% {{ opacity: 0.2; }}
    }}
    @keyframes twinkle {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.2; }}
    }}
    @keyframes ledBlink {{
      0%, 49% {{ opacity: 1; }}
      50%, 100% {{ opacity: 0.25; }}
    }}

    .capy {{ animation: bobCapy 2.6s steps(4, end) infinite; }}
    .wA {{ animation: waveA 3.2s steps(8, end) infinite; }}
    .wB {{ animation: waveB 4.4s steps(8, end) infinite; }}
    .beam {{ animation: beamPulse 3s ease-in-out infinite; }}
    .star1 {{ animation: twinkle 2.1s steps(2, end) infinite; }}
    .star2 {{ animation: twinkle 2.9s steps(2, end) infinite 0.7s; }}
    .led {{ animation: ledBlink 1.4s steps(1, end) infinite; }}
  </style>

  <!-- Retro Game Cartridge Outer Shell -->
  <rect x="0" y="0" width="880" height="220" fill="#141824"/>
  <!-- Chunky Pixel Bevel Border -->
  <rect x="2" y="2" width="876" height="216" fill="none" stroke="#334155" stroke-width="4"/>
  <rect x="6" y="6" width="868" height="208" fill="#0d1117" stroke="#1e293b" stroke-width="2"/>

  <!-- Top Cartridge Grip Ridges & Header Strip -->
  <rect x="8" y="8" width="864" height="20" fill="#161d2e"/>
  <rect x="8" y="28" width="864" height="2" fill="#29354d"/>
  <!-- Grip bars left -->
  <rect x="18" y="13" width="28" height="3" fill="#334155"/>
  <rect x="18" y="19" width="28" height="3" fill="#334155"/>
  <text x="58" y="22" fill="#94a3b8" font-size="10.5" font-weight="700" class="mono" letter-spacing="1.2">CART-01 // ODESA_DEV_EDITION</text>

  <!-- Right Live LED -->
  <rect class="led" x="756" y="14" width="8" height="8" fill="#4ade80"/>
  <text x="770" y="22" fill="#4ade80" font-size="10.5" font-weight="700" class="mono">P1 ONLINE</text>

  <!-- ==================== LEFT: REAL 16-BIT PIXELATED AVATAR ==================== -->
  <g>
    <!-- RPG Character Portrait Frame -->
    <rect x="24" y="36" width="152" height="152" fill="#1e293b"/>
    <rect x="26" y="38" width="148" height="148" fill="#0f172a" stroke="#f59e0b" stroke-width="2"/>
    <g>
      {avatar_rects}
    </g>
    <!-- Corner pixel rivets -->
    <rect x="26" y="38" width="4" height="4" fill="#fde047"/>
    <rect x="170" y="38" width="4" height="4" fill="#fde047"/>
    <rect x="26" y="182" width="4" height="4" fill="#fde047"/>
    <rect x="170" y="182" width="4" height="4" fill="#fde047"/>
    <!-- RPG Level Pill below portrait -->
    <rect x="24" y="192" width="152" height="16" fill="#1e293b"/>
    <text x="100" y="203.5" text-anchor="middle" fill="#fde047" font-size="10" font-weight="700" class="mono" letter-spacing="1">LVL 99 · BIG BOSS</text>
  </g>

  <!-- ==================== CENTER: RETRO TITLE & BIO ==================== -->
  <g>
    <!-- Pixel Heart + Location -->
    <rect x="202" y="42" width="4" height="4" fill="#fb7185"/>
    <rect x="210" y="42" width="4" height="4" fill="#fb7185"/>
    <rect x="200" y="46" width="16" height="4" fill="#fb7185"/>
    <rect x="202" y="50" width="12" height="4" fill="#fb7185"/>
    <rect x="206" y="54" width="4" height="4" fill="#fb7185"/>
    <text x="224" y="53" fill="#94a3b8" font-size="11.5" font-weight="700" class="mono" letter-spacing="1.2">ARTEM · ODESA, UKRAINE</text>

    <!-- Chunky Retro Drop-Shadow Title -->
    <text x="203" y="99" fill="#b45309" font-size="40" font-weight="900" class="mono" letter-spacing="2">KAPIBARAUA</text>
    <text x="200" y="96" fill="#fef3c7" font-size="40" font-weight="900" class="mono" letter-spacing="2">KAPIBARAUA</text>

    <!-- Honest non-slop tagline -->
    <text x="200" y="119" fill="#38bdf8" font-size="11.8" font-weight="700" class="mono">&gt; Big Boss of engineering · Odesa = capital of world)</text>
    <text x="200" y="136" fill="#94a3b8" font-size="11.2" class="mono">  AI stream clippers, full-stack web, .NET, animals &amp; dice.</text>

    <!-- Crisp Pixel Chips -->
    {chips_svg}

    <!-- Bottom cartridge hint -->
    <text x="200" y="198" fill="#64748b" font-size="10.5" class="mono">↓ LIVE COMMIT INVADERS ARCADE · UPDATED DAILY FROM REAL COMMITS</text>
  </g>

  <!-- ==================== RIGHT: ANIMATED 16-BIT ODESA NIGHT SEA DIORAMA ==================== -->
  <g>
    <rect x="636" y="34" width="220" height="152" fill="#1e293b"/>
    <g clip-path="url(#dioramaClip)">
      <rect x="640" y="36" width="212" height="148" fill="url(#skyGrad)"/>

      <!-- Pixel Stars -->
      <rect class="star1" x="698" y="48" width="4" height="4" fill="#fef08a"/>
      <rect class="star2" x="742" y="56" width="4" height="4" fill="#e2e8f0"/>
      <rect class="star1" x="772" y="44" width="4" height="4" fill="#bae6fd"/>
      <rect class="star2" x="828" y="54" width="4" height="4" fill="#fef08a"/>
      <rect class="star1" x="716" y="72" width="4" height="4" fill="#cbd5e1"/>

      <!-- Pixel Moon -->
      {moon_rects}

      <!-- Animated Lighthouse Golden Light Cone -->
      <polygon class="beam" points="804,88 640,56 640,118 804,96" fill="url(#beamGrad)"/>

      <!-- Distant Black Sea Horizon -->
      <rect x="640" y="128" width="212" height="56" fill="#0f3d4c"/>
      <rect x="640" y="128" width="212" height="4" fill="#14b8a6" fill-opacity="0.45"/>

      <!-- Pixel Pier & Odesa Lighthouse -->
      <rect x="780" y="128" width="72" height="12" fill="#1e293b"/>
      {lighthouse_rects}

      <!-- Animated Bobbing Pixel Capybara in Goggles + Tangerine -->
      <g class="capy">
        {capy_rects}
      </g>

      <!-- Animated Pixel Waves Foreground (Row 1) -->
      <g class="wA">
        <rect x="640" y="148" width="260" height="36" fill="#0e4f5c"/>
        <rect x="644" y="144" width="16" height="4" fill="#2dd4bf"/>
        <rect x="676" y="144" width="16" height="4" fill="#2dd4bf"/>
        <rect x="708" y="144" width="16" height="4" fill="#2dd4bf"/>
        <rect x="740" y="144" width="16" height="4" fill="#2dd4bf"/>
        <rect x="772" y="144" width="16" height="4" fill="#2dd4bf"/>
        <rect x="804" y="144" width="16" height="4" fill="#2dd4bf"/>
        <rect x="836" y="144" width="16" height="4" fill="#2dd4bf"/>
        <rect x="868" y="144" width="16" height="4" fill="#2dd4bf"/>
      </g>

      <!-- Animated Pixel Waves Foreground (Row 2) -->
      <g class="wB">
        <rect x="640" y="164" width="260" height="24" fill="#0a3340"/>
        <rect x="656" y="160" width="20" height="4" fill="#14b8a6"/>
        <rect x="688" y="160" width="20" height="4" fill="#14b8a6"/>
        <rect x="720" y="160" width="20" height="4" fill="#14b8a6"/>
        <rect x="752" y="160" width="20" height="4" fill="#14b8a6"/>
        <rect x="784" y="160" width="20" height="4" fill="#14b8a6"/>
        <rect x="816" y="160" width="20" height="4" fill="#14b8a6"/>
        <rect x="848" y="160" width="20" height="4" fill="#14b8a6"/>
        <rect x="880" y="160" width="20" height="4" fill="#14b8a6"/>
      </g>
    </g>
    <rect x="640" y="36" width="212" height="148" fill="none" stroke="#2dd4bf" stroke-width="2"/>
    <rect x="636" y="192" width="220" height="16" fill="#1e293b"/>
    <text x="746" y="203.5" text-anchor="middle" fill="#2dd4bf" font-size="10" font-weight="700" class="mono">BLACK SEA · 46.48°N 30.72°E</text>
  </g>
</svg>
'''


if __name__ == "__main__":
    OUT_SVG.parent.mkdir(parents=True, exist_ok=True)
    OUT_SVG.write_text(build_hero_svg(), encoding="utf-8")
    print(f"Wrote {OUT_SVG} ({OUT_SVG.stat().st_size} bytes)")
