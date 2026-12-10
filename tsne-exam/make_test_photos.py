"""Генератор учебного фотонабора для ноутбука «Случайный сосед».

Рисует 108 синтетических «фотографий»: 6 предметов трёх типов,
3 фона, 3 ракурса и 2 снимка в каждом условии, а также два кадра
для пробного билета. Набор нужен только для проверки ноутбука:
перед сдачей замените его своими фотографиями и своим photos.csv.

Запуск из папки tsne-exam:  python make_test_photos.py
"""
from pathlib import Path
import csv

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent
BIG = 1024          # рисуем с запасом и уменьшаем для сглаживания
OUT = 512           # размер сохранённого снимка
ZOOM = 1.6          # предмет занимает около половины кадра, как на снимке крупным планом

OBJECTS = [  # экземпляр, тип, основной цвет
    ("синяя кружка", "кружка", (0.15, 0.30, 0.70)),
    ("белая кружка", "кружка", (0.92, 0.92, 0.90)),
    ("красное яблоко", "яблоко", (0.75, 0.10, 0.10)),
    ("зелёное яблоко", "яблоко", (0.50, 0.75, 0.20)),
    ("красная книга", "книга", (0.70, 0.12, 0.12)),
    ("синяя книга", "книга", (0.12, 0.22, 0.55)),
]
BACKGROUNDS = ["светлый", "тёмный", "деревянный"]
ANGLES = ["сбоку", "сверху", "под углом"]
SHOTS = 2

PAGE = (0.93, 0.91, 0.84)
STEM = (0.35, 0.22, 0.10)
LEAF = (0.25, 0.55, 0.15)


def rgb255(c):
    return tuple(int(round(255 * np.clip(v, 0, 1))) for v in c)


def mix(c, other, t):
    return tuple((1 - t) * a + t * b for a, b in zip(c, other))


def smooth_noise(rng, h, w, cells):
    small = rng.normal(size=(cells, cells)).astype(np.float32)
    img = Image.fromarray(small).resize((w, h), Image.BICUBIC)
    return np.asarray(img)


def background(kind, rng):
    h = w = BIG
    yy, xx = np.mgrid[0:h, 0:w] / BIG
    if kind == "светлый":
        base = np.array([0.92, 0.90, 0.86])
        tex = 0.015 * smooth_noise(rng, h, w, 64)
        img = base + tex[..., None]
    elif kind == "тёмный":
        base = np.array([0.17, 0.17, 0.19])
        weave = 0.012 * np.sin(2 * np.pi * xx * 180) * np.sin(2 * np.pi * yy * 180)
        tex = 0.02 * smooth_noise(rng, h, w, 96) + weave
        img = base + tex[..., None]
    else:  # деревянный
        base = np.array([0.58, 0.40, 0.24])
        warp = 2.5 * smooth_noise(rng, h, w, 6)
        phase = rng.uniform(0, 2 * np.pi)
        grain = 0.5 + 0.5 * np.sin(2 * np.pi * 14 * xx + warp + phase)
        fine = 0.03 * smooth_noise(rng, h, w, 200)
        img = base * (0.82 + 0.25 * grain[..., None]) + fine[..., None]
        seam = rng.uniform(0.15, 0.35)
        for x0 in (seam, seam + 0.5):
            img[:, int(x0 * w):int(x0 * w) + 6] *= 0.55
    # общая освещённость кадра
    angle = rng.uniform(0, 2 * np.pi)
    light = 1 + 0.12 * ((xx - 0.5) * np.cos(angle) + (yy - 0.5) * np.sin(angle))
    vignette = 1 - 0.18 * ((xx - 0.5) ** 2 + (yy - 0.5) ** 2)
    return np.clip(img * (light * vignette)[..., None], 0, 1)


def draw_mug(d, c, angle):
    c_in = mix(c, (0, 0, 0), 0.45)
    rim = mix(c, (1, 1, 1), 0.25)
    if angle == "сверху":
        d.rounded_rectangle((640, 480, 760, 540), 20, fill=rgb255(c))
        d.ellipse((362, 362, 662, 662), fill=rgb255(rim))
        d.ellipse((390, 390, 634, 634), fill=rgb255((0.30, 0.17, 0.08)))
        return
    top = 330 if angle == "сбоку" else 400
    ry = 28 if angle == "сбоку" else 70
    d.ellipse((600, 430, 740, 640), outline=rgb255(c), width=34)
    d.rounded_rectangle((382, top, 642, 700), 34, fill=rgb255(c))
    d.ellipse((382, top - ry, 642, top + ry), fill=rgb255(rim))
    d.ellipse((394, top - ry + 9, 630, top + ry - 9), fill=rgb255(c_in))


def draw_apple(d, c, angle):
    dark = mix(c, (0, 0, 0), 0.4)
    if angle == "сверху":
        d.ellipse((347, 347, 677, 677), fill=rgb255(c))
        d.ellipse((482, 482, 542, 542), fill=rgb255(dark))
        d.line((512, 512, 530, 470), fill=rgb255(STEM), width=12)
        d.ellipse((530, 420, 620, 465), fill=rgb255(LEAF))
        return
    squash = 1.0 if angle == "сбоку" else 0.85
    cy = 540
    for dx, dy, r in ((-55, 0, 140), (55, 0, 140), (0, 35, 150)):
        d.ellipse((512 + dx - r, cy + squash * dy - squash * r,
                   512 + dx + r, cy + squash * dy + squash * r), fill=rgb255(c))
    dimple_y = cy - squash * 120 if angle == "сбоку" else cy - 70
    dh = 14 if angle == "сбоку" else 26
    d.ellipse((470, dimple_y - dh, 554, dimple_y + dh), fill=rgb255(dark))
    d.line((512, dimple_y, 530, dimple_y - 75), fill=rgb255(STEM), width=14)
    d.ellipse((535, dimple_y - 95, 625, dimple_y - 55), fill=rgb255(LEAF))


def page_lines(d, box, step=8):
    x0, y0, x1, y1 = box
    for y in range(int(y0) + step, int(y1), step):
        d.line((x0 + 4, y, x1 - 4, y), fill=rgb255((0.72, 0.70, 0.64)), width=2)


def draw_book(d, c, angle):
    band = mix(c, (1, 1, 1), 0.55)
    if angle == "сверху":
        d.rounded_rectangle((342, 282, 682, 742), 10, fill=rgb255(c))
        d.rectangle((342, 282, 368, 742), fill=rgb255(mix(c, (0, 0, 0), 0.3)))
        d.rectangle((400, 360, 640, 420), fill=rgb255(band))
        for y in (450, 470):
            d.line((430, y, 610, y), fill=rgb255(band), width=6)
        return
    if angle == "сбоку":
        d.rectangle((302, 477, 722, 547), fill=rgb255(PAGE))
        page_lines(d, (302, 477, 722, 547), 7)
        d.rectangle((292, 462, 732, 480), fill=rgb255(c))
        d.rectangle((292, 544, 732, 562), fill=rgb255(c))
        d.rounded_rectangle((280, 462, 307, 562), 8, fill=rgb255(c))
        return
    cover = [(312, 382), (672, 342), (742, 602), (382, 652)]
    pages = [(382, 652), (742, 602), (742, 634), (382, 686)]
    d.polygon(pages, fill=rgb255(PAGE))
    for t in np.linspace(0.2, 0.8, 5):
        d.line((382, 652 + 34 * t, 742, 602 + 32 * t), fill=rgb255((0.72, 0.70, 0.64)), width=2)
    d.polygon(cover, fill=rgb255(c))
    d.polygon([(380, 420), (620, 393), (635, 445), (395, 474)], fill=rgb255(band))


DRAW = {"кружка": draw_mug, "яблоко": draw_apple, "книга": draw_book}


def render(kind, color, angle, bg, rng):
    """Рисует один кадр и возвращает изображение OUT×OUT."""
    layer = Image.new("RGBA", (BIG, BIG), (0, 0, 0, 0))
    DRAW[kind](ImageDraw.Draw(layer), color, angle)
    # случайное положение, масштаб и поворот — «второй снимок» отличается
    scale = ZOOM * rng.uniform(0.92, 1.08)
    layer = layer.rotate(rng.uniform(-6, 6), resample=Image.BICUBIC, center=(512, 512))
    size = int(BIG * scale)
    layer = layer.resize((size, size), Image.LANCZOS)
    canvas = Image.new("RGBA", (BIG, BIG), (0, 0, 0, 0))
    shift = rng.integers(-45, 46, size=2)
    left, top = int((BIG - size) / 2 + shift[0]), int((BIG - size) / 2 + shift[1])
    canvas.alpha_composite(layer.crop((-left, -top, BIG - left, BIG - top)))

    obj = np.asarray(canvas).astype(np.float32) / 255
    alpha = obj[..., 3]
    # объём: размытая маска как «высота», освещение по Ламберту
    soft = 18 if kind == "книга" else 45
    height = np.asarray(Image.fromarray((alpha * 255).astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(soft))).astype(np.float32) / 255
    gy, gx = np.gradient(height * 60)
    light = np.array([-0.5, -0.6, 0.62]) + rng.normal(0, 0.05, 3)
    light /= np.linalg.norm(light)
    normal = np.dstack([-gx, -gy, np.ones_like(gx)])
    normal /= np.linalg.norm(normal, axis=2, keepdims=True)
    lambert = np.clip(normal @ light, 0, 1)
    shade = 0.45 + 0.65 * lambert
    spec = 0.35 * lambert ** 40 if kind != "книга" else np.zeros_like(lambert)
    rgb = np.clip(obj[..., :3] * shade[..., None] + spec[..., None] * alpha[..., None], 0, 1)

    img = background(bg, rng)
    # мягкая тень под предметом
    shadow = Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(25))
    shadow = np.roll(np.asarray(shadow).astype(np.float32) / 255, (22, 28), axis=(0, 1))
    img = img * (1 - 0.45 * shadow[..., None])
    img = img * (1 - alpha[..., None]) + rgb * alpha[..., None]
    # экспозиция, баланс белого, шум матрицы
    img = img * rng.uniform(0.94, 1.06) * (1 + rng.normal(0, 0.02, 3))
    img = img + rng.normal(0, 0.012, img.shape)
    out = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    return out.resize((OUT, OUT), Image.LANCZOS)


def main():
    photos = ROOT / "photos"
    photos.mkdir(exist_ok=True)
    rows = []
    rng = np.random.default_rng(2026)
    number = 0
    for name, kind, color in OBJECTS:
        for angle in ANGLES:
            for shot in range(SHOTS):
                for bg in BACKGROUNDS:
                    number += 1
                    path = f"photos/{number:03d}.jpg"
                    render(kind, color, angle, bg, rng).save(ROOT / path, quality=90)
                    rows.append((number, path, name, kind, bg, angle))
    with open(ROOT / "photos.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["id", "path", "object", "type", "background", "angle"])
        writer.writerows(rows)

    # два кадра для пробного билета: новая зелёная кружка, меняется только фон
    exam = ROOT / "exam"
    exam.mkdir(exist_ok=True)
    green = (0.20, 0.55, 0.30)
    for bg, file in (("светлый", "light.jpg"), ("тёмный", "dark.jpg")):
        render("кружка", green, "сбоку", bg, np.random.default_rng(7)).save(exam / file, quality=90)
    print(f"Готово: {len(rows)} снимков в photos/, 2 кадра в exam/")


if __name__ == "__main__":
    main()
