#!/usr/bin/env python3
"""공부 시간 관리 PWA 아이콘 생성 (인디고 그라데이션 + 펼친 책 + 시계 배지)."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = "."
S = 4096                      # 마스터 해상도 (1024 좌표 x4 슈퍼샘플)
U = S / 1024.0
CONTENT_SCALE = 0.88          # 마스커블 안전영역 확보


def px(pts):
    return [(x * U, y * U) for x, y in pts]


def grad_rgb(n=S):
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    t = ((x + y) / (2.0 * (n - 1))) ** 1.05
    c1 = np.array([79, 70, 229], np.float32)      # #4f46e5
    c2 = np.array([99, 102, 241], np.float32)     # #6366f1
    img = c1[None, None, :] * (1 - t[..., None]) + c2[None, None, :] * t[..., None]
    d = np.sqrt(((x - n * .26) / (n * .85)) ** 2 + ((y - n * .20) / (n * .85)) ** 2)
    g = np.clip(1 - d, 0, 1)[..., None] ** 2 * 0.18
    img = img * (1 - g) + 255.0 * g
    sh = np.clip((y / n - .60) / .40, 0, 1)[..., None] ** 1.6 * 0.16
    img = img * (1 - sh) + np.array([49, 46, 129], np.float32) * sh
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB")


def quad(p0, p1, p2, n=90):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1])
            for t in np.linspace(0, 1, n + 1)]


LEFT = ([(512, 452)] + quad((512, 452), (368, 350), (216, 366))[1:]
        + [(216, 616)] + quad((216, 616), (368, 652), (512, 676))[1:])
RIGHT = [(1024 - x, y) for x, y in LEFT]

CLOCK = dict(cx=700, cy=694, sep=150, r=118)


def build_artwork():
    art = Image.new("RGBA", (S, S), (0, 0, 0, 0))

    # ---- 책 그림자 ----
    sh = Image.new("L", (S, S), 0)
    sd = ImageDraw.Draw(sh)
    for p in (LEFT, RIGHT):
        sd.polygon(px(p), fill=110)
    sh = sh.filter(ImageFilter.GaussianBlur(15 * U)).point(lambda v: int(v * .6))
    art.paste(Image.new("RGBA", (S, S), (35, 30, 120, 255)), (0, int(12 * U)), sh)

    d = ImageDraw.Draw(art)
    d.polygon(px(RIGHT), fill=(232, 238, 255, 255))
    d.polygon(px(LEFT), fill=(255, 255, 255, 255))
    for cxx, cyy, col in ((512, 676, (255, 255, 255, 255)), (512, 452, (255, 255, 255, 255))):
        d.ellipse([(cxx - 12) * U, (cyy - 12) * U, (cxx + 12) * U, (cyy + 12) * U], fill=col)
    d.line([512 * U, 470 * U, 512 * U, 676 * U], fill=(206, 214, 250, 255), width=int(4 * U))

    # ---- 시계 배지: 주변을 투명 링으로 뚫어 분리 ----
    cx, cy, sep, r = CLOCK["cx"], CLOCK["cy"], CLOCK["sep"], CLOCK["r"]
    ring = Image.new("L", (S, S), 0)
    ImageDraw.Draw(ring).ellipse([int((cx - sep) * U), int((cy - sep) * U),
                                  int((cx + sep) * U), int((cy + sep) * U)], fill=255)
    art = Image.composite(Image.new("RGBA", (S, S), (0, 0, 0, 0)), art, ring)

    disc = Image.new("L", (S, S), 0)
    ImageDraw.Draw(disc).ellipse([int((cx - r) * U), int((cy - r) * U),
                                  int((cx + r) * U), int((cy + r) * U)], fill=255)
    ay, _ = np.mgrid[0:S, 0:S].astype(np.float32)
    tt = np.clip((ay - (cy - r) * U) / (2 * r * U), 0, 1)[..., None]
    arr = np.array([249, 168, 18], np.float32) * (1 - tt) + np.array([253, 198, 78], np.float32) * tt
    art.paste(Image.fromarray(arr.astype(np.uint8), "RGB").convert("RGBA"), (0, 0), disc)

    d = ImageDraw.Draw(art)
    for a_ in (0, 90, 180, 270):                     # 12/3/6/9 눈금
        a = math.radians(a_)
        d.line([((cx + r * .77 * math.sin(a)) * U), ((cy - r * .77 * math.cos(a)) * U),
                ((cx + r * .89 * math.sin(a)) * U), ((cy - r * .89 * math.cos(a)) * U)],
               fill=(255, 255, 255, 255), width=int(9 * U))
    for ang, ln, wd in ((-58, .50, 17.0), (62, .72, 11.5), (205, .80, 5.0)):
        a = math.radians(ang)
        end = (cx + r * ln * math.sin(a), cy - r * ln * math.cos(a))
        d.line([cx * U, cy * U, end[0] * U, end[1] * U], fill=(255, 255, 255, 255), width=int(wd * U))
        d.ellipse([end[0] * U - wd * U / 2, end[1] * U - wd * U / 2,
                   end[0] * U + wd * U / 2, end[1] * U + wd * U / 2], fill=(255, 255, 255, 255))
    cr = 13 * U
    d.ellipse([cx * U - cr, cy * U - cr, cx * U + cr, cy * U + cr], fill=(255, 255, 255, 255))

    # ---- 안전영역 확보용 축소 ----
    w = int(S * CONTENT_SCALE)
    art = art.resize((w, w), Image.LANCZOS)
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    out.paste(art, ((S - w) // 2, (S - w) // 2), art)
    return out


def build_master():
    bg = grad_rgb().convert("RGBA")
    bg.alpha_composite(build_artwork())
    return bg.convert("RGB")


def rounded_mask(size, ratio=0.225, ss=4):
    w = size * ss
    m = Image.new("L", (w, w), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, w - 1], radius=int(w * ratio), fill=255)
    return m.resize((size, size), Image.LANCZOS)


def circle_mask(size, ss=4):
    w = size * ss
    m = Image.new("L", (w, w), 0)
    ImageDraw.Draw(m).ellipse([0, 0, w - 1, w - 1], fill=255)
    return m.resize((size, size), Image.LANCZOS)


def main():
    master = build_master()
    master.save(f"{OUT}/icon-1024.png")
    for name, n in {"icon-512.png": 512, "icon-192.png": 192, "apple-touch-icon.png": 180}.items():
        master.resize((n, n), Image.LANCZOS).save(f"{OUT}/{name}")
    master.resize((64, 64), Image.LANCZOS).save(
        f"{OUT}/favicon.ico", sizes=[(s, s) for s in (16, 32, 48, 64)])

    sheet = Image.new("RGB", (1240, 700), (248, 250, 252))
    sd = ImageDraw.Draw(sheet)
    big = master.resize((400, 400), Image.LANCZOS)
    big.putalpha(rounded_mask(400))
    sheet.paste(big, (60, 100), big)
    rnd = master.resize((150, 150), Image.LANCZOS)
    rnd.putalpha(circle_mask(150))
    sheet.paste(rnd, (500, 100), rnd)

    sd.rounded_rectangle([700, 60, 1180, 340], radius=24, fill=(255, 255, 255), outline=(226, 232, 240), width=2)
    sd.rounded_rectangle([700, 370, 1180, 650], radius=24, fill=(15, 23, 42), outline=(42, 53, 80), width=2)
    x = 740
    for n in (128, 96, 64, 48):
        ic = master.resize((n, n), Image.LANCZOS)
        ic.putalpha(rounded_mask(n))
        sheet.paste(ic, (x, 80 + (140 - n) // 2), ic)
        x += n + 24
    x = 740
    for n in (96, 64, 48, 32):
        ic = master.resize((n, n), Image.LANCZOS)
        ic.putalpha(rounded_mask(n))
        sheet.paste(ic, (x, 420 + (110 - n) // 2), ic)
        x += n + 28
    sheet.save(f"{OUT}/icon-preview.png")
    print("done")


if __name__ == "__main__":
    main()
