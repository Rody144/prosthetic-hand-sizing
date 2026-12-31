# web demo: upload a photo of a hand next to a card, get the measurements
# run locally:  python space/app.py

import csv
import json
import re
import tempfile
from datetime import date
from pathlib import Path
from statistics import median

import cv2
import gradio as gr
import numpy as np
import pillow_heif
from PIL import Image, ImageOps

from hand_sizing.a4 import REFERENCES, can_be_corners, order_corners
from hand_sizing.checks import HAND_PER_HEIGHT, likely_range, off_from_height
from hand_sizing.designs import ARMS, DESIGNS, STEP, scale_for
from hand_sizing.growth import GROWN, TOO_YOUNG, palm_later
from hand_sizing.measure import scaling_percent
from hand_sizing.pipeline import MeasureError, flatten_photo, measure_photo
from hand_sizing.truesize import PX_PER_MM, measure_points, save_true_size
from hand_sizing.wrist import bend_angle, in_order, points_usable, wrist_enough
from arm import FORE_TO_UPPER, LENGTHS, LIMITS, SHORT, SWAPPED, TAPE, elbow_room, forearm_change, tape_mm, upper_from_height
from overlay import PADDING_MM, axes, draw_palm, inside_length, limb_size, room, smallest_size, to_edge
from sheet import save_arm_page, save_clinic_page, save_follow_up, save_palm_page, save_sheet, save_training_page
from texts import SIZING_RANGE, SPACE, TEXTS

# The free Space runs on ZeroGPU, which won't start unless one function is
# marked @spaces.GPU. The measuring itself is light and runs on the CPU, so
# this one is only there to satisfy that check.
try:
    import spaces

    @spaces.GPU
    def _gpu_placeholder():
        pass
except ImportError:  # running locally
    pass

pillow_heif.register_heif_opener()  # iPhone photos

SHOWN_PX_PER_MM = PX_PER_MM / 2  # the photo to click on, half the size of the download
MOST_POINTS = 20
MOST_PHOTOS = 5
MOST_PEOPLE = 200  # on one waiting list
LONGEST = 2000  # px, same as in upload.js
MARK_SIZE = 1000  # px, the photo to mark the card on
# two photos of the same hand were less than this apart 9 times in 10 (86 people, 3 photos each)
MAX_DIFFERENCE = 0.08

STOP = ("skin", "pain", "broken")  # take the printed hand off first
FIT_SIZES = (50, 200)  # %, to try on the photo
WRIST_MM = 15  # nobody has a wrist this narrow, so it was a double click
FAR_APART = 20  # %, more than this between the two hands needs someone to look at it. My own choice
MUCH_BIGGER = 15  # %, one place that adds this much is worth a second look. My own choice
LIMB_POINTS = 5  # to work out the smallest size
PALM_MM = 10  # the same for a point right next to the wrist
WHICH = ("age", "arm", "wrist", "elbow")  # the questions to choose a design
CLINIC = ("side", "level", "cause", "since", "before", "now", "want", "visit")  # for the page before the first visit
WAYS = ("down", "up")  # towards the palm, towards the back of the hand
LANGUAGES = [("English", "en"), ("العربية", "ar")]

# Arabic reads right to left, so flip the whole page
SET_DIRECTION = "(lang) => { document.querySelector('.gradio-container').dir = lang === 'ar' ? 'rtl' : 'ltr'; return lang; }"
# The button waits for the photo: pressing it during the upload only shows a short warning, easy to miss.
# Both of these run in the browser, there's no need to send the photo for it.
BUTTON_TEXTS = json.dumps({code: [TEXTS[code]["waiting"], TEXTS[code]["measure"]] for _, code in LANGUAGES})
PHOTO_CHANGED = f"(photo, lang) => ({{ __type__: 'update', interactive: !!photo, value: {BUTTON_TEXTS}[lang][photo ? 1 : 0] }})"
# doesn't look at the photo, because it may still be uploading
LANGUAGE_CHANGED = f"(lang, old) => {{ const t = {BUTTON_TEXTS}; return t[lang][Object.values(t).some(x => x[1] === old) ? 1 : 0]; }}"
# On a phone the result is below everything else, so go to it. Next to the photo it's already in view.
# The picture first (to check the green frame), the answer is right under it.
SHOW_RESULT = """() => { setTimeout(() => {
  const picture = document.querySelector('#result-picture'), text = document.querySelector('#result-text');
  const go = document.querySelector('#measure');
  if (picture.getBoundingClientRect().top < go.getBoundingClientRect().bottom) return;
  const place = picture.querySelector('img') ? picture : text;
  // on huggingface.co the page around this one is what scrolls
  if (window.parentIFrame) window.parentIFrame.scrollToOffset(0, place.getBoundingClientRect().top + window.scrollY);
  else place.scrollIntoView({ behavior: 'smooth', block: 'start' });
}, 300); return []; }"""
# The back camera on a phone. Not mirrored, or a right hand becomes a left one.
# 4:3 like a normal photo, the distance check counts on it.
CAMERA = gr.WebcamOptions(mirror=False, constraints={"video": {
    "facingMode": {"ideal": "environment"}, "width": {"ideal": 2048}, "height": {"ideal": 1536}}})
# what the photo box gives when the file is damaged, or not a photo
UNREADABLE = "unreadable"
# gradio only says "Error" when the connection drops, so say what to do instead
CSS = f"""
span.error {{ font-size: 0 !important; }}
span.error::after {{ content: "{TEXTS['en']['dropped']}"; font-size: 1rem; }}
[dir=rtl] span.error::after {{ content: "{TEXTS['ar']['dropped']}" !important; }}
/* in the photo box it's more often a kind of file it doesn't take */
.one-photo span.error {{ white-space: normal; text-align: center; margin: 0 1rem; }}
.one-photo span.error::after {{ content: "{TEXTS['en']['photo_failed']}"; }}
[dir=rtl] .one-photo span.error::after {{ content: "{TEXTS['ar']['photo_failed']}" !important; }}
""" + """
[dir=rtl] .prose, [dir=rtl] .prose *, [dir=rtl] label, [dir=rtl] .block { direction: rtl; text-align: right; }
[dir=rtl] label { gap: 0.5rem; }
bdi { white-space: nowrap; }
/* the name of the box was on top of the numbers in the picture */
#result-picture:has(img) label { display: none; }
.ruler img { cursor: crosshair; }
/* long lines to tick, so one under the other */
#after-list .wrap, .long-choices .wrap { flex-direction: column; align-items: stretch; }
/* a long title made a grey scroll bar under the box on phones */
.block:has(> .label-wrap) { overflow: hidden !important; }
.prose td, .prose th { overflow-wrap: normal; word-break: normal; }
[dir=rtl] .copy label > span { padding-right: 2.5rem; }
/* Arabic and English lines in the same message */
.copy textarea { unicode-bidi: plaintext; text-align: start; }
#people th, #people td { padding: 0.35rem 0.5rem; }
[dir=rtl] .size label > span, [dir=rtl] .long-choices span, [dir=rtl] #arm label span, [dir=rtl] #arm [data-testid="block-info"], [dir=rtl] #clinic label span, [dir=rtl] #length label span, [dir=rtl] #length [data-testid="block-info"] { direction: rtl; }
"""


PALMS = (40, 130)  # mm, on the page that measures the palm
RULER_FAR = 20  # %, further than for any of the 39 adults, so something was measured wrong


def ref_choices(lang):
    return [(TEXTS[lang]["card"], "card"), (TEXTS[lang]["a4"], "a4")]


def design_choices(lang):
    t = TEXTS[lang]
    return [(t["designs"][d], d) for d in [*DESIGNS, *ARMS]] + [(t["other_design"], "other")]


def age_choices(lang):
    return [(TEXTS[lang]["child"], "child"), (TEXTS[lang]["adult"], "adult")]


def open_photo(box, data, normal=gr.Image.preprocess):
    try:
        picture = normal(box, data)
    except OSError:
        return UNREADABLE
    # some browsers send the full photo, and 48 megapixels takes minutes to measure
    if isinstance(picture, np.ndarray) and max(picture.shape[:2]) > LONGEST:
        f = LONGEST / max(picture.shape[:2])
        picture = cv2.resize(picture, None, fx=f, fy=f, interpolation=cv2.INTER_AREA)
    return picture


# Without this the page says that the connection dropped. It's on the class because gradio
# makes the box again when the language changes, and a change to one box would get lost.
gr.Image.preprocess = open_photo


def show_iphone_photo(file):
    # most browsers can't show HEIC, so the box would look broken. Swap it for a JPG of the same photo.
    try:
        with Image.open(file["path"]) as picture:
            if picture.format != "HEIF":
                return gr.skip()
            picture = ImageOps.exif_transpose(picture).convert("RGB")
    except (OSError, TypeError):  # not a photo, or removed already
        return gr.skip()
    picture.thumbnail((LONGEST, LONGEST))
    path = new_file("photo.jpg")
    picture.save(path, quality=90)
    return str(path)


def true_size_parts(picture, lang, is_open=False):
    # the download, the box to measure in, its photo, no points yet, the first hint
    if picture is None:
        return gr.update(value=None, visible=False), gr.update(visible=False), None, [], ""
    small = cv2.resize(picture, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA)
    shown = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
    return true_size_file(picture), gr.update(visible=True, open=is_open), shown, [], TEXTS[lang]["first_point"]


def new_file(name):
    # in gradio's own folder, so it gets deleted with the uploaded photos
    folder = Path(download.GRADIO_CACHE)
    folder.mkdir(parents=True, exist_ok=True)
    return Path(tempfile.mkdtemp(dir=folder)) / name


def true_size_file(picture):
    path = new_file("hand_true_size.jpg")
    save_true_size(path, picture)
    return gr.update(value=str(path), visible=True)


def on_photo(click):
    # a click before the photo has loaded comes without a place
    return click.index is not None and None not in click.index


def show_points(path, points, lang):
    t = TEXTS[lang]
    # always draw on the clean photo
    clean = cv2.imread(path, cv2.IMREAD_REDUCED_COLOR_2) if path else None
    if clean is None:  # deleted after an hour
        return None, [], t["photo_gone"]
    drawn, lengths = measure_points(clean, points, SHOWN_PX_PER_MM)
    lines = [f"**{i}:** <bdi>**{mm:.0f} {t['mm']}**</bdi>" for i, mm in enumerate(lengths, 1)]
    if len(points) % 2:
        lines.append(t["second_point"])
    elif len(points) >= MOST_POINTS:
        lines.append(t["enough_points"])
    else:
        lines.append(t["next_point"] if points else t["first_point"])
    return cv2.cvtColor(drawn, cv2.COLOR_BGR2RGB), points, "\n\n".join(lines)


def add_point(path, points, lang, click: gr.SelectData):
    if len(points) < MOST_POINTS and on_photo(click):
        points = points + [[v / SHOWN_PX_PER_MM for v in click.index]]
    return show_points(path, points, lang)


def undo_point(path, points, lang):
    return show_points(path, points[:-1], lang)


def show_palm(path, limb, percent, lang, beside=None):
    # limb: the thumb side of the wrist, its other side, the end of the palm, the two widest sides of the palm
    # beside: the size from the healthy hand, when this photo is the other hand
    t = TEXTS[lang]
    clean = cv2.imread(path, cv2.IMREAD_REDUCED_COLOR_2) if path else None
    if clean is None:  # deleted after an hour
        return None, [], t["photo_gone"]
    good = limb
    if len(limb) > 1 and np.hypot(*np.subtract(*limb[:2])) < WRIST_MM:
        good, text = limb[:1], t["fit_close"]
    elif len(limb) >= 3 and limb_size(limb)[1] < PALM_MM:
        good, text = limb[:2], t["fit_near"]
    elif len(limb) >= 3:
        text = fit_message(limb, percent, lang, beside)
    else:
        text = t["fit_clicks"][len(limb)]
    return cv2.cvtColor(draw_palm(clean, good, percent, SHOWN_PX_PER_MM), cv2.COLOR_BGR2RGB), limb, text


def fit_message(limb, percent, lang, beside=None):
    t = TEXTS[lang]
    wrist, palm = limb_size(limb)
    inside, deep = DESIGNS["phoenix-v3"].inside_mm * percent / 100, inside_length(percent)
    gap = (inside - wrist) / 2
    lines = [t["fit_now"].format(percent=percent, wrist=wrist, inside=inside, palm=palm, deep=deep)]
    if gap < 0:
        lines.append(t["fit_tight"])
    elif gap < PADDING_MM:
        lines.append(t["fit_no_padding"].format(gap=gap))
    else:
        lines.append(t["fit_gap"].format(gap=gap))
    if palm > deep:
        lines.append(t["fit_long"])
    if len(limb) < LIMB_POINTS:
        lines.append(t["fit_wide"][len(limb) - 3])
        return "\n\n".join(lines)
    if room(limb, percent) < 0:
        lines.append(t["fit_out"])
    # the answer goes first, what it looks like at the size on the slider comes after
    return "\n\n".join([*size_message(limb, lang, beside), *lines])


def smallest(limb):
    return smallest_size(limb, range(FIT_SIZES[0], FIT_SIZES[1] + 1, STEP))


def why_so_big(limb):
    # the place that makes the size bigger than the rest of the hand needs: (its name, the size without it)
    size, found = smallest(limb) or FIT_SIZES[1] + STEP, None
    middle, way = axes(limb)
    for i in range(3, LIMB_POINTS):  # the two widest sides. The others are needed to place the palm
        rest = smallest(limb[:i] + limb[i + 1 :])
        if rest and size - rest >= MUCH_BIGGER and (not found or rest < found[1]):
            found = "thumb" if (np.subtract(limb[i], middle) @ way[0]) > 0 else "other", rest
    return found


def reason(limb, lang):
    t, why = TEXTS[lang], why_so_big(limb)
    return [t["fit_why"][why[0]].format(size=why[1])] if why else []


def final_size(limb, beside):
    # the bigger of the two sizes: it has to go in, and it should look like the other hand.
    # None when there is nothing to compare with, or when the two are too far apart
    size = smallest(limb)
    if not size or not beside or size - beside["percent"] > FAR_APART:
        return None
    return max(size, beside["percent"])


def too_big_for_the_site(percent, design):
    return design == "phoenix" and not SIZING_RANGE[0] <= percent <= SIZING_RANGE[1]


def size_message(limb, lang, beside):
    t = TEXTS[lang]
    size, final = smallest(limb), final_size(limb, beside)
    if not size:
        return [t["fit_none"].format(most=FIT_SIZES[1]), *reason(limb, lang)]
    if not beside:
        return [t["fit_smallest"].format(size=size, padding=PADDING_MM)]
    both = t["fit_both"].format(healthy=beside["percent"], by=t["sheet_by_ruler"] if beside["ruler"] else t["fit_by_photo"], size=size, padding=PADDING_MM)
    if not final:
        return [t["fit_far"], both, *reason(limb, lang), t["fit_far_why"]]
    lines = [t["fit_final"].format(size=final), both, t["fit_bigger"] if final > beside["percent"] else t["fit_matches"]]
    if too_big_for_the_site(final, beside["design"]):
        lines.append(t["out_of_range"])
    return lines


def plain(text):
    # the page has no markdown
    return re.sub(r"\*\*|</?bdi>", "", text)


def final_sheet(path, limb, lang, beside):
    # one page with both hands on it, for whoever makes the device
    t = TEXTS[lang]
    nothing = gr.update(value=None, visible=False)
    if not path or not beside or len(limb) < LIMB_POINTS or limb_size(limb)[1] < PALM_MM:
        return nothing
    clean, size, least = cv2.imread(path, cv2.IMREAD_REDUCED_COLOR_2), final_size(limb, beside), smallest(limb)
    if clean is None:
        return nothing
    wrist, palm = limb_size(limb)
    # no size to print: the same page, as a question for a volunteer. The picture shows where it's too tight
    ask, size = not size, size or beside["percent"]
    design = DESIGNS["phoenix-v3" if too_big_for_the_site(size, beside["design"]) else beside["design"]]
    lines = [
        f"{t['fit_sheet_healthy']}: {beside['palm']:.0f} {t['mm']} ({t['sheet_by_ruler'] if beside['ruler'] else t['fit_by_photo']}), {beside['percent']}%",
        t["fit_sheet_other"].format(wrist=wrist, palm=palm),
        t["fit_sheet_from"].format(size=least, padding=PADDING_MM) if least else t["fit_sheet_never"].format(most=FIT_SIZES[1]),
        *([plain(line) for line in reason(limb, lang)] if ask else []),
        t["sheet_design"].format(name=design.name),
        design.url,
        t["sheet_wrist"],
        t["sheet_side"],
    ]
    if not beside["ruler"]:
        lines.insert(3, t["sheet_ruler"])
    shown = cv2.cvtColor(draw_palm(clean, limb, size, SHOWN_PX_PER_MM), cv2.COLOR_BGR2RGB)
    page = new_file("hand_final.pdf")
    save_sheet(page, shown, t["fit_ask_title"] if ask else t["scale"].format(percent=size), t["sheet_name"].format(date=date.today().isoformat()), lines,
               t["before"].format(inside=design.inside_mm * size / 100), [t["note"], SPACE], lang == "ar")
    return gr.update(value=str(page), visible=True, label=t["fit_ask"] if ask else t["fit_sheet"])


def start_palm(path, tool, design, lang, healthy=None):
    # after every photo: only the Phoenix hands have a palm to show, and only a real-size photo can show it
    nothing = gr.update(value=None, visible=False)
    if not path or design not in DESIGNS:
        return gr.update(visible=False), None, [], "", gr.skip(), healthy, None, nothing
    size, beside = gr.skip(), None
    if tool:
        # start from the size that was suggested. The next photo can be the other hand, then it stays
        percent = scale_for(DESIGNS[design], tool["palm"], tool["length"]).percent
        size = min(max(percent, FIT_SIZES[0]), FIT_SIZES[1])
        healthy = {"percent": percent, "palm": tool["palm"], "ruler": False} if tool["trusted"] else None
    elif healthy:
        beside = {**healthy, "design": design}
    # a hand that can't be measured is often the one that needs the device, so show it the box
    return gr.update(visible=True, open=not tool), *show_palm(path, [], 100, lang), size, healthy, beside, nothing


def healthy_by_ruler(tool, palm, healthy):
    # the ruler decides here too
    palm = in_mm(palm or "", 35, 130)
    if not tool or tool["design"] not in DESIGNS or not palm:
        return healthy
    return {"percent": scale_for(DESIGNS[tool["design"]], palm, palm).percent, "palm": palm, "ruler": True}


def add_limb_point(path, limb, percent, lang, beside, snap, click: gr.SelectData):
    if len(limb) < LIMB_POINTS and on_photo(click):
        point = [v / SHOWN_PX_PER_MM for v in click.index]
        clean = cv2.imread(path, cv2.IMREAD_REDUCED_COLOR_2) if snap and path else None
        limb = limb + [point if clean is None else to_edge(clean, point, SHOWN_PX_PER_MM)]
    return *show_palm(path, limb, percent, lang, beside), final_sheet(path, limb, lang, beside)


def undo_limb_point(path, limb, percent, lang, beside):
    return *show_palm(path, limb[:-1], percent, lang, beside), gr.update(value=None, visible=False)


def resize_palm(path, limb, percent, lang, beside=None):
    # leaves the points alone, or it could bring back old ones while a click is still on its way
    picture, _, text = show_palm(path, limb, percent, lang, beside)
    return picture, text


def middle(photos):
    # the middle value, so one bad photo doesn't pull the result
    return {k: median(p[k] for p in photos) for k in ("length", "knuckles", "palm")}


def too_different(photos):
    # with two photos there's no way to tell which one is wrong. From three on, one odd photo is fine
    m = middle(photos)
    if len(photos) == 2:
        a, b = photos
        return any(abs(a[k] - b[k]) > MAX_DIFFERENCE * m[k] for k in ("length", "palm"))
    odd = [p for p in photos if any(abs(p[k] - m[k]) > MAX_DIFFERENCE * m[k] for k in ("length", "palm"))]
    return len(odd) > 1


def another_button(lang, photos):
    return gr.update(value=TEXTS[lang]["another"], visible=0 < len(photos) < MOST_PHOTOS, interactive=True)


def add_photo(lang):
    # take the old photo away and remember that the next one is the same hand
    return None, True, gr.update(value=TEXTS[lang]["add_now"], interactive=False)


def between(value, part, lang):
    low, high = likely_range(value, part)
    return TEXTS[lang]["between"].format(low=low, high=high)


def make_sheet(rgb, title, design, m, photos, lang, ruler=None, odd=False, age=None):
    # m: from the photo, photos: how many, ruler: what someone measured on the hand (it wins)
    # odd: the ruler and the photo are far apart
    t = TEXTS[lang]
    ruler = ruler or {}
    lines = []
    for k in ("length", "palm"):
        if ruler.get(k):
            lines.append(f"{t[k]}: {ruler[k]:.0f} {t['mm']} ({t['sheet_by_ruler']})")
        elif k in m:
            lines.append(f"{t[k]}: {m[k]:.1f} {t['mm']} ({t['likely']}: {between(m[k], k, lang)})")
    if odd:
        lines.append(t["ruler_far"])
    if ruler:
        lines.append(t["sheet_on_photo"])
    elif design != "other":
        lines.append(t["sheet_ruler"])
    if photos > 1:
        lines.append(t["sheet_photos"].format(n=photos))
    known = {**DESIGNS, **ARMS}.get(design)
    if known:
        lines += [t["sheet_design"].format(name=known.name), known.url]
    if design in ARMS:
        lines += [t["sheet_forearm"], t["sheet_upper_arm"]]
    if design in DESIGNS:
        lines.append(t["sheet_wrist"])
    before = ""
    if design in ARMS:
        before = t["arm_before"]
    elif design in DESIGNS:
        palm = ruler.get("palm") or m["palm"]
        before = t["before"].format(inside=DESIGNS[design].inside_mm * scale_for(DESIGNS[design], palm, palm).percent / 100)
        plan = growth_plan(design, palm, age)[1:]
        if plan:
            lines.append(f"{t['growth_sheet']} " + " · ".join(f"{t['growth_years'][n]} {percent}%" for n, _, percent in plan))
    path = new_file("hand_result.pdf")
    save_sheet(path, rgb, title, t["sheet_name"].format(date=date.today().isoformat()), [*lines, t["sheet_side"]], before, [t["note"], SPACE], lang == "ar")
    return gr.update(value=str(path), visible=True, label=t["sheet_with_ruler"] if ruler else t["sheet"])


def mark_parts(photo, marks, lang, is_open=False):
    # the box to mark the card in, the photo with the marks on it, the marks, what to do next, the button
    t = TEXTS[lang]
    if photo is None or photo is UNREADABLE:
        return gr.update(visible=False), None, [], "", gr.update(interactive=False)
    f = min(1.0, MARK_SIZE / max(photo.shape[:2]))
    shown = cv2.resize(photo, None, fx=f, fy=f, interpolation=cv2.INTER_AREA)
    ready = len(marks) == 4 and can_be_corners(np.array(marks))
    points = [tuple(int(round(v * f)) for v in p) for p in marks]
    if ready:
        cv2.polylines(shown, [order_corners(np.array(points)).astype(np.int32)], True, (0, 200, 0), 2)
    for p in points:
        cv2.circle(shown, p, 7, (255, 255, 255), -1, cv2.LINE_AA)
        cv2.circle(shown, p, 5, (230, 0, 0), -1, cv2.LINE_AA)
    if len(marks) < 4:
        hint = t["mark_next"].format(n=len(marks) + 1)
    else:
        hint = t["mark_ready"] if ready else t["mark_bad"]
    return gr.update(visible=True, open=is_open), shown, marks, hint, gr.update(interactive=ready)


def add_mark(photo, marks, lang, click: gr.SelectData):
    if photo is not None and len(marks) < 4 and on_photo(click):
        f = min(1.0, MARK_SIZE / max(photo.shape[:2]))
        marks = marks + [[v / f for v in click.index]]
    return mark_parts(photo, marks, lang, is_open=True)


def undo_mark(photo, marks, lang):
    return mark_parts(photo, marks[:-1], lang, is_open=True)


def wrist_parts(photo, points, lang):
    # one side photo: the box to put it in, the photo to click on, the points, the angle, what to do next, the buttons
    t = TEXTS[lang]
    hide, show = gr.update(visible=False), gr.update(visible=True)
    if photo is None or photo is UNREADABLE:
        return gr.update(visible=True, value=None), gr.update(value=None, visible=False), [], None, t["cant_open"] if photo is UNREADABLE else "", hide, hide
    f = min(1.0, MARK_SIZE / max(photo.shape[:2]))
    shown = cv2.resize(photo, None, fx=f, fy=f, interpolation=cv2.INTER_AREA)
    points = in_order(points) if len(points) == 3 else points
    spots = [tuple(int(round(v * f)) for v in p) for p in points]
    line = max(3, round(max(shown.shape[:2]) / 200))
    for a, b in zip(spots, spots[1:]):
        cv2.line(shown, a, b, (22, 92, 200), line, cv2.LINE_AA)
    for p in spots:
        cv2.circle(shown, p, 2 * line + 2, (255, 255, 255), -1, cv2.LINE_AA)
        cv2.circle(shown, p, 2 * line, (230, 0, 0), -1, cv2.LINE_AA)
    angle = None
    if len(points) < 3:
        hint = t["wrist_points"][len(points)]
    elif points_usable(points, photo.shape):
        angle = bend_angle(*points)
        hint = t["wrist_angle"].format(angle=angle)
    else:
        hint = t["wrist_bad"]
    return hide, gr.update(value=shown, visible=True), points, angle, hint, show, show


def add_wrist_point(photo, points, lang, click: gr.SelectData):
    if photo is not None and len(points) < 3 and on_photo(click):
        f = min(1.0, MARK_SIZE / max(photo.shape[:2]))
        points = points + [[v / f for v in click.index]]
    return wrist_parts(photo, points, lang)


def undo_wrist_point(photo, points, lang):
    return wrist_parts(photo, points[:-1], lang)


def wrist_answer(down, up, lang):
    t = TEXTS[lang]
    if down is None and up is None:
        return "", gr.update(value="", visible=False)
    if down is None or up is None:
        return t["wrist_other"], gr.update(value="", visible=False)
    # always in English, so all the answers look the same
    line = f"Wrist bend from side photos: {down:.0f} degrees towards the palm, {up:.0f} degrees towards the back of the hand (about 10 degrees either way)"
    return "\n\n".join([t["wrist_result"][wrist_enough(down, up)], t["wrist_strength"]]), gr.update(value=line, visible=True)


def after_choices(lang):
    return [(label, key) for key, (label, _) in TEXTS[lang]["after_problems"].items()]


def after_message(found, lang):
    t = TEXTS[lang]
    return "\n".join([t["after_hello"], *(f"- {t['after_problems'][k][0]}" for k in found), t["after_bye"]])


def check_after(found, lang):
    t = TEXTS[lang]
    if not found:
        return t["after_fine"], gr.update(value="", visible=False)
    found = [k for k in t["after_problems"] if k in found]  # the serious ones first
    parts = []
    for title, keys in (("after_stop", [k for k in found if k in STOP]), ("after_fix", [k for k in found if k not in STOP])):
        if keys:
            parts += [t[title], *(t["after_problems"][k][1] for k in keys)]
    # the maker is often in another country, so add it in English too
    message = "\n\n".join(after_message(found, code) for code in dict.fromkeys([lang, "en"]))
    return "\n\n".join(parts), gr.update(value=message, visible=True)


def follow_up_page(lang):
    t = TEXTS[lang]
    path = new_file("hand_follow_up.pdf")
    save_follow_up(path, t["follow_up"], [t["note"], SPACE], lang == "ar")
    return gr.update(value=str(path), label=t["after_page"], interactive=True)


def training(lang):
    t = TEXTS[lang]
    return "\n\n".join([*titled_lists(t["train_steps"]), t["train_stop"], f"*{t['train_note']}*"])


def training_page(lang):
    t = TEXTS[lang]
    path = new_file("practice_plan.pdf")
    save_training_page(path, t["train_sheet"], t["train_steps"], t["train_stop"].split(". ")[0] + ".", [SPACE], lang == "ar")
    return gr.update(value=str(path), label=t["train_page"], interactive=True)


def size_bands():
    # which palm widths get which print size, the same rule as scale_for: [(from mm, to mm, percent)]
    step = DESIGNS["phoenix"].hand_width_mm * STEP / 100
    bands = [(step * (n - 1), step * n, STEP * n) for n in range(1, 60)]
    return [(max(low, PALMS[0]), min(high, PALMS[1]), percent) for low, high, percent in bands if low < PALMS[1] and high > PALMS[0]]


def palm_page(lang):
    t = TEXTS[lang]
    path = new_file("measure_the_palm.pdf")
    save_palm_page(path, t["palm_page"], size_bands(), Path(__file__).with_name("palm_guide.jpg"), [t["note"], SPACE], lang == "ar")
    return gr.update(value=str(path), label=t["palm_download"], interactive=True)


def which_choices(key, lang):
    return [(label, value) for value, label in TEXTS[lang]["which_ask"][key][1].items()]


def which_design(age, arm, wrist, elbow):
    # e-NABLE's rules: a palm and a wrist that bends -> Phoenix, no wrist but an elbow that bends -> arm.
    # Gives the answer, or the question that is still needed
    if not age:
        return None, "age"
    if age == "young":
        return "young", None
    if not arm:
        return None, "arm"
    if arm in ("above", "fingers"):
        return arm, None
    if arm == "palm":
        if not wrist:
            return None, "wrist"
        if wrist != "no":
            return "phoenix" if wrist == "yes" else "check", None
    if not elbow:
        return None, "elbow"
    return "arm" if elbow == "yes" else "none", None


def show_design(age, arm, wrist, elbow, design, lang):
    t = TEXTS[lang]
    found, missing = which_design(age, arm, wrist, elbow)
    if missing:
        return t["which_missing"].format(question=t["which_ask"][missing][0]), gr.skip()
    if found == "arm":
        design = next(iter(ARMS))
    elif found in ("phoenix", "check") and design not in DESIGNS:
        design = "phoenix"
    name = DESIGNS[design].name if design in DESIGNS else ""
    return f"{t['which_result'][found].format(design=name)}\n\n*{t['which_note']}*", design


def arm_sides(lang):
    return [(label, side) for side, label in TEXTS[lang]["arm_side"][1].items()]


def titled_lists(lists):
    return [part for title, lines in lists.items() for part in (f"**{title}**", "\n".join(f"- {line}" for line in lines))]


def arm_questions(lang):
    t = TEXTS[lang]
    ask = t["arm_ask"]
    parts = ["\n".join(f"{i}. {line}" for i, line in enumerate(ask["questions"], 1))]
    parts += titled_lists({ask["stop_title"]: ask["stop"], ask["care_title"]: ask["care"]})
    return "\n\n".join([*parts, t["arm_ask_note"]])


def arm_tips(lang):
    t = TEXTS[lang]
    return "\n\n".join([*titled_lists(t["arm_tips"]), t["arm_tips_note"]])


def check_arm(side, *values):
    # the numbers of an arm that ends above the elbow: what they say, and a page for the prosthetist
    *texts, tall, lang = values
    t, no_page = TEXTS[lang], gr.update(value=None, visible=False)
    mm = {}
    for key, text in zip(LIMITS, texts):
        mm[key] = tape_mm(text, key)
        if mm[key] is None and (text or "").strip():
            return t["arm_wrong"].format(field=t["arm_fields"][key][0]), no_page
    height = person_height(tall)
    if height is None and (tall or "").strip():
        return t["arm_wrong"].format(field=t["arm_height"][0]), no_page
    guessed = not mm["upper"]
    upper = mm["upper"] or upper_from_height(height)
    if not mm["limb"] or not upper:
        return t["arm_need"], no_page
    limb, cm = mm["limb"], {"limb": f"{mm['limb'] / 10:.1f}", "upper": f"{upper / 10:.1f}"}
    found = elbow_room(limb, upper, guessed)
    if not found:
        return t["arm_longer"].format(**cm), no_page
    room, answer = found
    lines = [t["arm_share_guess" if guessed else "arm_share"].format(share=min(round(100 * limb / upper), 100), **cm),
             t["arm_room"][answer].format(room=f"{room / 10:.0f}")]
    if limb < SHORT * upper:
        lines.append(t["arm_short"])
    if mm["fore"]:
        lines.append(t["arm_fore"].format(fore=f"{mm['fore'] / 10:.1f}"))
        if not guessed and not FORE_TO_UPPER[0] <= mm["fore"] / upper <= FORE_TO_UPPER[1]:
            lines.insert(0, t["arm_odd"])
    page = t["arm_page"]
    # an empty line for what wasn't measured, so it can be written by hand
    numbers = [f"{t['arm_fields'][key][0]}: {f'{value / 10:.1f}' if value else '________'}" for key, value in mm.items()]
    if guessed:
        numbers.append(page["guess"].format(height=f"{height / 10:.0f}"))
    path = new_file("arm_measurements.pdf")
    save_arm_page(path, page, page["side"].format(side=t["arm_side"][1].get(side, "________")), numbers, [*lines, t["arm_note"]], t["arm_ask"], [SPACE], lang == "ar")
    return "\n\n".join([*lines, f"*{t['arm_note']}*"]), gr.update(value=str(path), label=t["arm_sheet"], visible=True)


def check_length(*values):
    # the device next to the other arm, before the forearm is printed for the last time
    *texts, lang = values
    t, mm = TEXTS[lang], {}
    for key, text in zip(LENGTHS, texts):
        mm[key] = tape_mm(text, key, LENGTHS)
        if mm[key] is None and (text or "").strip():
            return t["arm_wrong"].format(field=t["length_fields"][key][0])
    fore, device, part, upper, device_upper = mm.values()
    if not fore or not device:
        return t["length_need"]
    if bool(upper) != bool(device_upper):
        return t["length_both"]
    lower = device_upper - upper if upper else 0
    if max(abs(device - fore), abs(lower)) > SWAPPED:
        return t["length_again"]
    cm = {"device": f"{device / 10:.1f}", "fore": f"{fore / 10:.1f}"}
    change = forearm_change(fore, device)
    if change:
        least, most = (f"{abs(v) / 10:.1f}" for v in change)
        lines = [t["length_change"]["shorter" if change[0] < 0 else "longer"].format(least=least, most=most, **cm)]
        if part:
            low, high = sorted(part + v for v in change)
            fits = low > part / 2 and high < part * 1.5
            lines.append(t["length_part"].format(low=f"{low / 10:.1f}", high=f"{high / 10:.1f}", part=f"{part / 10:.1f}") if fits else t["length_part_odd"])
    else:
        lines = [t["length_good"].format(**cm)]
    if upper:
        elbow = "level" if abs(lower) <= TAPE else "lower" if lower > 0 else "higher"
        lines.append(t["length_elbow"][elbow].format(off=f"{abs(lower) / 10:.1f}"))
    return "\n\n".join([*lines, f"*{t['length_note']}*"])


def clinic_choices(key, lang):
    return [(label, value) for value, label in TEXTS[lang]["clinic_ask"][key][1].items()]


def make_clinic_page(tool, age, *values):
    # answers in any language, the page for the clinic is in English
    *answers, lang = values
    asked, tape = answers[:len(CLINIC)], answers[len(CLINIC):]
    t, no_page = TEXTS[lang], gr.update(value=None, visible=False)
    years = years_old(age)
    if years is None and (age or "").strip():
        return t["clinic_odd_age"], no_page
    given = {key: [a] if isinstance(a, str) else list(a or []) for key, a in zip(CLINIC, asked)}
    if len(given["now"]) > 1 and "fine" in given["now"]:
        given["now"].remove("fine")
    for key in ("level", "side"):
        if not given[key]:
            return t["which_missing"].format(question=t["clinic_ask"][key][0]), no_page
    mm = {key: tape_mm(text, key) for key, text in zip(LIMITS, tape)}
    pages = []
    for code in ("en", "ar") if lang == "ar" else ("en",):
        words = TEXTS[code]
        page = words["clinic_page"]
        rows = [(words["clinic_age"], f"{years:g}" if years else page["empty"])]
        for key in CLINIC:
            question, labels = words["clinic_ask"][key]
            # the order of the list, not of the clicks, and without "you can tick more than one"
            chosen = [label for value, label in labels.items() if value in given[key]]
            rows.append((re.split(r"(?<=[?؟.]) ", question.split(". ", 1)[1])[0].rstrip("."), " / ".join(chosen) or page["empty"]))
        rows[0] = (rows[0][0].split(". ", 1)[1], rows[0][1])
        numbers = [page["hand"].format(length=f"{tool['length']:.0f}", palm=f"{tool['palm']:.0f}")] if tool and tool["trusted"] else []
        numbers += [f"{page['arm'][key]}: {value / 10:.1f} {page['cm']}" for key, value in mm.items() if value]
        urgent = [words["clinic_ask"]["now"][1][key] for key in ("infection", "wound") if key in given["now"]]
        pages.append((page, page["first"].format(what=" / ".join(urgent)) if urgent else "", rows, numbers, [SPACE], code == "ar"))
    path = new_file("before_the_visit.pdf")
    save_clinic_page(path, pages)
    lines = [t["clinic_urgent"]] if "infection" in given["now"] else []
    return "\n\n".join([*lines, t["clinic_ready"]]), gr.update(value=str(path), label=t["clinic_file"], visible=True)


def read_people(text):
    # one person per line: [(code or None, age, palm, length)], or None for a line I can't split
    rows = []
    for line in (text or "").splitlines():
        if not line.strip():
            continue
        mark = next((m for m in ("\t", ";", "؛") if m in line), None)
        parts = [part.strip() for part in (line.split(mark) if mark else re.split("[,،]", line))]
        if not rows and not re.search(r"\d", line):
            continue  # the names of the columns
        # 7,5 with commas between the columns too can't be told apart. A spreadsheet may have more columns
        if len(parts) < 3 or (not mark and len(parts) > 4):
            rows.append(None)
            continue
        code, age, palm, length = (parts + [""])[:4]
        # a digit is needed, so names don't end up in the table
        rows.append((code if re.fullmatch(r"\w[\w-]{0,9}", code) and re.search(r"\d", code) else None, age, palm, length))
    return rows


def person_size(age, palm, length):
    # what's known about one person: years, palm, length, print size now and in a year, what to look at
    years, notes = years_old(age), []
    palm_mm, length_mm = in_mm(palm, 35, 130), in_mm(length, 80, 250)
    if age and years is None:
        notes.append("age")
    if length and not length_mm:
        notes.append("length")
    size = later = None
    if years is not None and years < TOO_YOUNG:
        notes.append("young")
    elif not palm_mm:
        if in_mm(palm, 131, 250) and in_mm(length, 35, 130):
            notes = [note for note in notes if note != "length"] + ["swapped"]
        else:
            notes.append("palm")
    elif length_mm and palm_mm >= length_mm:
        notes.append("swapped")
    else:
        scale = scale_for(DESIGNS["phoenix"], palm_mm, length_mm or palm_mm)
        size = scale.percent
        if not SIZING_RANGE[0] <= size <= SIZING_RANGE[1]:
            notes.append("range")
        if length_mm and scale.far_apart:
            notes.append("apart")
        if years and years < GROWN:
            plan = growth_plan("phoenix", palm_mm, years)
            later = plan[1][2] if plan else None
            if not plan:
                notes.append("teen")
    return years, palm_mm, length_mm, size, later, notes


def size_people(text, lang):
    t, no_file = TEXTS[lang], gr.update(value=None, visible=False)
    people = read_people(text)
    if not people:
        return t["people_none"], no_file
    if len(people) > MOST_PEOPLE:
        return t["people_many"].format(most=MOST_PEOPLE), no_file
    codes = [person[0] for person in people if person]
    rows, sizes, look = [], [], 0
    for n, person in enumerate(people, 1):
        code, *numbers = person or (None, "", "", "")
        years, palm, length, size, later, notes = person_size(*numbers) if person else (None, None, None, None, None, ["line"])
        if code and codes.count(code) > 1:
            notes.append("twice")
        look += bool(set(notes) - {"teen"})
        sizes += [size] if size else []
        # the size right after the code, a phone only shows the first columns
        rows.append([code or t["people_line"].format(n=n), f"{size}%" if size else "", f"{later}%" if later else "", " / ".join(t["people_notes"][note] for note in notes),
                     f"{years:g}" if years is not None else "", f"{palm:.0f}" if palm else "", f"{length:.0f}" if length else ""])
    path = new_file("waiting_list.csv")
    with open(path, "w", encoding="utf-8-sig", newline="") as f:  # Excel needs the mark to show Arabic
        csv.writer(f).writerows([t["people_columns"], *rows])
    lines = [t["people_total"].format(sized=len(sizes), all=len(rows))]
    if sizes:
        lines.append(t["people_sizes"].format(sizes=" · ".join(f"<bdi>**{size}%** × {sizes.count(size)}</bdi>" for size in sorted(set(sizes)))))
    lines += [t["people_check"].format(n=look)] if look else []
    lines += [t["people_dropped"]] if any(person and not person[0] for person in people) else []
    lines.append("\n".join("| " + " | ".join(row) + " |" for row in [t["people_columns"], ["---"] * 7, *rows]))
    return "\n\n".join(lines), gr.update(value=str(path), label=t["people_file"], visible=True)


def compare_parts(tool, lang):
    # the box to compare with a ruler, what the tool measured, and empty places for the ruler and the answer
    return gr.update(visible=tool is not None, open=False), tool, "", "", "", gr.update(value="", visible=False)


def in_mm(text, low, high):
    # some people write 17.5 cm, others 175 mm. None if it can't be a hand
    try:
        value = float(text.strip().replace(",", ".").replace("٫", "."))  # ١٧٥ works too
    except ValueError:
        return None
    value = value * 10 if value < 40 else value
    return value if low <= value <= high else None


def person_height(text):
    # 140, 140 cm or 1.40 m, in mm. None if it can't be a height
    try:
        value = float((text or "").lower().replace("cm", "").replace("سم", "").replace("m", "").replace("متر", "").strip().replace(",", ".").replace("٫", "."))
    except ValueError:
        return None
    value = value * 100 if value < 3 else value
    return value * 10 if 80 <= value <= 230 else None


def years_old(text):
    # 7, 7.5 or "7 years". None if it can't be an age
    text = (text or "").lower()
    for word in ("years", "year", "سنوات", "سنين", "سنة", "عام"):
        text = text.replace(word, "")
    try:
        value = float(text.strip().replace(",", ".").replace("٫", "."))
    except ValueError:
        return None
    return value if 0 < value <= 110 else None


def growth_plan(design, palm, age):
    # palm width and print size now and in the next years: [(years, mm, percent)]
    if design not in DESIGNS or not age:
        return []
    later = [(n, palm_later(palm, age, n)) for n in range(4)]
    plan = [(n, mm, scale_for(DESIGNS[design], mm, mm).percent) for n, mm in later if mm]
    return plan if len(plan) > 1 else []


def growth_text(design, palm, age, t):
    if not age or age >= GROWN:
        return []
    if age < TOO_YOUNG:
        return [t["too_young"]]
    plan = growth_plan(design, palm, age)
    if not plan:
        return [t["growth_teen"]] if design in DESIGNS and age > 11 else []
    rows = [f"| {t['growth_when']} | {t['palm']} | {t['growth_size']} |", "|---|---|---|"]
    rows += [f"| {t['growth_years'][n]} | <bdi>{mm:.0f} {t['mm']}</bdi> | **{percent}%** |" for n, mm, percent in plan]
    return [t["growth"].format(mm=plan[1][1] - plan[0][1]), "\n".join(rows), t["growth_note"]]


def size_from_ruler(tool, ruler, t):
    # a ruler on the hand is better than a photo, so it decides the size when there is one
    # the title and what to know about it, or None if it can't be worked out
    design, palm, length = tool["design"], ruler["palm"], ruler["length"]
    if design in ARMS and length:
        arm = ARMS[design]
        hand = arm.hand_setting(length)
        limit = [t["arm_limit"].format(low=arm.hand_mm[0], high=arm.hand_mm[1], length=length)] if abs(hand - length) > 1 else []
        return t["arm_title"].format(hand=hand), limit
    if design in DESIGNS and palm:
        s = scale_for(DESIGNS[design], palm, length or tool["length"])
        notes = [t["ruler_inside"].format(inside=DESIGNS[design].inside_mm * s.percent / 100)]
        if design == "phoenix" and not SIZING_RANGE[0] <= s.percent <= SIZING_RANGE[1]:
            notes.append(t["out_of_range"])
        return t["scale"].format(percent=s.percent), notes
    if design == "other" and palm and tool["width"]:
        return t["scale"].format(percent=scaling_percent(palm, tool["width"])), []
    return None


def compare(tool, length, palm, age, lang, shown=None):
    t = TEXTS[lang]
    length, palm = (length or "").strip(), (palm or "").strip()
    nothing = gr.update(value="", visible=False)
    if not tool:
        return "", nothing, gr.skip()
    ruler = {"length": in_mm(length, 80, 250), "palm": in_mm(palm, 35, 130)}
    if (length and not ruler["length"]) or (palm and not ruler["palm"]) or not (length or palm):
        return t["compare_check"], nothing, gr.skip()
    known = [k for k in ruler if ruler[k]]
    off = {k: 100 * (tool[k] / ruler[k] - 1) for k in known}
    odd = max(abs(v) for v in off.values()) > RULER_FAR

    text, page_file = [t["ruler_far"], ""] if odd else [], gr.skip()
    size = size_from_ruler(tool, ruler, t)
    if size:
        title, notes = size
        text += [f"### {t['ruler_size']} {title}", ""]
        for note in [*notes, t["ruler_sheet"]]:
            text += [note, ""]
        if palm and not odd:
            for part in growth_text(tool["design"], ruler["palm"], tool.get("years"), t):
                text += [part, ""]
        if shown is not None:
            # leave out the numbers from the photo when they looked wrong
            m = {k: tool[k] for k in ("length", "palm")} if tool["trusted"] and not odd else {}
            photos = tool["photos"] if len(known) < 2 and m else 1
            page_file = make_sheet(shown, title, tool["design"], m, photos, lang, ruler, odd, tool.get("years"))
    elif tool["design"] in DESIGNS:
        text += [t["ruler_palm"], ""]

    rows = [f"| {t['mm']} | {t['by_tool']} | {t['by_ruler']} | {t['difference']} |", "|---|---|---|---|"]
    for k in known:
        rows.append(f"| {t[k]} | {tool[k]:.0f} | {ruler[k]:.0f} | **\u2066{off[k]:+.1f}%\u2069** |")
    # always in English, so all the answers look the same
    names = {"length": "length", "palm": "palm width"}
    parts = [f"{names[k]}: tool {tool[k]:.1f}, ruler {ruler[k]:.0f} mm ({off[k]:+.1f}%)" for k in known]
    if age:
        parts.append(age)
    parts += [tool["ref"], f"{tool['photos']} photo{'s' if tool['photos'] > 1 else ''}", f"phone about {tool['distance'] / 10:.0f} cm away"]
    if tool["marked"]:
        parts.append("card marked by hand")
    return "\n".join([*text, *rows, "", t["compare_send"]]), gr.update(value="; ".join(parts), visible=True), page_file


def measure(photo, ref, design="phoenix", design_width=None, lang="en", photos=(), adding=False, tall="", years=""):
    out = run(photo, ref, design, design_width, lang, photos, adding, tall, years)
    # no real-size photo means that it couldn't find the card, or wasn't sure
    return *out[:-1], *mark_parts(photo, [], lang, is_open=not out[2]["visible"]), *compare_parts(out[-1], lang)


def measure_marked(photo, ref, design, design_width, lang, photos, adding, tall, years, marks):
    if photo is None or len(marks) != 4:
        return measure(photo, ref, design, design_width, lang, photos, adding, tall, years)
    if not adding:
        # this photo may be in the list already, with the wrong card
        photos, adding = photos[:-1], True
    out = run(photo, ref, design, design_width, lang, photos, adding, tall, years, marks)
    return *out[:-1], *mark_parts(photo, marks, lang), *compare_parts(out[-1], lang)


def run(photo, ref, design="phoenix", design_width=None, lang="en", photos=(), adding=False, tall="", years="", marks=None):
    t = TEXTS[lang]
    photos = list(photos) if adding else []
    marked = np.array(marks) if marks else None
    kept = f"\n\n{t['kept'].format(n=len(photos))}" if photos else ""
    no_sheet = gr.update(value=None, visible=False)
    # when a photo can't be used, the ones before it stay
    # the last one is what the tool measured, to compare with a ruler
    not_added = (no_sheet, another_button(lang, photos), photos, bool(photos), None)
    if photo is None:
        return None, t["no_photo"] + kept, *true_size_parts(None, lang), *not_added
    if photo is UNREADABLE:
        return None, t["cant_open"] + kept, *true_size_parts(None, lang), *not_added

    # gradio gives RGB, opencv works in BGR
    image = cv2.cvtColor(np.asarray(photo), cv2.COLOR_RGB2BGR)
    width = design_width if design == "other" and design_width and design_width > 0 else None

    try:
        r = measure_photo(image, REFERENCES[ref], width, marked)
    except MeasureError as e:
        text = t["errors"].get(str(e), str(e))
        # the hand that needs the device may not look like a whole hand, but its photo is still useful
        flat = flatten_photo(image, REFERENCES[ref], marked) if str(e) == "no hand found" else None
        if flat is None:
            if str(e) == "no hand found":
                text += f"\n\n{t['mark_flat']}"
            return None, text + kept, *true_size_parts(None, lang), *not_added
        return None, f"{text}\n\n{t['only_flat']}\n\n{t['flat_help']}{kept}", *true_size_parts(flat, lang, is_open=True), *not_added

    shown = cv2.cvtColor(r.annotated, cv2.COLOR_BGR2RGB)
    if photos and not r.problems and r.handedness != photos[0]["hand"]:
        text = t["other_side"].format(now=t[r.handedness], before=t[photos[0]["hand"]])
        return shown, f"### ⚠️ {text}{kept}", *true_size_parts(r.true_size, lang), *not_added

    good = not r.problems and not r.palm_up
    if good:
        photos.append({"length": r.hand_length_mm, "knuckles": r.knuckle_width_mm, "palm": r.palm_width_mm, "hand": r.handedness})
    one = {"length": r.hand_length_mm, "knuckles": r.knuckle_width_mm, "palm": r.palm_width_mm}
    m = middle(photos) if good else one

    # keep "85.7 mm" in one piece inside right-to-left text
    mm = lambda v: f"<bdi>{v:.1f} {t['mm']}</bdi>"
    rows = [[t[k], f"**{mm(m[k])}**"] for k in ("length", "palm")]
    if good:
        rows = [["", t["by_tool"], t["likely"]], *([*row, f"<bdi>{between(m[k], k, lang)}</bdi>"] for row, k in zip(rows, ("length", "palm")))]
    else:
        rows = [["", ""], *rows]
    rows.insert(1, ["---"] * len(rows[0]))
    table = "\n".join(f"| {' | '.join(row)} |" for row in rows)
    palm_low, palm_high = likely_range(m["palm"], "palm")
    details = [
        f"{t['hand']}: {t[r.handedness]}",
        f"{t['knuckles']}: {mm(m['knuckles'])}",
        t["tested"],
    ]

    # the answer first, then what to do with it, the numbers after that
    if r.problems:
        # no print size from a measurement that looks wrong
        reasons = "\n".join(f"- {t['problems'].get(p, p)}" for p in r.problems)
        parts = [f"### ⚠️ {t['dont_use']}\n{t['retake']}\n{reasons}"]
        if r.true_size is not None:
            parts.append(t["only_flat"])
        parts.append(table)
    elif design in DESIGNS:
        s = scale_for(DESIGNS[design], m["palm"], m["length"])
        title = t["scale"].format(percent=s.percent)
        parts = [f"## {title}"]
        if s.far_apart:
            parts.append(t["far_apart"])
        # only the UnLimbited one has a page that makes the files, in a few sizes
        fits = design != "phoenix" or SIZING_RANGE[0] <= s.percent <= SIZING_RANGE[1]
        steps = t["print_it"][design].format(percent=s.percent) if fits else t["out_of_range"]
        inside = DESIGNS[design].inside_mm * s.percent / 100
        if good:
            low, high = (scale_for(DESIGNS[design], v, m["length"]).percent for v in (palm_low, palm_high))
            parts.append(t["use_ruler"].format(low=low, high=high))
        parts += [steps, t["before"].format(inside=inside), t["check_wrist"], table]
        details.insert(0, t["why"].format(width=s.by_width, length=s.by_length))
        details.append(t["credit"][design])
    elif design in ARMS:
        arm = ARMS[design]
        hand = arm.hand_setting(m["length"])
        title = t["arm_title"].format(hand=hand)
        parts = [f"## {title}"]
        if abs(hand - m["length"]) > 1:
            parts.append(t["arm_limit"].format(low=arm.hand_mm[0], high=arm.hand_mm[1], length=m["length"]))
        if good:
            low, high = (arm.hand_setting(v) for v in likely_range(m["length"], "length"))
            parts.append(t["use_ruler_arm"].format(low=low, high=high))
        parts += [
            t["arm_steps"].format(hand=hand, forearm=t["arm_forearm"][ref]),
            t["arm_before"],
            table,
        ]
        details.append(t["credit"][design])
    elif width:
        title = t["scale"].format(percent=scaling_percent(m["palm"], width))
        parts = [f"## {title}"]
        if good:
            low, high = (scaling_percent(v, width) for v in (palm_low, palm_high))
            parts.append(t["use_ruler"].format(low=low, high=high))
        parts.append(table)
    else:
        title = f"{t['palm']}: {m['palm']:.0f} {t['mm']}"
        parts = [table, t["need_width"]]

    person = person_height(tall)
    off = off_from_height(m["length"], person) if person else None
    if tall and tall.strip() and not person:
        parts.append(t["height_unclear"])
    old = years_old(years)
    if good:
        parts += growth_text(design, m["palm"], old, t)
    if years and years.strip() and not old:
        parts.append(t["age_unclear"])
    if marks:
        parts.append(t["marked"])
    if r.too_close:
        parts.insert(0, t["too_close"])
    if r.palm_up:
        parts.insert(0, t["palm_up"])
    if off is not None and not r.problems:
        text = t["long_for_height"] if off > 0 else t["short_for_height"]
        parts.insert(0, text.format(percent=round(abs(off) * 100), usual=mm(HAND_PER_HEIGHT * person)))
    if not good and kept:
        parts.append(kept.strip())
    if good and len(photos) > 1:
        if too_different(photos):
            parts.insert(1, t["disagree"].format(percent=round(MAX_DIFFERENCE * 100)))
        rows = [t["one_photo"].format(i=i, length=mm(p["length"]), palm=mm(p["palm"])) for i, p in enumerate(photos, 1)]
        parts.append("\n".join([t["middle"].format(n=len(photos)), *(f"- {row}" for row in rows), "", t["new_hand"]]))

    if r.true_size is not None:
        details.insert(0, t["flat_help"])
    more = "".join(f"<p>{d}</p>" for d in details)
    parts += [f"*{t['note']}*", f"<details><summary>{t['more']}</summary>{more}</details>"]
    text = "\n\n".join(parts)

    flat_parts = true_size_parts(r.true_size, lang, is_open=bool(r.problems) or (design in ARMS and ref == "a4"))
    if not good:
        return shown, text, *flat_parts, *not_added
    # no page to pass on when the photos don't agree, or the size doesn't fit the person
    trusted = not too_different(photos) and off is None
    page_file = make_sheet(shown, title, design, m, len(photos), lang, age=old) if trusted else no_sheet
    tool = {"length": m["length"], "palm": m["palm"], "photos": len(photos), "distance": r.distance_mm,
            "ref": "A4 paper" if ref == "a4" else "card", "marked": bool(marks), "design": design, "width": width, "trusted": trusted, "years": old}
    return shown, text, *flat_parts, page_file, another_button(lang, photos), photos, False, tool


def set_language(lang):
    t = TEXTS[lang]
    return (
        t["intro"],
        gr.update(label=t["photo"], placeholder=t["upload"]),
        gr.update(label=t["what_ref"], choices=ref_choices(lang)),
        gr.update(label=t["what_design"], choices=design_choices(lang)),
        gr.update(label=t["design"]),
        gr.update(label=t["height"], info=t["height_why"]),
        gr.update(label=t["age"], info=t["age_why"]),
        t["tips"],
        # clear the old result, its text is in the other language
        gr.update(label=t["result"], value=None),
        "",
        gr.update(label=t["download"], value=None, visible=False),
        gr.update(label=t["measure_box"], visible=False),
        None,
        [],
        "",
        gr.update(value=t["undo"]),
        t["measure_help"],
        gr.update(label=t["sheet"], value=None, visible=False),
        another_button(lang, []),
        [],
        False,
        gr.update(label=t["mark_box"], visible=False),
        None,
        [],
        "",
        gr.update(value=t["mark_go"], interactive=False),
        gr.update(value=t["undo"]),
        t["mark_help"],
        gr.update(label=t["compare_box"], visible=False),
        None,
        gr.update(label=t["compare_length"], value=""),
        gr.update(label=t["compare_palm"], value=""),
        "",
        gr.update(label=t["compare_line"], value="", visible=False),
        t["compare_help"],
        gr.update(label=t["compare_age"], choices=age_choices(lang), value=None),
        t["compare_go"],
        gr.update(label=t["wrist_box"]),
        t["wrist_help"],
        *(v for way in WAYS for v in (
            f"**{t['wrist_ways'][way]}**", gr.update(label=t["wrist_photo"], placeholder=t["upload"], value=None, visible=True),
            gr.update(value=None, visible=False), [], None, "", gr.update(value=t["undo"], visible=False), gr.update(value=t["wrist_again"], visible=False))),
        "",
        gr.update(label=t["compare_line"], value="", visible=False),
        gr.update(label=t["after_box"]),
        t["after_help"],
        gr.update(label=t["after_ask"], choices=after_choices(lang), value=[]),
        t["after_go"],
        "",
        gr.update(label=t["after_message"], value="", visible=False),
        t["after_note"],
        follow_up_page(lang),
        gr.update(label=t["train_box"]),
        t["train_help"],
        training(lang),
        training_page(lang),
        gr.update(label=t["palm_box"]),
        t["palm_help"],
        palm_page(lang),
        gr.update(label=t["which_box"]),
        t["which_help"],
        *(gr.update(label=t["which_ask"][key][0], choices=which_choices(key, lang), value=None) for key in WHICH),
        t["which_go"],
        "",
        gr.update(label=t["arm_box"]),
        t["arm_help"],
        gr.update(label=t["arm_side"][0], choices=arm_sides(lang), value=None),
        *(gr.update(label=label, info=info, value="") for label, info in (*t["arm_fields"].values(), t["arm_height"])),
        t["arm_go"],
        "",
        gr.update(value=None, visible=False, label=t["arm_sheet"]),
        gr.update(label=t["arm_ask_box"]),
        arm_questions(lang),
        gr.update(label=t["arm_tips_box"]),
        arm_tips(lang),
        gr.update(label=t["arm_open_box"]),
        t["arm_open"],
        gr.update(label=t["length_box"]),
        t["length_help"],
        *(gr.update(label=label, info=info or None, value="") for label, info in t["length_fields"].values()),
        t["length_go"],
        "",
        gr.update(label=t["clinic_box"]),
        t["clinic_help"],
        gr.update(label=t["clinic_age"], value=""),
        *(gr.update(label=t["clinic_ask"][key][0], choices=clinic_choices(key, lang), value=[] if key in ("now", "want", "visit") else None) for key in CLINIC),
        t["clinic_go"],
        "",
        gr.update(value=None, visible=False, label=t["clinic_file"]),
        t["clinic_note"],
        gr.update(label=t["people_box"]),
        t["people_help"],
        gr.update(label=t["people_list"]),  # keep what was pasted
        t["people_go"],
        "",
        gr.update(value=None, visible=False, label=t["people_file"]),
        t["people_note"],
        gr.update(label=t["fit_box"], visible=False),
        t["fit_help"],
        gr.update(label=t["fit_size"]),
        None,
        [],
        "",
        gr.update(value=t["undo"]),
        t["fit_note"],
        gr.update(label=t["fit_snap"], info=t["fit_snap_info"]),
        gr.update(value=None, visible=False, label=t["fit_sheet"]),
    )


def visitor_language(request: gr.Request):
    # start in Arabic when the browser is set to Arabic
    wanted = (request.headers.get("accept-language") or "").lower() if request else ""
    return "ar" if wanted.startswith("ar") else "en"


en = TEXTS["en"]

# look every 5 minutes and delete what's older than 55, so a photo never stays more than an hour
UPLOAD = f"<script>{Path(__file__).with_name('upload.js').read_text(encoding='utf-8')}</script>"
with gr.Blocks(title="Prosthetic Hand Sizing", css=CSS, head=UPLOAD, delete_cache=(300, 3300)) as demo:
    lang = gr.Radio(LANGUAGES, value="en", label="Language / اللغة")
    intro = gr.Markdown(en["intro"])
    with gr.Accordion(en["which_box"], open=False, elem_id="which") as which_box:
        which_help = gr.Markdown(en["which_help"])
        questions = [gr.Radio(which_choices(key, "en"), label=en["which_ask"][key][0], elem_classes="long-choices") for key in WHICH]
        which_go = gr.Button(en["which_go"], variant="secondary")
        which_text = gr.Markdown()
    with gr.Accordion(en["arm_box"], open=False, elem_id="arm") as arm_box:
        arm_help = gr.Markdown(en["arm_help"])
        arm_side = gr.Radio(arm_sides("en"), label=en["arm_side"][0])
        arm_numbers = [gr.Textbox(label=label, info=info, max_lines=1) for label, info in (*en["arm_fields"].values(), en["arm_height"])]
        arm_go = gr.Button(en["arm_go"], variant="secondary")
        arm_text = gr.Markdown()
        arm_sheet = gr.DownloadButton(en["arm_sheet"], visible=False)
        with gr.Accordion(en["arm_ask_box"], open=False, elem_id="arm-ask") as arm_ask_box:
            arm_ask = gr.Markdown(arm_questions("en"))
        with gr.Accordion(en["arm_tips_box"], open=False, elem_id="arm-tips") as arm_tips_box:
            arm_tips_text = gr.Markdown(arm_tips("en"))
        with gr.Accordion(en["arm_open_box"], open=False, elem_id="arm-open") as arm_open_box:
            arm_open = gr.Markdown(en["arm_open"])
    with gr.Accordion(en["length_box"], open=False, elem_id="length") as length_box:
        length_help = gr.Markdown(en["length_help"])
        length_numbers = [gr.Textbox(label=label, info=info or None, max_lines=1) for label, info in en["length_fields"].values()]
        length_go = gr.Button(en["length_go"], variant="secondary")
        length_text = gr.Markdown()
    with gr.Accordion(en["clinic_box"], open=False, elem_id="clinic") as clinic_box:
        clinic_help = gr.Markdown(en["clinic_help"])
        clinic_age = gr.Textbox(label=en["clinic_age"], max_lines=1)
        clinic_answers = [
            (gr.CheckboxGroup if key in ("now", "want", "visit") else gr.Radio)(clinic_choices(key, "en"), label=en["clinic_ask"][key][0], elem_classes="long-choices")
            for key in CLINIC]
        clinic_go = gr.Button(en["clinic_go"], variant="secondary")
        clinic_text = gr.Markdown()
        clinic_file = gr.DownloadButton(en["clinic_file"], visible=False)
        clinic_note = gr.Markdown(en["clinic_note"])
    with gr.Row():
        with gr.Column():
            tips = gr.Markdown(en["tips"])
            photo = gr.Image(label=en["photo"], type="numpy", sources=["upload", "webcam"], placeholder=en["upload"],
                         webcam_options=CAMERA, elem_id="hand-photo", elem_classes="one-photo")
            ref = gr.Radio(ref_choices("en"), value="card", label=en["what_ref"])
            design = gr.Radio(design_choices("en"), value="phoenix", label=en["what_design"])
            design_width = gr.Number(label=en["design"], value=None, visible=False)
            tall = gr.Textbox(label=en["height"], info=en["height_why"], placeholder="140", max_lines=1, elem_classes="size")
            years = gr.Textbox(label=en["age"], info=en["age_why"], placeholder="7", max_lines=1, elem_classes="size")
            go = gr.Button(en["waiting"], variant="primary", interactive=False, elem_id="measure")
        with gr.Column():
            # no share button: it would post the photo on a public page
            out_img = gr.Image(label=en["result"], interactive=False, show_share_button=False, elem_id="result-picture")
            out_txt = gr.Markdown(elem_id="result-text")
            with gr.Accordion(en["mark_box"], open=False, visible=False) as mark_box:
                mark_help = gr.Markdown(en["mark_help"])
                marks = gr.State([])
                mark_board = gr.Image(show_label=False, interactive=False, format="jpeg", elem_classes="ruler",
                                      show_download_button=False, show_fullscreen_button=False, show_share_button=False)
                mark_hint = gr.Markdown()
                mark_undo = gr.Button(en["undo"], size="sm")
                mark_go = gr.Button(en["mark_go"], variant="secondary", interactive=False)
            with gr.Accordion(en["compare_box"], open=False, visible=False) as compare_box:
                compare_help = gr.Markdown(en["compare_help"])
                gr.Image(str(Path(__file__).with_name("ruler_guide.jpg")), show_label=False, interactive=False, height=300,
                         show_download_button=False, show_fullscreen_button=False, show_share_button=False)
                tool = gr.State(None)
                with gr.Row():
                    real_length = gr.Textbox(label=en["compare_length"], placeholder="175", max_lines=1, elem_classes="size")
                    real_palm = gr.Textbox(label=en["compare_palm"], placeholder="82", max_lines=1, elem_classes="size")
                age = gr.Radio(age_choices("en"), label=en["compare_age"])
                compare_go = gr.Button(en["compare_go"], variant="secondary")
                compared = gr.Markdown()
                line = gr.Textbox(label=en["compare_line"], visible=False, interactive=False, show_copy_button=True, lines=3, elem_classes="copy")
            sheet = gr.DownloadButton(en["sheet"], visible=False)
            another = gr.Button(en["another"], visible=False)
            photos = gr.State([])
            adding = gr.State(False)
            download = gr.DownloadButton(en["download"], visible=False)
            with gr.Accordion(en["measure_box"], open=False, visible=False) as box:
                box_help = gr.Markdown(en["measure_help"])
                points = gr.State([])
                board = gr.Image(show_label=False, interactive=False, format="jpeg", elem_classes="ruler",
                                 show_download_button=False, show_fullscreen_button=False, show_share_button=False)
                # under the photo, so it doesn't move while clicking
                distances = gr.Markdown()
                undo = gr.Button(en["undo"], size="sm")
            with gr.Accordion(en["fit_box"], open=False, visible=False, elem_id="fit") as fit_box:
                fit_help = gr.Markdown(en["fit_help"])
                fit_size = gr.Slider(*FIT_SIZES, value=100, step=STEP, label=en["fit_size"], elem_classes="size")
                limb = gr.State([])
                fit_board = gr.Image(show_label=False, interactive=False, format="jpeg", elem_classes="ruler",
                                     show_download_button=True, show_fullscreen_button=False, show_share_button=False)
                fit_text = gr.Markdown()
                fit_sheet = gr.DownloadButton(en["fit_sheet"], visible=False)
                healthy, beside = gr.State(None), gr.State(None)
                fit_undo = gr.Button(en["undo"], size="sm")
                fit_snap = gr.Checkbox(True, label=en["fit_snap"], info=en["fit_snap_info"])
                fit_note = gr.Markdown(en["fit_note"])

    with gr.Accordion(en["palm_box"], open=False, elem_id="palm") as palm_box:
        palm_help = gr.Markdown(en["palm_help"])
        gr.Image(str(Path(__file__).with_name("palm_guide.jpg")), show_label=False, interactive=False, height=300,
                 show_download_button=False, show_fullscreen_button=False, show_share_button=False)
        palm_file = gr.DownloadButton(en["palm_download"], interactive=False)

    with gr.Accordion(en["wrist_box"], open=False, elem_id="wrist") as wrist_box:
        wrist_help = gr.Markdown(en["wrist_help"])
        gr.Image(str(Path(__file__).with_name("wrist_guide.jpg")), show_label=False, interactive=False, height=300,
                 show_download_button=False, show_fullscreen_button=False, show_share_button=False)
        sides = []
        with gr.Row():
            for way in WAYS:
                with gr.Column():
                    sides.append([
                        gr.Markdown(f"**{en['wrist_ways'][way]}**"),
                        gr.Image(label=en["wrist_photo"], type="numpy", sources=["upload", "webcam"], placeholder=en["upload"],
                                 webcam_options=CAMERA, elem_id=f"wrist-{way}", elem_classes="one-photo"),
                        gr.Image(show_label=False, interactive=False, visible=False, format="jpeg", elem_classes="ruler",
                                 show_download_button=False, show_fullscreen_button=False, show_share_button=False),
                        gr.State([]),
                        gr.State(None),
                        gr.Markdown(),
                        gr.Button(en["undo"], size="sm", visible=False),
                        gr.Button(en["wrist_again"], size="sm", visible=False),
                    ])
        wrist_text = gr.Markdown()
        wrist_line = gr.Textbox(label=en["compare_line"], visible=False, interactive=False, show_copy_button=True, lines=3, elem_classes="copy")

    with gr.Accordion(en["after_box"], open=False, elem_id="after") as after_box:
        after_help = gr.Markdown(en["after_help"])
        found = gr.CheckboxGroup(after_choices("en"), label=en["after_ask"], elem_id="after-list")
        after_go = gr.Button(en["after_go"], variant="secondary")
        after_text = gr.Markdown()
        after_line = gr.Textbox(label=en["after_message"], visible=False, interactive=False, show_copy_button=True, lines=6, max_lines=20, elem_classes="copy")
        after_note = gr.Markdown(en["after_note"])
        after_page = gr.DownloadButton(en["after_page"], interactive=False)
    with gr.Accordion(en["train_box"], open=False, elem_id="train") as train_box:
        train_help = gr.Markdown(en["train_help"])
        train_text = gr.Markdown(training("en"))
        train_page = gr.DownloadButton(en["train_page"], interactive=False)
    with gr.Accordion(en["people_box"], open=False, elem_id="people") as people_box:
        people_help = gr.Markdown(en["people_help"])
        people_list = gr.Textbox(label=en["people_list"], placeholder="A1, 7, 62, 140\nA2, 34, 8.1, 18", lines=6, max_lines=15, elem_classes="copy")
        people_go = gr.Button(en["people_go"], variant="secondary")
        people_text = gr.Markdown()
        people_file = gr.DownloadButton(en["people_file"], visible=False)
        people_note = gr.Markdown(en["people_note"])

    more_photos = [sheet, another, photos, adding]
    # every click counts, and one at a time, or quick clicks overwrite each other
    clicks = {"api_name": False, "show_progress": "hidden", "trigger_mode": "multiple", "concurrency_limit": 1}
    marking = [mark_box, mark_board, marks, mark_hint, mark_go]
    comparing = [compare_box, tool, real_length, real_palm, compared, line]
    asked = [photo, ref, design, design_width, lang, photos, adding, tall, years]
    result = [out_img, out_txt, download, box, board, points, distances, *more_photos, *marking, *comparing]
    fit_start = {"fn": start_palm, "inputs": [download, tool, design, lang, healthy],
                 "outputs": [fit_box, fit_board, limb, fit_text, fit_size, healthy, beside, fit_sheet],
                 "api_name": False, "show_progress": "hidden"}
    for done in (go.click(measure, asked, result, api_name="run"), mark_go.click(measure_marked, [*asked, marks], result, api_name=False)):
        done.then(None, js=SHOW_RESULT)
        done.then(**fit_start)
    fitting = [download, limb, fit_size, lang, beside]
    fitted = [fit_board, limb, fit_text, fit_sheet]
    fit_board.select(add_limb_point, [*fitting, fit_snap], fitted, **clicks, concurrency_id="fit")
    fit_undo.click(undo_limb_point, fitting, fitted, **clicks, concurrency_id="fit")
    # only the last place of the slider matters
    fit_size.input(resize_palm, fitting, [fit_board, fit_text], api_name=False, show_progress="hidden", trigger_mode="always_last")
    mark_board.select(add_mark, [photo, marks, lang], marking, **clicks, concurrency_id="marks")
    mark_undo.click(undo_mark, [photo, marks, lang], marking, **clicks, concurrency_id="marks")
    # the marks belong to the old photo
    photo.change(lambda: (gr.update(visible=False), []), None, [mark_box, marks], api_name=False, show_progress="hidden")
    compare_go.click(compare, [tool, real_length, real_palm, age, lang, out_img], [compared, line, sheet], api_name=False).then(
        healthy_by_ruler, [tool, real_palm, healthy], healthy, api_name=False, show_progress="hidden")
    another.click(add_photo, lang, [photo, adding, another], api_name=False)
    drawing = [board, points, distances]
    board.select(add_point, [download, points, lang], drawing, **clicks, concurrency_id="points")
    undo.click(undo_point, [download, points, lang], drawing, **clicks, concurrency_id="points")
    angles = [side[4] for side in sides]
    for _, side_photo, *parts, back, again in sides:
        side_board, side_points = parts[:2]
        out = [side_photo, *parts, back, again]
        answer = {"fn": wrist_answer, "inputs": [*angles, lang], "outputs": [wrist_text, wrist_line], "api_name": False, "show_progress": "hidden"}
        # the photo stays in its box, hidden, and the one to click on takes its place
        side_photo.input(lambda photo, lang: wrist_parts(photo, [], lang), [side_photo, lang], out, api_name=False, show_progress="hidden").then(**answer)
        side_board.select(add_wrist_point, [side_photo, side_points, lang], out, **clicks, concurrency_id="wrist").then(**answer)
        back.click(undo_wrist_point, [side_photo, side_points, lang], out, **clicks, concurrency_id="wrist").then(**answer)
        again.click(lambda lang: wrist_parts(None, [], lang), lang, out, api_name=False, show_progress="hidden").then(**answer)
    design.change(lambda d: gr.update(visible=d == "other"), design, design_width, api_name=False)
    page = [intro, photo, ref, design, design_width, tall, years, tips, out_img, out_txt, download, box, board, points, distances]
    page += [undo, box_help, *more_photos, *marking, mark_undo, mark_help, *comparing, compare_help, age, compare_go]
    page += [wrist_box, wrist_help, *(part for side in sides for part in side), wrist_text, wrist_line]
    page += [after_box, after_help, found, after_go, after_text, after_line, after_note, after_page, train_box, train_help, train_text, train_page]
    page += [palm_box, palm_help, palm_file, which_box, which_help, *questions, which_go, which_text]
    page += [arm_box, arm_help, arm_side, *arm_numbers, arm_go, arm_text, arm_sheet, arm_ask_box, arm_ask, arm_tips_box, arm_tips_text, arm_open_box, arm_open]
    page += [length_box, length_help, *length_numbers, length_go, length_text]
    page += [clinic_box, clinic_help, clinic_age, *clinic_answers, clinic_go, clinic_text, clinic_file, clinic_note]
    page += [people_box, people_help, people_list, people_go, people_text, people_file, people_note]
    page += [fit_box, fit_help, fit_size, fit_board, limb, fit_text, fit_undo, fit_note, fit_snap, fit_sheet]
    which_go.click(show_design, [*questions, design, lang], [which_text, design], api_name=False).then(
        lambda age, arm: gr.update(open=True) if which_design(age, arm, None, None)[0] == "above" else gr.skip(),
        questions[:2], arm_box, api_name=False, show_progress="hidden")
    arm_go.click(check_arm, [arm_side, *arm_numbers, lang], [arm_text, arm_sheet], api_name=False)
    length_go.click(check_length, [*length_numbers, lang], length_text, api_name=False)
    clinic_go.click(make_clinic_page, [tool, clinic_age, *clinic_answers, *arm_numbers[:-1], lang], [clinic_text, clinic_file], api_name=False)
    people_go.click(size_people, [people_list, lang], [people_text, people_file], api_name=False)
    palm_box.expand(palm_page, lang, palm_file, api_name=False, show_progress="hidden")
    after_go.click(check_after, [found, lang], [after_text, after_line], api_name=False)
    after_box.expand(follow_up_page, lang, after_page, api_name=False, show_progress="hidden")
    train_box.expand(training_page, lang, train_page, api_name=False, show_progress="hidden")
    lang.change(set_language, lang, page, js=SET_DIRECTION, api_name=False)
    photo.upload(show_iphone_photo, photo, photo, preprocess=False, api_name=False, show_progress="hidden")
    photo.change(None, [photo, lang], go, js=PHOTO_CHANGED, api_name=False)
    lang.change(None, [lang, go], go, js=LANGUAGE_CHANGED, api_name=False)
    demo.load(visitor_language, None, lang, api_name=False)

if __name__ == "__main__":
    demo.launch()
