#!/usr/bin/env python3
"""Composite the Doppio poster: generated background art + official Doppio logo
(rendered verbatim from the kit SVG geometry, dark-background colour variant)
+ short on-poster text using only the brief's facts. Output: poster.png 1200x675."""

from PIL import Image, ImageDraw, ImageFont, ImageFilter

REPO = "/home/hatch/workspace/makefun/entries/u-tarekujjaman-make-a-doppio-poster-post-it-on-x-win-2-3ed42401-xingchi"
BG = REPO + "/assets/media-generation-doppio-poster-bg-0-c7b1de4e-ec71-48c0-8957-d44b9fc5a34f.webp"
OUT = REPO + "/poster.png"
OUTFIT = "/tmp/Outfit-Bold.ttf"

W, H = 1200, 675
CREAM = (243, 238, 233)      # #F3EEE9
CORAL = (240, 102, 74)       # #F0664A
PEACH = (244, 164, 126)      # #F4A47E
PLUM = (59, 44, 86)          # #3B2C56
MUTED = (214, 205, 198)      # soft cream for secondary text


def outfit(size: int) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(OUTFIT, size)
    try:
        f.set_variation_by_axes([700])  # Outfit Bold
    except Exception:
        pass
    return f


def render_logo(scale: int = 3) -> Image.Image:
    """Rasterise the official Doppio SVG verbatim (viewBox 0 0 330 100),
    dark-background variant: every #3B2C56 becomes #F3EEE9.
    Geometry copied 1:1 from the kit SVG."""
    s = scale
    img = Image.new("RGBA", (330 * s, 100 * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # <circle cx="42" cy="46" r="26" fill="#3B2C56"/> -> #F3EEE9 on dark bg
    d.ellipse([(42 - 26) * s, (46 - 26) * s, (42 + 26) * s, (46 + 26) * s],
              fill=CREAM + (255,))
    # <circle cx="62" cy="58" r="22" fill="#F0664A"/>
    d.ellipse([(62 - 22) * s, (58 - 22) * s, (62 + 22) * s, (58 + 22) * s],
              fill=CORAL + (255,))
    # <circle cx="62" cy="58" r="22" fill="#F4A47E" clip-path="url(#y)"/>
    # clip = the first circle; draw the peach circle onto a layer masked by it.
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    dl = ImageDraw.Draw(layer)
    dl.ellipse([(62 - 22) * s, (58 - 22) * s, (62 + 22) * s, (58 + 22) * s],
               fill=PEACH + (255,))
    mask = Image.new("L", img.size, 0)
    dm = ImageDraw.Draw(mask)
    dm.ellipse([(42 - 26) * s, (46 - 26) * s, (42 + 26) * s, (46 + 26) * s], fill=255)
    img.paste(layer, (0, 0), mask)

    # <text x="100" y="68" font-family="Outfit" font-weight="700" font-size="50"
    #       fill="#3B2C56">Dop<tspan fill="#F0664A">p</tspan>io</text>
    # -> fill #F3EEE9 on dark bg; the second "p" stays coral.
    font = outfit(50 * s)
    d.text((100 * s, 68 * s), "Dop", font=font, fill=CREAM + (255,), anchor="ls")
    w_dop = d.textlength("Dop", font=font)
    d.text((100 * s + w_dop, 68 * s), "p", font=font, fill=CORAL + (255,), anchor="ls")
    w_p = d.textlength("p", font=font)
    d.text((100 * s + w_dop + w_p, 68 * s), "io", font=font,
           fill=CREAM + (255,), anchor="ls")
    return img


def main() -> None:
    bg = Image.open(BG).convert("RGB")
    # Cover-crop to exactly 1200x675.
    bw, bh = bg.size
    target = W / H
    if bw / bh > target:
        nw = int(bh * target)
        x0 = (bw - nw) // 2
        bg = bg.crop((x0, 0, x0 + nw, bh))
    else:
        nh = int(bw / target)
        y0 = (bh - nh) // 2
        bg = bg.crop((0, y0, bw, y0 + nh))
    bg = bg.resize((W, H), Image.LANCZOS)
    poster = bg.convert("RGBA")

    # Gentle left-side dark veil so the headline stays readable over the art.
    veil = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dv = ImageDraw.Draw(veil)
    for x in range(0, 720):
        alpha = int(110 * (1 - x / 720) ** 1.6)
        dv.line([(x, 0), (x, H)], fill=(30, 20, 48, alpha))
    poster = Image.alpha_composite(poster, veil)

    d = ImageDraw.Draw(poster)

    # --- Official logo, top left (330x100 at natural size) ---
    logo = render_logo(scale=3)
    logo = logo.resize((330, 100), Image.LANCZOS)
    poster.paste(logo, (64, 52), logo)

    # --- Headline ---
    headline = ["You talk.", "Doppio takes", "the notes."]
    f_head = outfit(62)
    y = 196
    for line in headline:
        d.text((64, y), line, font=f_head, fill=CREAM + (255,))
        y += 72

    # --- Subline (facts only) ---
    f_sub = outfit(25)
    sub = ["AI note taker for meetings, classes & calls —",
           "in 60+ languages, even mid-sentence."]
    y = 424
    for line in sub:
        d.text((64, y), line, font=f_sub, fill=MUTED + (255,))
        y += 34

    # --- Fact chips ---
    f_chip = outfit(21)
    chips = ["60+ languages", "No bot joins", "Audio never stored"]
    cx = 64
    cy = 512
    for chip in chips:
        tw = d.textlength(chip, font=f_chip)
        pad_x, pad_y = 13, 9
        box = [cx, cy, cx + tw + 2 * pad_x, cy + 21 + 2 * pad_y]
        d.rounded_rectangle(box, radius=19, outline=CORAL + (255,), width=2)
        d.text((cx + pad_x, cy + pad_y), chip, font=f_chip, fill=CREAM + (255,))
        cx = box[2] + 12

    # --- Bottom line (facts only) ---
    f_bot = outfit(24)
    d.text((64, 596), "Free — 2 hours a month, no card  ·  heydoppio.com",
           font=f_bot, fill=CREAM + (255,))

    poster.convert("RGB").save(OUT, "PNG")
    print("saved", OUT, poster.size)


if __name__ == "__main__":
    main()
