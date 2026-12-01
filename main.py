#!/usr/bin/env python3
"""Milo, the tiny robot coffee buddy.

Procedural flat vector-style illustration drawn with PIL only.
Writes one square 1024x1024 PNG to /output/entry.png.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFilter

SIZE = 1024          # final output size
S = 4                # supersample factor for smooth edges
W = SIZE * S         # working canvas size
CX = W // 2          # horizontal centre

# ---- warm palette -------------------------------------------------------
CREAM      = (250, 238, 216)   # background
CREAM_DEEP = (244, 224, 192)   # background lower half
GLOW       = (255, 214, 150)   # radial glow behind Milo
BODY       = (242, 166, 90)    # Milo's warm orange body
BODY_DARK  = (224, 138, 58)    # body shading / outline
BELLY      = (253, 226, 178)   # lighter belly panel
BROWN      = (122, 74, 38)     # warm brown outlines / beans
DARK       = (62, 42, 28)      # eyes, mouth, dark details
TEAL       = (43, 140, 132)    # the cup (single teal accent)
TEAL_DARK  = (30, 105, 98)
TEAL_LIGHT = (92, 184, 175)
COFFEE     = (94, 52, 26)      # coffee surface
CREAM_FOAM = (245, 222, 179)   # latte foam
BLUSH      = (244, 130, 116)   # rosy cheeks
GLOW_TIP   = (255, 196, 66)    # antenna tip glow
SHADOW     = (176, 120, 70)    # floor shadow
BEAN       = (139, 84, 44)     # coffee beans
BEAN_DARK  = (104, 60, 30)
STEAM      = (255, 255, 255)


def _rr(draw, box, radius, **kw):
    """Rounded rectangle helper (box in working coords)."""
    draw.rounded_rectangle(box, radius=radius, **kw)


def _ellipse(draw, cx, cy, rx, ry, **kw):
    draw.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], **kw)


def draw_background(img):
    """Warm cream backdrop with a soft radial glow behind Milo."""
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, W, W], fill=CREAM)
    # gentle vertical warmth: slightly deeper cream at the bottom
    for y in range(W // 2, W, 8 * S):
        t = (y - W // 2) / (W // 2)
        c = tuple(int(CREAM[i] + (CREAM_DEEP[i] - CREAM[i]) * t) for i in range(3))
        draw.rectangle([0, y, W, y + 8 * S], fill=c)
    # soft radial glow centred on Milo's chest
    glow = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gc, gy = CX, int(W * 0.52)
    for r in range(int(W * 0.62), 0, -6 * S):
        a = int(150 * (1 - r / (W * 0.62)) ** 2)
        gd.ellipse([gc - r, gy - r, gc + r, gy + r],
                   fill=GLOW + (a,))
    glow = glow.filter(ImageFilter.GaussianBlur(int(18 * S)))
    img.alpha_composite(glow)


def draw_floor_shadow(img):
    """Soft ellipse shadow under Milo so he never floats."""
    layer = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse([CX - int(W * 0.26), int(W * 0.895),
               CX + int(W * 0.26), int(W * 0.965)], fill=SHADOW + (110,))
    layer = layer.filter(ImageFilter.GaussianBlur(int(14 * S)))
    img.alpha_composite(layer)


def draw_beans(img):
    """A few small coffee beans resting along the bottom edge."""
    layer = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    beans = [
        # (cx, cy, rx, ry, angle)
        (int(W * 0.13), int(W * 0.925), 34 * S, 24 * S, -18),
        (int(W * 0.24), int(W * 0.955), 30 * S, 21 * S, 24),
        (int(W * 0.80), int(W * 0.945), 33 * S, 23 * S, 16),
        (int(W * 0.90), int(W * 0.920), 28 * S, 20 * S, -28),
    ]
    for cx, cy, rx, ry, ang in beans:
        bean = Image.new("RGBA", (rx * 4, ry * 4), (0, 0, 0, 0))
        bd = ImageDraw.Draw(bean)
        bd.ellipse([rx, ry, rx * 3, ry * 3], fill=BEAN)
        bd.ellipse([rx, ry, rx * 3, ry * 3], outline=BEAN_DARK, width=4 * S)
        # the bean's centre crease
        bd.arc([rx + 8 * S, ry - 2 * S, rx * 3 - 8 * S, ry * 3 + 2 * S],
               start=90, end=270, fill=BEAN_DARK, width=5 * S)
        bean = bean.rotate(ang, resample=Image.BICUBIC, center=(rx * 2, ry * 2))
        layer.alpha_composite(bean, (cx - rx * 2, cy - ry * 2))
    img.alpha_composite(layer)


def draw_antenna(draw):
    """Little antenna with a warm glowing tip."""
    top = int(W * 0.115)
    base_y = int(W * 0.235)
    draw.line([CX, base_y, CX, top + 26 * S], fill=BROWN, width=10 * S)
    _ellipse(draw, CX, base_y, 14 * S, 10 * S, fill=BROWN)
    # glow halo + bright tip
    for r, a in ((46 * S, 60), (34 * S, 110), (24 * S, 200)):
        _ellipse(draw, CX, top, r, r, fill=GLOW_TIP + (a,))
    _ellipse(draw, CX, top, 20 * S, 20 * S, fill=(255, 214, 90))
    _ellipse(draw, CX - 6 * S, top - 7 * S, 6 * S, 6 * S, fill=(255, 255, 255))


def draw_body(draw):
    """Milo's big round body with a lighter belly panel and little feet."""
    top, bot = int(W * 0.235), int(W * 0.905)
    left, right = CX - int(W * 0.235), CX + int(W * 0.235)
    # main round body
    draw.rounded_rectangle([left, top, right, bot], radius=int(W * 0.235),
                           fill=BODY, outline=BODY_DARK, width=7 * S)
    # lighter belly panel, low enough to sit below the cup
    _ellipse(draw, CX, int(W * 0.815), int(W * 0.115), int(W * 0.068),
             fill=BELLY, outline=BODY_DARK, width=5 * S)
    # three little belly buttons
    for i, y in enumerate((int(W * 0.78), int(W * 0.815), int(W * 0.85))):
        col = (TEAL, GLOW_TIP, BLUSH)[i]
        _ellipse(draw, CX, y, 10 * S, 10 * S, fill=col, outline=BROWN,
                 width=4 * S)
    # little feet peeking out at the bottom, tucked under the body
    for fx in (CX - int(W * 0.115), CX + int(W * 0.115)):
        draw.rounded_rectangle([fx - 44 * S, bot - 40 * S, fx + 44 * S,
                                bot + 6 * S], radius=20 * S, fill=BROWN)
    # ear caps on the sides
    for ex in (left - 6 * S, right + 6 * S):
        _ellipse(draw, ex, int(W * 0.47), 20 * S, 34 * S, fill=BODY_DARK)
        _ellipse(draw, ex, int(W * 0.47), 12 * S, 22 * S, fill=GLOW_TIP)


def draw_face(draw):
    """Big glossy eyes, rosy blush, small warm smile."""
    eye_y = int(W * 0.44)
    ex = int(W * 0.095)
    for sgn in (-1, 1):
        ex_c = CX + sgn * ex
        # eye white glow + dark glossy eye
        _ellipse(draw, ex_c, eye_y, 52 * S, 62 * S, fill=(255, 255, 255))
        _ellipse(draw, ex_c, eye_y, 46 * S, 56 * S, fill=DARK)
        # big top highlight + small lower sparkle
        _ellipse(draw, ex_c - 16 * S, eye_y - 22 * S, 15 * S, 19 * S,
                 fill=(255, 255, 255))
        _ellipse(draw, ex_c + 16 * S, eye_y + 22 * S, 7 * S, 9 * S,
                 fill=(255, 255, 255))
    # rosy blush cheeks
    for sgn in (-1, 1):
        _ellipse(draw, CX + sgn * int(W * 0.165), int(W * 0.545),
                 34 * S, 22 * S, fill=BLUSH)
    # small warm smile
    draw.arc([CX - 42 * S, int(W * 0.545), CX + 42 * S, int(W * 0.615)],
             start=15, end=165, fill=DARK, width=8 * S)


def draw_cup_and_arms(draw):
    """Teal coffee cup held with BOTH hands close to Milo's chest.

    Order matters: arms first (behind the cup), then the cup, then the
    mitten hands in front of the cup so the grip reads clearly.
    """
    cup_cx, cup_top = CX, int(W * 0.63)
    cup_w, cup_h = int(W * 0.13), int(W * 0.115)
    hand_y = int(W * 0.685)
    # arms reaching down and in from the body sides to the cup
    for sgn in (-1, 1):
        x0 = CX + sgn * int(W * 0.225)
        x1 = cup_cx + sgn * (cup_w + 6 * S)
        draw.line([x0, int(W * 0.60), x1, hand_y], fill=BODY_DARK,
                  width=48 * S)
        draw.line([x0, int(W * 0.60), x1, hand_y], fill=BODY, width=38 * S)
    # cup body (slightly tapered) with saucer
    cup = [(cup_cx - cup_w, cup_top), (cup_cx + cup_w, cup_top),
           (cup_cx + cup_w - 16 * S, cup_top + cup_h),
           (cup_cx - cup_w + 16 * S, cup_top + cup_h)]
    draw.polygon(cup, fill=TEAL, outline=TEAL_DARK)
    draw.line([cup[0], cup[1]], fill=TEAL_LIGHT, width=10 * S)
    # handle on the right
    draw.arc([cup_cx + cup_w - 24 * S, cup_top + 16 * S,
              cup_cx + cup_w + 42 * S, cup_top + cup_h - 4 * S],
             start=-70, end=110, fill=TEAL_DARK, width=14 * S)
    # coffee surface + foam heart
    draw.ellipse([cup_cx - cup_w + 12 * S, cup_top - 4 * S,
                  cup_cx + cup_w - 12 * S, cup_top + 24 * S], fill=COFFEE)
    _ellipse(draw, cup_cx, cup_top + 8 * S, 26 * S, 8 * S, fill=CREAM_FOAM)
    _ellipse(draw, cup_cx - 10 * S, cup_top + 3 * S, 8 * S, 4 * S,
             fill=CREAM_FOAM)
    # saucer
    _ellipse(draw, cup_cx, cup_top + cup_h + 4 * S, cup_w + 8 * S, 13 * S,
             fill=TEAL_LIGHT, outline=TEAL_DARK, width=5 * S)
    # mitten hands gripping the cup sides, drawn in front
    for sgn in (-1, 1):
        _ellipse(draw, cup_cx + sgn * (cup_w - 2 * S), hand_y,
                 30 * S, 28 * S, fill=BODY, outline=BODY_DARK, width=5 * S)


def draw_steam(img):
    """Two soft wavy steam ribbons rising from the cup."""
    layer = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    base_y = int(W * 0.622)
    for dx, phase in ((-52 * S, 0.0), (54 * S, 1.4)):
        pts = []
        for i in range(41):
            t = i / 40
            x = CX + dx + int(26 * S * math.sin(t * 4.4 + phase))
            y = base_y - int(t * 128 * S)
            pts.append((x, y))
        d.line(pts, fill=STEAM + (110,), width=20 * S, joint="curve")
        d.line(pts, fill=STEAM + (215,), width=9 * S, joint="curve")
    layer = layer.filter(ImageFilter.GaussianBlur(int(4 * S)))
    img.alpha_composite(layer)


def build():
    """Compose the whole picture and write /output/entry.png."""
    img = Image.new("RGBA", (W, W), CREAM + (255,))
    draw_background(img)
    draw_floor_shadow(img)
    draw = ImageDraw.Draw(img)
    draw_antenna(draw)
    draw_body(draw)
    draw_face(draw)
    draw_steam(img)
    # redraw the draw handle after compositing the steam layer
    draw = ImageDraw.Draw(img)
    draw_cup_and_arms(draw)
    draw_beans(img)
    out = img.convert("RGB").resize((SIZE, SIZE), Image.LANCZOS)
    os.makedirs("/output", exist_ok=True)
    out.save("/output/entry.png", format="PNG", optimize=True)
    return out


if __name__ == "__main__":
    result = build()
    print("wrote /output/entry.png", result.size,
          os.path.getsize("/output/entry.png"), "bytes")
