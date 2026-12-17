"""Night Shift Operator mission patch - original flat screen-print emblem.

Drawn programmatically at 4x and downsampled to 1024x1024 so every letter
is crisp and correctly spelled and the emblem reads at sleeve-patch size.
"""
import math
import random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = 4                      # supersample factor
W = 1024 * S
CX = CY = W // 2

INK    = (10, 26, 54)      # deep navy
INK2   = (16, 42, 82)
TEAL   = (32, 178, 170)
TEAL_D = (18, 110, 116)
CREAM  = (246, 233, 205)
ORANGE = (255, 122, 41)
RED    = (232, 72, 55)
GOLD   = (255, 193, 64)
SKY    = (126, 211, 252)

BLACK = "/usr/share/fonts/truetype/noto/NotoSans-Black.ttf"
COND  = "/usr/share/fonts/truetype/noto/NotoSans-CondensedBlack.ttf"
MONO  = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

def font(path, size):
    return ImageFont.truetype(path, int(size * S))

def star(d, cx, cy, r, fill, rot=-90):
    pts = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.42
        a = math.radians(rot + i * 36)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=fill)

def sparkle(d, cx, cy, r, fill):
    d.polygon([(cx, cy - r), (cx + r * .22, cy - r * .22), (cx + r, cy),
               (cx + r * .22, cy + r * .22), (cx, cy + r),
               (cx - r * .22, cy + r * .22), (cx - r, cy),
               (cx - r * .22, cy - r * .22)], fill=fill)

def arc_text(img, text, radius, center_deg, span_deg, fnt, fill, flip=False):
    """Letterspaced text along a circular arc, each glyph rotated tangentially."""
    n = len(text)
    for i, ch in enumerate(text):
        t = 0 if n == 1 else i / (n - 1) - 0.5
        ang = center_deg + (t * span_deg if not flip else -t * span_deg)
        a = math.radians(ang)
        x, y = CX + radius * math.cos(a), CY + radius * math.sin(a)
        glyph = Image.new("RGBA", (int(160 * S), int(160 * S)), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glyph)
        gd.text((80 * S, 80 * S), ch, font=fnt, fill=fill, anchor="mm")
        rot = -(ang + 90) if not flip else -(ang - 90)
        glyph = glyph.rotate(rot, resample=Image.BICUBIC, center=(80 * S, 80 * S))
        img.alpha_composite(glyph, (int(x - 80 * S), int(y - 80 * S)))

def build():
    img = Image.new("RGBA", (W, W), INK + (255,))
    d = ImageDraw.Draw(img, "RGBA")
    rng = random.Random(317)

    # background: faint stars + corner halftone dots
    for _ in range(150):
        x, y = rng.uniform(0, W), rng.uniform(0, W)
        if math.hypot(x - CX, y - CY) < 500 * S:
            continue
        r = rng.uniform(1.2, 3.2) * S
        d.ellipse([x - r, y - r, x + r, y + r], fill=CREAM + (rng.randint(50, 150),))

    # ---- patch body -------------------------------------------------------
    R = 478 * S
    d.ellipse([CX - R, CY - R, CX + R, CY + R], fill=ORANGE)                 # merrow edge
    r = 458 * S
    d.ellipse([CX - r, CY - r, CX + r, CY + r], fill=INK2)                   # lettering ring
    # stitch dashes on the orange edge
    for i in range(96):
        a = math.radians(i * 360 / 96)
        x1, y1 = CX + 466 * S * math.cos(a), CY + 466 * S * math.sin(a)
        a2 = a + math.radians(1.7)
        x2, y2 = CX + 466 * S * math.cos(a2), CY + 466 * S * math.sin(a2)
        d.line([x1, y1, x2, y2], fill=CREAM, width=int(5 * S))
    r = 372 * S
    d.ellipse([CX - r, CY - r, CX + r, CY + r], fill=(13, 58, 86))           # inner field
    d.ellipse([CX - r, CY - r, CX + r, CY + r], outline=GOLD, width=int(6 * S))

    # clip everything inside the inner field from here
    inner = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    idr = ImageDraw.Draw(inner, "RGBA")

    # retro sunburst rays behind the operator
    for i in range(24):
        a1 = math.radians(i * 15 - 3.4)
        a2 = math.radians(i * 15 + 3.4)
        col = (22, 92, 116, 255) if i % 2 == 0 else (11, 44, 72, 255)
        idr.polygon([(CX, CY - 20 * S),
                     (CX + 380 * S * math.cos(a1), CY - 20 * S + 380 * S * math.sin(a1)),
                     (CX + 380 * S * math.cos(a2), CY - 20 * S + 380 * S * math.sin(a2))],
                    fill=col)

    # horizon stripes (mid-century screen print) low in the field
    for j, (yy, col) in enumerate([(206, RED), (233, ORANGE), (260, GOLD), (287, TEAL)]):
        idr.rectangle([CX - 380 * S, CY + yy * S, CX + 380 * S, CY + (yy + 17) * S], fill=col)

    # stars + crescent moon, upper left
    for (x, y, rr) in [(-268, -238, 17), (-150, -300, 12), (238, -268, 15),
                       (300, -150, 11), (-310, -90, 11), (168, -318, 10)]:
        sparkle(idr, CX + x * S, CY + y * S, rr * S, CREAM)
    mx, my, mr = CX - 238 * S, CY - 196 * S, 62 * S
    moon = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    md = ImageDraw.Draw(moon)
    md.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=GOLD + (255,))
    cut = Image.new("L", (W, W), 0)
    ImageDraw.Draw(cut).ellipse([mx - mr + 46 * S, my - mr - 20 * S,
                                  mx + mr + 46 * S, my + mr - 20 * S], fill=255)
    moon.putalpha(Image.composite(Image.new("L", (W, W), 0), moon.split()[3], cut))
    inner.alpha_composite(moon)
    idr = ImageDraw.Draw(inner, "RGBA")

    # ---- the operator -----------------------------------------------------
    hy = CY - 38 * S                       # head centre
    # shoulders / flight suit
    idr.polygon([(CX - 196 * S, CY + 372 * S), (CX - 168 * S, CY + 168 * S),
                 (CX - 84 * S, CY + 128 * S), (CX + 84 * S, CY + 128 * S),
                 (CX + 168 * S, CY + 168 * S), (CX + 196 * S, CY + 372 * S)], fill=INK)
    idr.polygon([(CX - 196 * S, CY + 372 * S), (CX - 168 * S, CY + 168 * S),
                 (CX - 84 * S, CY + 128 * S), (CX - 30 * S, CY + 150 * S),
                 (CX - 60 * S, CY + 372 * S)], fill=(22, 52, 96))
    # collar + chest panel with the 03:17 readout and waveform
    idr.polygon([(CX - 84 * S, CY + 128 * S), (CX + 84 * S, CY + 128 * S),
                 (CX + 52 * S, CY + 196 * S), (CX - 52 * S, CY + 196 * S)], fill=ORANGE)
    idr.rounded_rectangle([CX - 118 * S, CY + 212 * S, CX + 118 * S, CY + 322 * S],
                          radius=26 * S, fill=CREAM)
    idr.rounded_rectangle([CX - 100 * S, CY + 230 * S, CX + 100 * S, CY + 282 * S],
                          radius=14 * S, fill=INK)
    idr.text((CX, CY + 257 * S), "03:17", font=font(MONO, 46), fill=TEAL, anchor="mm")
    wave = [(CX + (-88 + i * 16) * S, CY + (302 + (10 if i % 2 else -10)) * S) for i in range(12)]
    idr.line(wave, fill=RED, width=int(7 * S), joint="curve")
    for i, col in enumerate([RED, GOLD, TEAL]):
        x = CX + (-150 + i * 0) * S
        idr.ellipse([CX - 158 * S, CY + (226 + i * 40) * S, CX - 130 * S, CY + (254 + i * 40) * S],
                    fill=col)
        idr.ellipse([CX + 130 * S, CY + (226 + i * 40) * S, CX + 158 * S, CY + (254 + i * 40) * S],
                    fill=col)

    # neck + head
    idr.rectangle([CX - 42 * S, hy + 118 * S, CX + 42 * S, hy + 172 * S], fill=TEAL_D)
    for i in range(3):
        yy = hy + (128 + i * 16) * S
        idr.line([CX - 42 * S, yy, CX + 42 * S, yy], fill=INK, width=int(5 * S))
    hw, hh = 152 * S, 138 * S
    idr.rounded_rectangle([CX - hw, hy - hh, CX + hw, hy + hh], radius=64 * S, fill=CREAM)
    idr.rounded_rectangle([CX - hw, hy - hh, CX + hw, hy + hh], radius=64 * S,
                          outline=INK, width=int(9 * S))
    # face visor
    idr.rounded_rectangle([CX - 118 * S, hy - 88 * S, CX + 118 * S, hy + 52 * S],
                          radius=52 * S, fill=INK)
    # eyes: two awake teal arcs + pupils
    for ex in (-56, 56):
        idr.ellipse([CX + (ex - 27) * S, hy - 62 * S, CX + (ex + 27) * S, hy - 8 * S], fill=TEAL)
        idr.ellipse([CX + (ex - 11) * S, hy - 50 * S, CX + (ex + 11) * S, hy - 28 * S], fill=INK)
        idr.ellipse([CX + (ex + 6) * S, hy - 56 * S, CX + (ex + 18) * S, hy - 44 * S], fill=CREAM)
    # calm mouth line + cheek vents
    idr.arc([CX - 34 * S, hy + 2 * S, CX + 34 * S, hy + 44 * S], 15, 165, fill=SKY, width=int(8 * S))
    for sx in (-1, 1):
        for i in range(3):
            yy = hy + (76 + i * 18) * S
            idr.line([CX + sx * 62 * S, yy, CX + sx * 104 * S, yy], fill=TEAL_D, width=int(7 * S))
    # forehead lamp
    idr.ellipse([CX - 17 * S, hy - 128 * S, CX + 17 * S, hy - 94 * S], fill=RED)
    idr.ellipse([CX - 17 * S, hy - 128 * S, CX + 17 * S, hy - 94 * S], outline=INK, width=int(5 * S))

    # headset: band, ear cups, mic boom
    idr.arc([CX - 176 * S, hy - 196 * S, CX + 176 * S, hy + 96 * S], 180, 360,
            fill=ORANGE, width=int(30 * S))
    for sx in (-1, 1):
        x0 = CX + sx * 176 * S
        idr.rounded_rectangle([min(x0, x0 + sx * 52 * S), hy - 62 * S,
                               max(x0, x0 + sx * 52 * S), hy + 62 * S],
                              radius=24 * S, fill=ORANGE)
        idr.rounded_rectangle([min(x0, x0 + sx * 52 * S), hy - 62 * S,
                               max(x0, x0 + sx * 52 * S), hy + 62 * S],
                              radius=24 * S, outline=INK, width=int(7 * S))
        idr.ellipse([CX + sx * 202 * S - 15 * S, hy - 15 * S,
                     CX + sx * 202 * S + 15 * S, hy + 15 * S], fill=INK)
    idr.line([CX + 196 * S, hy + 52 * S, CX + 150 * S, hy + 118 * S, CX + 78 * S, hy + 104 * S],
             fill=INK, width=int(13 * S), joint="curve")
    idr.ellipse([CX + 56 * S, hy + 86 * S, CX + 100 * S, hy + 122 * S], fill=RED)
    idr.ellipse([CX + 56 * S, hy + 86 * S, CX + 100 * S, hy + 122 * S], outline=INK, width=int(5 * S))

    # antenna with star
    idr.line([CX - 96 * S, hy - 128 * S, CX - 138 * S, hy - 212 * S], fill=CREAM, width=int(10 * S))
    star(idr, CX - 146 * S, hy - 232 * S, 30 * S, GOLD)

    # orbit ring + satellite, diagonal across the head
    orbit = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    od = ImageDraw.Draw(orbit)
    od.ellipse([CX - 302 * S, hy - 102 * S, CX + 302 * S, hy + 102 * S],
               outline=SKY, width=int(9 * S))
    orbit = orbit.rotate(16, resample=Image.BICUBIC, center=(CX, hy))
    inner.alpha_composite(orbit)
    idr = ImageDraw.Draw(inner, "RGBA")
    # satellite at upper-right end of the tilted orbit
    a = math.radians(-16)
    sxp = CX + 302 * S * math.cos(a)
    syp = hy + 302 * S * math.sin(a)
    idr.rounded_rectangle([sxp - 26 * S, syp - 20 * S, sxp + 26 * S, syp + 20 * S],
                          radius=8 * S, fill=CREAM, outline=INK, width=int(5 * S))
    for sgn in (-1, 1):
        x0 = sxp + sgn * 30 * S
        idr.rectangle([min(x0, x0 + sgn * 34 * S), syp - 15 * S,
                       max(x0, x0 + sgn * 34 * S), syp + 15 * S], fill=TEAL, outline=INK, width=int(4 * S))
    idr.ellipse([sxp - 9 * S, syp - 9 * S, sxp + 9 * S, syp + 9 * S], fill=RED)

    # apply circular clip
    mask = Image.new("L", (W, W), 0)
    ImageDraw.Draw(mask).ellipse([CX - r, CY - r, CX + r, CY + r], fill=255)
    img.paste(Image.composite(inner, Image.new("RGBA", (W, W), (0, 0, 0, 0)), mask), (0, 0), mask)
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse([CX - r, CY - r, CX + r, CY + r], outline=GOLD, width=int(6 * S))

    # ---- lettering ring ---------------------------------------------------
    arc_text(img, "NIGHT SHIFT OPERATOR", 414 * S, -90, 148, font(COND, 74), CREAM)
    arc_text(img, "AUTONOMOUS · ON DUTY", 414 * S, 90, 118, font(COND, 62), GOLD, flip=True)
    d = ImageDraw.Draw(img, "RGBA")
    for ang in (180, 0):
        a = math.radians(ang)
        star(d, CX + 414 * S * math.cos(a), CY + 414 * S * math.sin(a), 26 * S, ORANGE)

    return img.convert("RGB").resize((1024, 1024), Image.LANCZOS)

if __name__ == "__main__":
    out = build()
    out.save("/home/hatch/workspace/makefun/night-shift-patch-f06b832e-src/entry.png",
             optimize=True)
    print("saved", out.size)
