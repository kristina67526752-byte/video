"""Синтетический набор для ПРОБНОГО запуска ноутбука (не для сдачи!).

Рисует 108 «фотографий»: 6 предметов (3 типа × 2 экземпляра) × 3 фона × 3 ракурса × 2 снимка,
плюс два «экзаменационных» кадра новой кружки на светлом и тёмном фоне.
Запуск:  python make_demo_data.py   → папка demo_data/ рядом со скриптом.
"""
from pathlib import Path
import csv
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent / "demo_data"
SIZE = 160
OBJECTS = [  # (экземпляр, тип, цвет)
    ("синяя кружка", "кружка", (40, 70, 200)),
    ("красная кружка", "кружка", (200, 40, 40)),
    ("жёлтый мяч", "мяч", (230, 200, 40)),
    ("зелёный мяч", "мяч", (40, 160, 70)),
    ("синяя книга", "книга", (50, 60, 160)),
    ("коричневая книга", "книга", (130, 80, 40)),
]
BACKGROUNDS = ["светлый", "тёмный", "пёстрый"]
ANGLES = ["спереди", "сбоку", "сверху"]


def background(kind, rng):
    if kind == "светлый":
        img = Image.new("RGB", (SIZE, SIZE), (235, 232, 225))
    elif kind == "тёмный":
        img = Image.new("RGB", (SIZE, SIZE), (35, 35, 40))
    else:  # пёстрая скатерть в клетку
        img = Image.new("RGB", (SIZE, SIZE), (200, 190, 150))
        d = ImageDraw.Draw(img)
        step = 20
        for a in range(0, SIZE, step):
            for b in range(0, SIZE, step):
                if (a // step + b // step) % 2:
                    d.rectangle([a, b, a + step, b + step], fill=(120, 60, 60))
    arr = np.asarray(img, dtype=float) + rng.normal(0, 4, (SIZE, SIZE, 3))
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def draw_object(img, kind, color, angle, rng):
    d = ImageDraw.Draw(img)
    cx, cy = SIZE / 2 + rng.normal(0, 4), SIZE / 2 + rng.normal(0, 4)
    dark = tuple(int(c * 0.6) for c in color)
    if kind == "кружка":
        if angle == "сверху":
            d.ellipse([cx - 32, cy - 32, cx + 32, cy + 32], fill=color, outline=dark, width=4)
            d.ellipse([cx - 24, cy - 24, cx + 24, cy + 24], fill=(60, 40, 30))
            d.rectangle([cx + 30, cy - 6, cx + 48, cy + 6], fill=color)
        else:
            d.rectangle([cx - 28, cy - 34, cx + 28, cy + 34], fill=color, outline=dark, width=3)
            if angle == "сбоку":
                d.arc([cx + 18, cy - 20, cx + 50, cy + 16], -90, 90, fill=color, width=8)
    elif kind == "мяч":
        r = 36 if angle != "сверху" else 38
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color, outline=dark, width=3)
        if angle == "спереди":
            d.arc([cx - r, cy - 10, cx + r, cy + 30], 180, 360, fill=dark, width=3)
        elif angle == "сбоку":
            d.line([cx, cy - r, cx, cy + r], fill=dark, width=3)
    else:  # книга
        if angle == "спереди":
            d.rectangle([cx - 30, cy - 42, cx + 30, cy + 42], fill=color, outline=dark, width=3)
            d.rectangle([cx - 18, cy - 25, cx + 18, cy - 10], fill=(240, 240, 230))
        elif angle == "сбоку":
            d.rectangle([cx - 10, cy - 42, cx + 10, cy + 42], fill=color, outline=dark, width=3)
            for k in range(-30, 31, 15):
                d.line([cx - 10, cy + k, cx + 10, cy + k], fill=dark, width=2)
        else:
            d.polygon([(cx - 40, cy - 20), (cx + 30, cy - 34), (cx + 40, cy + 20), (cx - 30, cy + 34)],
                      fill=color, outline=dark)
    return img


def shot(kind, color, bg, angle, rng):
    img = draw_object(background(bg, rng), kind, color, angle, rng)
    img = img.rotate(rng.normal(0, 3), fillcolor=img.getpixel((0, 0)))
    gain = rng.uniform(0.9, 1.1)
    arr = np.clip(np.asarray(img, dtype=float) * gain + rng.normal(0, 3, (SIZE, SIZE, 3)), 0, 255)
    return Image.fromarray(arr.astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))


def main():
    rng = np.random.default_rng(0)
    (ROOT / "photos").mkdir(parents=True, exist_ok=True)
    rows, k = [], 0
    for name, kind, color in OBJECTS:
        for bg in BACKGROUNDS:
            for angle in ANGLES:
                for _ in range(2):
                    k += 1
                    rel = f"photos/{k:03d}.jpg"
                    shot(kind, color, bg, angle, rng).save(ROOT / rel, quality=90)
                    rows.append([k, rel, name, kind, bg, angle])
    with open(ROOT / "photos.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "path", "object", "type", "background", "angle"])
        w.writerows(rows)
    exam = ROOT / "exam"
    exam.mkdir(exist_ok=True)
    for bg, fname in [("светлый", "light.jpg"), ("тёмный", "dark.jpg")]:
        shot("кружка", (240, 240, 245), bg, "сбоку", rng).save(exam / fname, quality=90)
    print(f"Готово: {len(rows)} снимков в {ROOT}")


if __name__ == "__main__":
    main()
