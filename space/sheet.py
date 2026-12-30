# the result on one A4 page, to print or send to the person who makes the hand

import re
from pathlib import Path

import arabic_reshaper
import matplotlib
import numpy as np
from bidi.algorithm import get_display
from PIL import Image, ImageDraw, ImageFont

DPI = 150
PAGE = (1240, 1754)  # A4
MARGIN = 90
PHOTO_BOX = (PAGE[0] - 2 * MARGIN, 620)
FONTS = Path(matplotlib.get_data_path()) / "fonts" / "ttf"  # DejaVu, it has Arabic letters too


def plain(text: str) -> str:
    # the same texts as the page, without the markdown
    return re.sub(r"<[^>]+>|\*\*", "", text)


def shaped(text: str, rtl: bool) -> str:
    # Pillow can't always join Arabic letters or order them, so do it first
    return get_display(arabic_reshaper.reshape(text), base_dir="R" if rtl else "L")


class Page:
    def __init__(self, rtl: bool):
        self.image = Image.new("RGB", PAGE, "white")
        self.draw = ImageDraw.Draw(self.image)
        self.rtl = rtl
        self.y = MARGIN

    def write(self, text: str, size: int = 24, bold: bool = False, color: str = "#222222", gap: int = 10) -> None:
        name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
        font = ImageFont.truetype(str(FONTS / name), size, layout_engine=ImageFont.Layout.BASIC)
        width = PAGE[0] - 2 * MARGIN
        for line in plain(text).split("\n"):
            # break the line before ordering the letters, or the words end up on the wrong lines
            rows, row = [], ""
            for word in line.split():
                longer = f"{row} {word}".strip()
                if row and self.draw.textlength(shaped(longer, self.rtl), font=font) > width:
                    rows.append(row)
                    longer = word
                row = longer
            for row in [*rows, row]:
                x, anchor = (PAGE[0] - MARGIN, "ra") if self.rtl else (MARGIN, "la")
                self.draw.text((x, self.y), shaped(row, self.rtl), font=font, fill=color, anchor=anchor)
                self.y += int(size * 1.45)
        self.y += gap

    def table(self, heads: list[str], rows: list[str], size: int = 24) -> None:
        # a line of text and an empty box to tick under each heading
        font = ImageFont.truetype(str(FONTS / "DejaVuSans.ttf"), size, layout_engine=ImageFont.Layout.BASIC)
        column, box, high = 110, 32, 68
        side = -1 if self.rtl else 1
        far = MARGIN if self.rtl else PAGE[0] - MARGIN  # where the last box is
        places = [far - side * column * (len(heads) - i - 0.5) for i in range(len(heads))]
        for x, head in zip(places, heads):
            self.draw.text((x, self.y), shaped(head, self.rtl), font=font, fill="#666666", anchor="ma")
        self.y += 48
        for row in rows:
            x, anchor = (PAGE[0] - MARGIN, "rm") if self.rtl else (MARGIN, "lm")
            middle = self.y + high // 2
            self.draw.line([(MARGIN, self.y), (PAGE[0] - MARGIN, self.y)], fill="#cccccc", width=2)
            self.draw.text((x, middle), shaped(row, self.rtl), font=font, fill="#222222", anchor=anchor)
            for place in places:
                self.draw.rectangle([place - box // 2, middle - box // 2, place + box // 2, middle + box // 2], outline="#222222", width=2)
            self.y += high
        self.y += 24

    def picture(self, rgb: np.ndarray) -> None:
        photo = Image.fromarray(rgb)
        photo.thumbnail(PHOTO_BOX)
        self.image.paste(photo, ((PAGE[0] - photo.width) // 2, self.y))
        self.y += photo.height + 24


def save_sheet(path: Path, rgb: np.ndarray, title: str, name: str, lines: list[str], before: str, small: list[str], rtl: bool) -> None:
    page = Page(rtl)
    page.write(name, 22, color="#666666", gap=4)
    page.write(title, 42, bold=True, gap=16)
    page.picture(rgb)
    for line in lines:
        page.write(line, 25, gap=4)
    page.y += 14
    page.write(before, 22, gap=14)
    for line in small:
        page.write(line, 18, color="#666666", gap=2)
    page.image.save(path, resolution=DPI)


def save_follow_up(path: Path, t: dict, small: list[str], rtl: bool) -> None:
    # one page that stays with the family: what to check and when, and how to look after the hand
    page = Page(rtl)
    page.write(t["title"], 46, bold=True, gap=10)
    page.write(t["how"], 25, gap=24)
    page.table(t["when"], t["checks"])
    page.write(t["wrong"], 23, bold=True, gap=26)
    page.write(t["care_title"], 29, bold=True, gap=8)
    for line in t["care"]:
        page.write(f"- {line}", 23, gap=7)
    page.y += 26
    for line in t["fill"]:
        page.write(line, 23, gap=22)
    for line in small:
        page.write(line, 17, color="#666666", gap=2)
    page.image.save(path, resolution=DPI)
