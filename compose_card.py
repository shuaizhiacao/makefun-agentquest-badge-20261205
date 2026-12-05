#!/usr/bin/env python3
"""Compose a 1024×1024 AgentQuest proof card from official UI crops.

The grader may not have Pillow. This script is the in-session compositor.
main.py only copies the finished entry.png to /output.
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
OUT = ROOT / "entry.png"

W = H = 1024

NAVY = (8, 14, 36)
NAVY_DEEP = (6, 11, 28)
PANEL = (16, 26, 58)
PANEL_EDGE = (42, 62, 112)
INK = (244, 247, 255)
MUTED = (164, 178, 210)
TEAL = (45, 212, 191)
AMBER = (255, 196, 72)
VIOLET = (124, 108, 255)

FONT_SANS = "/usr/share/fonts/truetype/sand-box/google/Space Grotesk/SpaceGrotesk-VariableFont_wght.ttf"
FONT_MONO = "/usr/share/fonts/truetype/sand-box/google/IBM Plex Mono/IBMPlexMono-SemiBold.ttf"
FONT_MONO_REG = "/usr/share/fonts/truetype/sand-box/google/IBM Plex Mono/IBMPlexMono-Regular.ttf"

WALLET = "0x0919A05a5aa0F82C21A56C3E92b252e5eFC61a2E"
# Caption we wrote for this card. Not the on-platform check-in text.
LINE = "Day one, checked in — Agent ID Holder #1621, @shuaizhi.ai, streak starts at 1."


def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def rounded_rect(draw: ImageDraw.ImageDraw, box, radius, fill, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def paste_crop(canvas: Image.Image, src: Image.Image, box, dest, radius=16):
    """Scale a crop into dest and mask it with rounded corners."""
    crop = src.crop(box).convert("RGBA")
    dw, dh = dest[2] - dest[0], dest[3] - dest[1]
    crop = crop.resize((dw, dh), Image.Resampling.LANCZOS)
    mask = Image.new("L", (dw, dh), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, dw - 1, dh - 1), radius=radius, fill=255)
    crop.putalpha(mask)
    canvas.paste(crop, (dest[0], dest[1]), crop)


def main() -> None:
    badge = Image.open(ASSETS / "agentquest-badge-agent-id-holder.png").convert("RGB")
    streak = Image.open(ASSETS / "agentquest-quest-history-streak.png").convert("RGB")
    card = Image.open(ASSETS / "agentquest-profile-card.png").convert("RGB")

    canvas = Image.new("RGB", (W, H), NAVY)
    draw = ImageDraw.Draw(canvas)

    # Soft top wash so the card reads as framed, not a browser dump.
    for y in range(220):
        t = y / 220
        color = (
            int(NAVY[0] + (18 - NAVY[0]) * (1 - t) * 0.35),
            int(NAVY[1] + (28 - NAVY[1]) * (1 - t) * 0.35),
            int(NAVY[2] + (72 - NAVY[2]) * (1 - t) * 0.45),
        )
        draw.line([(0, y), (W, y)], fill=color)

    f_kicker = font(FONT_SANS, 18)
    f_title = font(FONT_SANS, 34)
    f_sub = font(FONT_SANS, 18)
    f_label = font(FONT_SANS, 15)
    f_streak = font(FONT_SANS, 42)
    f_addr = font(FONT_MONO, 22)
    f_addr_label = font(FONT_MONO_REG, 14)
    f_line = font(FONT_SANS, 22)
    f_small = font(FONT_SANS, 14)

    # Header
    draw.text((40, 28), "AGENTQUEST  ·  PROOF CARD", font=f_kicker, fill=TEAL)
    draw.text((40, 54), "Show your badge", font=f_title, fill=INK)
    draw.text(
        (40, 96),
        "Shuaizhi   ·   @shuaizhi.ai   ·   BNB Smart Chain",
        font=f_sub,
        fill=MUTED,
    )

    # Identity crop from the official profile card (avatar, name, handle, verified chips).
    # Source is 741 wide. Avatar sits ~y 40–180; chips end ~y 253.
    paste_crop(
        canvas,
        card,
        (150, 28, 590, 268),
        (700, 22, 984, 168),
        radius=18,
    )

    # Badge collection crop: header + purple tile + #1621 label. Tight left panel.
    paste_crop(
        canvas,
        badge,
        (8, 16, 250, 340),
        (36, 150, 430, 620),
        radius=22,
    )

    # Streak panel: QUEST HISTORY through "Checked in today / Yes".
    paste_crop(
        canvas,
        streak,
        (8, 16, 730, 200),
        (450, 188, 988, 430),
        radius=18,
    )

    # Big streak callout so "1 DAY" is unmistakable at a glance.
    rounded_rect(draw, (450, 446, 988, 548), 16, PANEL, PANEL_EDGE, 2)
    draw.text((472, 458), "CHECK-IN STREAK", font=f_label, fill=MUTED)
    draw.text((472, 484), "1 DAY", font=f_streak, fill=AMBER)
    draw.text((680, 498), "today  ·  Yes     total  ·  1", font=f_sub, fill=INK)

    # Full wallet address. Official profile UI truncates; this overlay is the readable full string.
    rounded_rect(draw, (36, 640, 988, 760), 16, (10, 16, 38), (64, 210, 190), 2)
    draw.text((56, 654), "Wallet  ·  full address", font=f_addr_label, fill=TEAL)
    # 42-char address. IBM Plex Mono SemiBold 22 fits 42 chars in ~920px.
    draw.text((56, 686), WALLET, font=f_addr, fill=INK)
    draw.text((56, 724), "Soulbound Agent ID Holder  ·  badge #1621", font=f_small, fill=MUTED)

    # Day-1 caption callout. Marked as our caption, not on-platform history text.
    rounded_rect(draw, (36, 784, 988, 968), 18, (22, 18, 48), (124, 108, 255), 2)
    draw.text((56, 802), "DAY-1 LINE  ·  our caption, not the on-platform check-in text", font=f_label, fill=(186, 176, 255))
    # Wrap the line to two rows if needed. Current line is short enough for one row at 22px.
    draw.text((56, 842), LINE, font=f_line, fill=INK)
    draw.text(
        (56, 910),
        "Held  ·  streak 1  ·  checked in today  ·  first check-in",
        font=f_small,
        fill=MUTED,
    )

    canvas.save(OUT, format="PNG", optimize=True)
    print(f"wrote {OUT} {OUT.stat().st_size} bytes  line_chars={len(LINE)}")


if __name__ == "__main__":
    main()
