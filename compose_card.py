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
LINE = "Day one, checked in. Holder #1621, @shuaizhi.ai — the streak starts at one."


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


def fit_font(path: str, text: str, max_width: int, start: int, minimum: int) -> ImageFont.FreeTypeFont:
    size = start
    while size > minimum and font(path, size).getlength(text) > max_width:
        size -= 1
    return font(path, size)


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

    f_kicker = font(FONT_SANS, 16)
    f_title = font(FONT_SANS, 32)
    f_sub = font(FONT_SANS, 17)
    f_label = font(FONT_SANS, 14)
    f_streak = font(FONT_SANS, 46)
    f_small = font(FONT_SANS, 14)

    # Header. Identity crop sits on the right, so the title stays on the left.
    draw.text((36, 22), "AGENTQUEST  ·  PROOF CARD", font=f_kicker, fill=TEAL)
    draw.text((36, 46), "Show your badge", font=f_title, fill=INK)
    draw.text((36, 86), "Shuaizhi   ·   @shuaizhi.ai", font=f_sub, fill=MUTED)

    # Official profile header: avatar, Shuaizhi, @shuaizhi.ai, verified chips.
    paste_crop(canvas, card, (168, 32, 572, 262), (668, 16, 988, 148), radius=16)

    # Official badge card, cropped to the tile and #1621 label (source x 12–236, y 22–334).
    # Scaled up so Badge #1621 and the soulbound line stay readable.
    # Bottom stops above the wallet bar so "View on BscScan" is not covered.
    paste_crop(canvas, badge, (12, 22, 236, 334), (28, 122, 470, 568), radius=20)

    # Official quest history: section title plus the three check-in rows.
    # Source title is y 31–40; row bands are y 70–82, 104–114, 139–150.
    # Bottom stops at y 168 so Quest Sparks (y 173+) is excluded.
    paste_crop(canvas, streak, (16, 22, 728, 168), (488, 160, 996, 408), radius=16)

    # Large streak readout under the official "1 day" row.
    rounded_rect(draw, (488, 422, 996, 568), 16, PANEL, PANEL_EDGE, 2)
    draw.text((508, 436), "CHECK-IN STREAK", font=f_label, fill=MUTED)
    draw.text((508, 466), "1 DAY", font=f_streak, fill=AMBER)
    draw.text((708, 488), "today Yes   ·   total 1", font=f_sub, fill=INK)

    # Full address overlay. The profile UI truncates this string; the overlay does not.
    addr_box = (28, 584, 996, 748)
    rounded_rect(draw, addr_box, 16, (7, 12, 30), (72, 220, 198), 3)
    draw.text((48, 596), "Wallet  ·  full address", font=font(FONT_MONO_REG, 16), fill=TEAL)
    f_addr = fit_font(FONT_MONO.replace("SemiBold", "Bold"), WALLET, 910, 36, 28)
    draw.text((48, 632), WALLET, font=f_addr, fill=INK)
    draw.text((48, 706), "Soulbound Agent ID Holder   ·   badge #1621", font=f_small, fill=MUTED)

    # Day-1 caption. Labeled as our line, not the on-platform check-in history.
    rounded_rect(draw, (28, 768, 996, 992), 18, (20, 16, 46), (140, 122, 255), 2)
    draw.text(
        (48, 788),
        "DAY-1 LINE   ·   our caption, not the on-platform check-in text",
        font=f_label,
        fill=(198, 188, 255),
    )
    f_line = fit_font(FONT_SANS, LINE, 900, 30, 22)
    draw.text((48, 848), LINE, font=f_line, fill=INK)
    draw.text(
        (48, 932),
        "Held   ·   streak 1   ·   checked in today   ·   first check-in",
        font=f_small,
        fill=MUTED,
    )

    canvas.save(OUT, format="PNG", optimize=True)
    print(f"wrote {OUT} {OUT.stat().st_size} bytes  line_chars={len(LINE)}")


if __name__ == "__main__":
    main()
