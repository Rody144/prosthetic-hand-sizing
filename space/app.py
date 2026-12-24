# web demo: upload a photo of a hand next to a card, get the measurements
# run locally:  python space/app.py

import json
import tempfile
from pathlib import Path

import cv2
import gradio as gr
import numpy as np

from hand_sizing.a4 import REFERENCES
from hand_sizing.designs import ARMS, DESIGNS, scale_for
from hand_sizing.pipeline import MeasureError, flatten_photo, measure_photo
from hand_sizing.truesize import PX_PER_MM, measure_points, save_true_size
from texts import SIZING_RANGE, TEXTS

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

SHOWN_PX_PER_MM = PX_PER_MM / 2  # the photo to click on, half the size of the download
MOST_POINTS = 20

LANGUAGES = [("English", "en"), ("العربية", "ar")]

# Arabic reads right to left, so flip the whole page
SET_DIRECTION = "(lang) => { document.querySelector('.gradio-container').dir = lang === 'ar' ? 'rtl' : 'ltr'; return lang; }"
# The button waits for the photo: pressing it during the upload only shows a short warning, easy to miss.
# Both of these run in the browser, there's no need to send the photo for it.
BUTTON_TEXTS = json.dumps({code: [TEXTS[code]["waiting"], TEXTS[code]["measure"]] for _, code in LANGUAGES})
PHOTO_CHANGED = f"(photo, lang) => ({{ __type__: 'update', interactive: !!photo, value: {BUTTON_TEXTS}[lang][photo ? 1 : 0] }})"
# doesn't look at the photo, because it may still be uploading
LANGUAGE_CHANGED = f"(lang, old) => {{ const t = {BUTTON_TEXTS}; return t[lang][Object.values(t).some(x => x[1] === old) ? 1 : 0]; }}"
CSS = """
[dir=rtl] .prose, [dir=rtl] .prose *, [dir=rtl] label, [dir=rtl] .block { direction: rtl; text-align: right; }
[dir=rtl] label { gap: 0.5rem; }
bdi { white-space: nowrap; }
.ruler img { cursor: crosshair; }
"""


def ref_choices(lang):
    return [(TEXTS[lang]["card"], "card"), (TEXTS[lang]["a4"], "a4")]


def design_choices(lang):
    t = TEXTS[lang]
    return [(t["designs"][d], d) for d in [*DESIGNS, *ARMS]] + [(t["other_design"], "other")]


def true_size_parts(picture, lang, is_open=False):
    # the download, the box to measure in, its photo, no points yet, the first hint
    if picture is None:
        return gr.update(value=None, visible=False), gr.update(visible=False), None, [], ""
    small = cv2.resize(picture, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA)
    shown = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
    return true_size_file(picture), gr.update(visible=True, open=is_open), shown, [], TEXTS[lang]["first_point"]


def true_size_file(picture):
    # in gradio's own folder, so it gets deleted with the uploaded photos
    folder = Path(download.GRADIO_CACHE)
    folder.mkdir(parents=True, exist_ok=True)
    path = Path(tempfile.mkdtemp(dir=folder)) / "hand_true_size.jpg"
    save_true_size(path, picture)
    return gr.update(value=str(path), visible=True)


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
    if len(points) < MOST_POINTS:
        points = points + [[v / SHOWN_PX_PER_MM for v in click.index]]
    return show_points(path, points, lang)


def undo_point(path, points, lang):
    return show_points(path, points[:-1], lang)


def run(photo, ref, design="phoenix", design_width=None, lang="en"):
    t = TEXTS[lang]
    if photo is None:
        return None, t["no_photo"], *true_size_parts(None, lang)

    # gradio gives RGB, opencv works in BGR
    image = cv2.cvtColor(np.asarray(photo), cv2.COLOR_RGB2BGR)
    width = design_width if design == "other" and design_width and design_width > 0 else None

    try:
        r = measure_photo(image, REFERENCES[ref], width)
    except MeasureError as e:
        text = t["errors"].get(str(e), str(e))
        # the hand that needs the device may not look like a whole hand, but its photo is still useful
        flat = flatten_photo(image, REFERENCES[ref]) if str(e) == "no hand found" else None
        if flat is None:
            return None, text, *true_size_parts(None, lang)
        return None, f"{text}\n\n{t['only_flat']}\n\n{t['flat_help']}", *true_size_parts(flat, lang, is_open=True)

    # keep "85.7 mm" in one piece inside right-to-left text
    mm = lambda v: f"<bdi>{v:.1f} {t['mm']}</bdi>"
    table = "\n".join([
        "| | |",
        "|---|---|",
        f"| {t['length']} | **{mm(r.hand_length_mm)}** |",
        f"| {t['palm']} | **{mm(r.palm_width_mm)}** |",
    ])
    details = [
        f"{t['hand']}: {t[r.handedness]}",
        f"{t['knuckles']}: {mm(r.knuckle_width_mm)}",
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
        s = scale_for(DESIGNS[design], r.palm_width_mm, r.hand_length_mm)
        parts = ["## " + t["scale"].format(percent=s.percent)]
        if s.far_apart:
            parts.append(t["far_apart"])
        # only the UnLimbited one has a page that makes the files, in a few sizes
        fits = design != "phoenix" or SIZING_RANGE[0] <= s.percent <= SIZING_RANGE[1]
        steps = t["print_it"][design].format(percent=s.percent) if fits else t["out_of_range"]
        inside = DESIGNS[design].inside_mm * s.percent / 100
        parts += [steps, t["before"].format(inside=inside), table]
        details.insert(0, t["why"].format(width=s.by_width, length=s.by_length))
        details.append(t["credit"][design])
    elif design in ARMS:
        arm = ARMS[design]
        hand = arm.hand_setting(r.hand_length_mm)
        parts = ["## " + t["arm_title"].format(hand=hand)]
        if abs(hand - r.hand_length_mm) > 1:
            parts.append(t["arm_limit"].format(low=arm.hand_mm[0], high=arm.hand_mm[1], length=r.hand_length_mm))
        parts += [
            t["arm_steps"].format(hand=hand, forearm=t["arm_forearm"][ref]),
            t["arm_before"],
            table,
        ]
        details.append(t["credit"][design])
    elif width:
        parts = ["## " + t["scale"].format(percent=r.scale_percent), table]
    else:
        parts = [table, t["need_width"]]

    if r.true_size is not None:
        details.insert(0, t["flat_help"])
    more = "".join(f"<p>{d}</p>" for d in details)
    parts += [f"*{t['note']}*", f"<details><summary>{t['more']}</summary>{more}</details>"]
    text = "\n\n".join(parts)

    return cv2.cvtColor(r.annotated, cv2.COLOR_BGR2RGB), text, *true_size_parts(r.true_size, lang, is_open=bool(r.problems) or (design in ARMS and ref == "a4"))


def set_language(lang):
    t = TEXTS[lang]
    return (
        t["intro"],
        gr.update(label=t["photo"], placeholder=t["upload"]),
        gr.update(label=t["what_ref"], choices=ref_choices(lang)),
        gr.update(label=t["what_design"], choices=design_choices(lang)),
        gr.update(label=t["design"]),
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
    )


def visitor_language(request: gr.Request):
    # start in Arabic when the browser is set to Arabic
    wanted = (request.headers.get("accept-language") or "").lower() if request else ""
    return "ar" if wanted.startswith("ar") else "en"


en = TEXTS["en"]

# delete uploaded photos every hour (they're only needed for the measurement)
with gr.Blocks(title="Prosthetic Hand Sizing", css=CSS, delete_cache=(3600, 3600)) as demo:
    lang = gr.Radio(LANGUAGES, value="en", label="Language / اللغة")
    intro = gr.Markdown(en["intro"])
    with gr.Row():
        with gr.Column():
            photo = gr.Image(label=en["photo"], type="numpy", sources=["upload", "webcam"], placeholder=en["upload"])
            ref = gr.Radio(ref_choices("en"), value="card", label=en["what_ref"])
            design = gr.Radio(design_choices("en"), value="phoenix", label=en["what_design"])
            design_width = gr.Number(label=en["design"], value=None, visible=False)
            go = gr.Button(en["waiting"], variant="primary", interactive=False)
            tips = gr.Markdown(en["tips"])
        with gr.Column():
            # no share button: it would post the photo on a public page
            out_img = gr.Image(label=en["result"], show_share_button=False)
            out_txt = gr.Markdown()
            download = gr.DownloadButton(en["download"], visible=False)
            with gr.Accordion(en["measure_box"], open=False, visible=False) as box:
                box_help = gr.Markdown(en["measure_help"])
                points = gr.State([])
                board = gr.Image(show_label=False, interactive=False, format="jpeg", elem_classes="ruler",
                                 show_download_button=False, show_fullscreen_button=False, show_share_button=False)
                # under the photo, so it doesn't move while clicking
                distances = gr.Markdown()
                undo = gr.Button(en["undo"], size="sm")

    go.click(run, [photo, ref, design, design_width, lang], [out_img, out_txt, download, box, board, points, distances])
    drawing = [board, points, distances]
    board.select(add_point, [download, points, lang], drawing, api_name=False, show_progress="hidden")
    undo.click(undo_point, [download, points, lang], drawing, api_name=False, show_progress="hidden")
    design.change(lambda d: gr.update(visible=d == "other"), design, design_width, api_name=False)
    page = [intro, photo, ref, design, design_width, tips, out_img, out_txt, download, box, board, points, distances]
    page += [undo, box_help]
    lang.change(set_language, lang, page, js=SET_DIRECTION, api_name=False)
    photo.change(None, [photo, lang], go, js=PHOTO_CHANGED, api_name=False)
    lang.change(None, [lang, go], go, js=LANGUAGE_CHANGED, api_name=False)
    demo.load(visitor_language, None, lang, api_name=False)

if __name__ == "__main__":
    demo.launch()
