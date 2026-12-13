"""Broadcast graphics. The game image is always the verified raw framebuffer."""

from functools import lru_cache

from PIL import Image, ImageDraw, ImageFont

INK, PANEL, RULE, PAPER = "#080f1c", "#101e30", "#30465d", "#fffaf0"
RED, GOLD, CYAN, DIM = "#ff5941", "#ffda4f", "#56e6eb", "#aabcce"
LABEL = {"hold": "QWEN3 4B   /   RUN 01", "tap": "QWEN3 4B   /   RUN 02", "control": "SCRIPT   /   CONTROL"}
COL = {"hold": RED, "tap": CYAN, "control": GOLD}


@lru_cache(None)
def font(size, face="din"):
    path = {
        "din": "Supplemental/DIN Condensed Bold.ttf",
        "bold": "Supplemental/Arial Bold.ttf",
        "mono": "Menlo.ttc",
        "heavy": "Supplemental/Arial Black.ttf",
    }[face]
    return ImageFont.truetype("/System/Library/Fonts/" + path, size)


def text(d, x, y, s, size, color=PAPER, face="din", anchor="lm", width=1800):
    while font(size, face).getlength(s) > width:
        size -= 1
    d.text((x, y), s, font=font(size, face), fill=color, anchor=anchor)


def flag(d, x, y, unit):
    for j in range(4):
        for i in range(6):
            if (i + j) % 2 == 0:
                a, b = x + i * unit - j * 3, y + j * unit
                d.polygon([(a, b), (a + unit, b), (a + unit - 3, b + unit), (a - 3, b + unit)], fill=PAPER)


def wrap(s, n):
    lines = [""]
    for word in s.split():
        if len(lines[-1]) + len(word) >= n:
            lines.append("")
        lines[-1] = (lines[-1] + " " + word).strip()
    return lines


def road_text(x):
    if x is None:
        return "UNKNOWN"
    if not x:
        return "CENTER"
    return f"{abs(x)} PX " + ("LEFT" if x < 0 else "RIGHT")


def labels(d, x, y, step, width, items, color):
    for i, (k, v) in enumerate(items):
        a = x + i * step
        text(d, a, y, k, 26, DIM, "mono")
        text(d, a, y + 55, str(v).upper(), 58, color, width=width)


def panel(name, row, heading, short, held):
    f, m = row["facts"], row["move"]
    color = COL[name]
    image = Image.new("RGB", (1080, 1920) if short else (1920, 1080), INK)
    d = ImageDraw.Draw(image)
    for i in range(0, image.width + 160, 32):
        d.line((i, 0, i - 150, 270), "#132033", width=2)
    if short:
        flag(d, 70, 99, 12)
        text(d, 168, 128, "POLE POSITION", 45)
        text(d, 1000, 124, LABEL[name], 32, color, "mono", "rm")
        text(d, 540, 244, heading, 116, PAPER, "din", "mm", 962)
        d.rectangle((0, 317, 1080, 1152), color)
        d.rectangle((0, 1152, 1080, 1428), PANEL)
        text(d, 62, 1205, f"#{row['n']:03}   {f['speed']} KM/H", 39, PAPER, "mono")
        text(d, 937, 1205, "ROAD  " + road_text(f["near"]), 33, CYAN, "mono", "rm", 425)
        labels(
            d, 64, 1290, 305, 275, [("STEER", m["steer"]), ("PEDAL", m["pedal"]), ("GEAR", m["gear"])], color
        )
    else:
        flag(d, 50, 39, 14)
        text(d, 163, 74, "POLE POSITION", 65)
        text(d, 529, 69, "FUJI SPEEDWAY    /    QUALIFYING", 28, DIM, "mono")
        text(d, 1876, 71, heading, 68, GOLD, "din", "rm", 700)
        d.rectangle((36, 126, 1163, 976), color)
        d.rectangle((1192, 126, 1884, 976), PANEL)
        d.rectangle((1192, 126, 1203, 222), color)
        text(d, 1230, 181, LABEL[name], 49, color)
        text(d, 1850, 176, f"#{row['n']:03}", 36, PAPER, "mono", "rm")
        for y in [222, 461, 611, 767]:
            d.line((1228, y, 1850, y), RULE, width=2)
        text(d, 1230, 329, str(f["speed"]), 156)
        text(d, 1450, 350, "KM/H", 37, DIM)
        text(d, 1851, 278, "SCORE", 27, DIM, "mono", "rm")
        text(d, 1851, 354, f"{f['score']:,}", 88, GOLD, "din", "rm")
        for i in range(31):
            x = 1232 + i * 20
            d.polygon(
                [(x, 409), (x + 15, 409), (x + 9, 432), (x - 6, 432)],
                (RED if i >= 26 else color) if f["speed"] > i * 10 else RULE,
            )
        labels(
            d,
            1230,
            503,
            330,
            292,
            [("ROAD NOW", road_text(f["near"])), ("AHEAD", road_text(f["far"]))],
            PAPER,
        )
        labels(
            d, 1230, 655, 225, 211, [("STEER", m["steer"]), ("PEDAL", m["pedal"]), ("GEAR", m["gear"])], color
        )
        text(
            d,
            1230,
            809,
            "SCRIPT RULE" if name == "control" or m["why"].startswith("Fixed steering,") else "MODEL REPLY",
            26,
            DIM,
            "mono",
        )
        for j, line in enumerate(wrap("“" + m["why"] + "”", 31)):
            text(d, 1230, 858 + j * 41, line, 37, PAPER, "bold", width=612)
    if "final" in row:
        x, y, w, h = (0, 1152, 1080, 276) if short else (1205, 223, 679, 751)
        d.rectangle((x, y, x + w - 1, y + h - 1), PANEL)
        text(d, x + w // 2, y + h // 2 - 66, "FINAL SCORE", 45, color, "mono", "mm")
        text(d, x + w // 2, y + h // 2 + 60, f"{row['final']:,}", 143, GOLD, "din", "mm")
    if held:
        x, y = (38, 438) if short else (69, 251)
        d.rectangle((x, y, x + 248, y + 52), INK)
        text(d, x + 124, y + 27, "FREEZE FRAME", 29, GOLD, "mono", "mm")
    return image


def guide(image, facts, box):
    x, y, w, h = box
    d = ImageDraw.Draw(image)
    for row, val, shade in [(122, facts["far"], CYAN), (163, facts["near"], GOLD)]:
        if val is None:
            continue
        a, b = x + round((131 + val) * w / 256), y + round(row * h / 224)
        if not x + 14 <= a <= x + w - 14:
            continue
        for width, color in [(9, INK), (4, shade)]:
            d.line((x + 20, b, x + w - 20, b), color, width)
        d.ellipse((a - 15, b - 15, a + 15, b + 15), shade, INK, 5)


def caption(image, s, short):
    d = ImageDraw.Draw(image)
    if short:
        lines = [s]
        if len(s) > 21:
            words = s.split()
            k = min(
                range(1, len(words)),
                key=lambda i: (
                    abs(len(" ".join(words[:i])) - len(s) / 2)
                    + 7 * (words[i - 1].lower() in ("a", "the", "and", "of", "to", "in", "it", "an"))
                ),
            )
            lines = [" ".join(words[:k]), " ".join(words[k:])]
        for j, line in enumerate(lines):
            text(d, 508, 1554 + (j - (len(lines) - 1) / 2) * 74, line, 63, PAPER, "heavy", "mm", 895)
    else:
        text(d, 960, 1026, s, 46, PAPER, "bold", "mm", 1780)


def compose(bg, frame, short, held, facts, show_guide, reason):
    box = (0, 326, 1080, 810) if short else (40, 131, 1120, 840)
    x, y, w, h = box
    im = bg.copy()
    im.paste(Image.fromarray(frame).resize((w, h), Image.Resampling.NEAREST), (x, y))
    if show_guide:
        guide(im, facts, box)
    if held:
        im.paste(bg.crop((x + 30, y + 115, x + 297, y + 180)), (x + 30, y + 115))
        if short:
            d = ImageDraw.Draw(im)
            d.rectangle((30, 517, 1013, 595), INK)
            text(d, 522, 557, f"“{reason}”", 43, PAPER, "bold", "mm", 944)
    return im
