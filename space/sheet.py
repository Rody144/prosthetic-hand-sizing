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
MM = DPI / 25.4  # px
CARD = (85.6, 53.98)  # mm, every bank card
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

    def table(self, heads: list[str], rows: list[str], size: int = 24, wide: int = 32) -> None:
        # a line of text and an empty box to tick under each heading, or a wide one to write in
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
                self.draw.rectangle([place - wide // 2, middle - box // 2, place + wide // 2, middle + box // 2], outline="#222222", width=2)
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


def save_training_page(path: Path, t: dict, steps: dict, stop: str, small: list[str], rtl: bool) -> None:
    # the steps, and a few boxes to see if it gets better
    page = Page(rtl)
    page.write(t["title"], 42, bold=True, gap=6)
    page.write(t["how"], 22, gap=12)
    for title, lines in steps.items():
        page.write(title, 25, bold=True, gap=4)
        for line in lines:
            page.write(f"- {line}", 20, gap=2)
        page.y += 10
    page.write(stop, 21, bold=True, gap=18)
    page.write(t["log_title"], 25, bold=True, gap=8)
    page.table(t["when"], t["log"], 22, wide=84)
    for line in t["fill"]:
        page.write(line, 22, gap=14)
    for line in small:
        page.write(line, 17, color="#666666", gap=2)
    page.image.save(path, resolution=DPI)


def save_arm_page(path: Path, t: dict, side: str, numbers: list[str], means: list[str], ask: dict, small: list[str], rtl: bool) -> None:
    # for the prosthetist: the tape numbers, what they say, and lines to fill in together. The second page stays with the person
    page = Page(rtl)
    page.write(t["title"], 42, bold=True, gap=8)
    page.write(t["how"], 24, gap=16)
    page.write(side, 25, bold=True, gap=20)
    for title, lines in ((t["numbers"], numbers), (t["means"], means)):
        page.write(title, 28, bold=True, gap=6)
        for line in lines:
            page.write(line, 23, gap=6)
        page.y += 18
    page.write(t["fill_title"], 28, bold=True, gap=14)
    for line in t["fill"]:
        page.write(line, 23, gap=20)
    for line in small:
        page.write(line, 17, color="#666666", gap=2)
    second = Page(rtl)
    second.write(ask["title"], 38, bold=True, gap=14)
    for i, line in enumerate(ask["questions"], 1):
        second.write(f"{i}. {line}", 23, gap=70)  # room to write the answer
    for title, lines in ((ask["stop_title"], ask["stop"]), (ask["care_title"], ask["care"])):
        second.write(title, 27, bold=True, gap=6)
        for line in lines:
            second.write(f"- {line}", 22, gap=6)
        second.y += 14
    page.image.save(path, resolution=DPI, save_all=True, append_images=[second.image])


def save_clinic_page(path: Path, pages: list[tuple]) -> None:
    # the same answers on every page, one language each: (texts, what to look at first, [(question, answer)], numbers, small, right to left)
    images = []
    for t, first, rows, numbers, small, rtl in pages:
        page = Page(rtl)
        page.write(t["title"], 42, bold=True, gap=6)
        page.write(t["how"], 22, color="#666666", gap=14)
        if first:
            page.write(first, 25, bold=True, color="#b00020", gap=14)
        for question, answer in rows:
            page.write(question, 19, color="#666666", gap=0)
            page.write(answer, 24, bold=True, gap=12)
        if numbers:
            page.y += 8
            page.write(t["numbers"], 26, bold=True, gap=6)
            for line in [*numbers, t["again"]]:
                page.write(line, 22, gap=4)
        page.y += 22
        for line in t["fill"]:
            page.write(line, 22, gap=20)
        for line in small:
            page.write(line, 17, color="#666666", gap=2)
        images.append(page.image)
    images[0].save(path, resolution=DPI, save_all=True, append_images=images[1:])


def palm_scale(page: Page, title: str, bands: list[tuple[float, float, int]], from_right: bool) -> None:
    # mm from the thick line, and under them the print size for each palm width
    draw, side = page.draw, -1 if from_right else 1
    start = PAGE[0] - MARGIN if from_right else MARGIN
    small, bold = (ImageFont.truetype(str(FONTS / f"DejaVuSans{b}.ttf"), 19, layout_engine=ImageFont.Layout.BASIC) for b in ("", "-Bold"))
    font = ImageFont.truetype(str(FONTS / "DejaVuSans-Bold.ttf"), 24, layout_engine=ImageFont.Layout.BASIC)

    def at(mm: float) -> int:
        return round(start + side * mm * MM)

    draw.text((start, page.y), shaped(title, page.rtl), font=font, fill="#222222", anchor="ra" if from_right else "la")
    top = page.y + 72  # the marks, then the sizes
    middle, bottom = top + 62, top + 126
    for i, (low, high, percent) in enumerate(bands):
        left, right = sorted((at(low), at(high)))
        draw.rectangle([left, middle, right, bottom], fill="#dddddd" if i % 2 else "white")
        # they are narrow, so the number stands on its side
        label = Image.new("L", (bottom - middle, right - left), 0)
        ImageDraw.Draw(label).text((label.width // 2, label.height // 2), f"{percent}%", font=small, fill=255, anchor="mm")
        page.image.paste("#222222", (left, middle), label.rotate(90, expand=True))
    first, last = round(bands[0][0]), round(bands[-1][1])
    draw.line([(start, middle), (at(last), middle)], fill="#222222", width=2)
    for mm in range(first, last + 1):
        high = 34 if mm % 10 == 0 else 24 if mm % 5 == 0 else 14
        draw.line([(at(mm), middle - high), (at(mm), middle)], fill="#222222", width=2 if mm % 5 == 0 else 1)
        if mm % 10 == 0:
            draw.text((at(mm), middle - 38), str(mm), font=bold, fill="#222222", anchor="mb")
    # the edge of the line is the zero, not its middle
    draw.rectangle(sorted_box(start, start - side * 8, top - 20, bottom + 20), fill="#c81e1e")
    page.y = bottom + 44


def sorted_box(x0: int, x1: int, y0: int, y1: int) -> list[int]:
    return [min(x0, x1), y0, max(x0, x1), y1]


def save_palm_page(path: Path, t: dict, bands: list[tuple[float, float, int]], guide: Path, small: list[str], rtl: bool) -> None:
    # paper instead of a ruler: the hand goes between a book and a card, and the size is written where the card stops
    page = Page(rtl)
    page.write(t["title"], 40, bold=True, gap=8)
    page.write(t["check"], 23, gap=12)
    wide, high = round(CARD[0] * MM), round(CARD[1] * MM)
    x = PAGE[0] - MARGIN - wide if rtl else MARGIN
    page.draw.rectangle([x, page.y, x + wide, page.y + high], outline="#222222", width=2)
    font = ImageFont.truetype(str(FONTS / "DejaVuSans.ttf"), 24, layout_engine=ImageFont.Layout.BASIC)
    page.draw.text((x + wide // 2, page.y + high // 2), shaped(t["card"], rtl), font=font, fill="#666666", anchor="mm")
    picture = Image.open(guide)
    picture.thumbnail((wide, high + 60))
    page.image.paste(picture, (MARGIN + 100 if rtl else PAGE[0] - MARGIN - 100 - picture.width, page.y))
    page.y += high + 84
    for i, step in enumerate(t["steps"], 1):
        page.write(f"{i}. {step}", 23, gap=4)
    page.y += 16
    palm_scale(page, t["left"], bands, from_right=False)
    palm_scale(page, t["right"], bands, from_right=True)
    for line in [*t["notes"], *small]:
        page.write(line, 18, color="#666666", gap=2)
    page.image.save(path, resolution=DPI)
