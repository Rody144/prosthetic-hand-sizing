# web demo: upload a photo of a hand next to a card, get the measurements
# run locally:  python space/app.py

import tempfile
from pathlib import Path

import cv2
import gradio as gr
import numpy as np

from hand_sizing.a4 import REFERENCES
from hand_sizing.designs import DESIGNS, scale_for
from hand_sizing.pipeline import MeasureError, flatten_photo, measure_photo
from hand_sizing.truesize import save_true_size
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

LANGUAGES = [("English", "en"), ("العربية", "ar")]

# Arabic reads right to left, so flip the whole page
SET_DIRECTION = "(lang) => { document.querySelector('.gradio-container').dir = lang === 'ar' ? 'rtl' : 'ltr'; return lang; }"
CSS = """
[dir=rtl] .prose, [dir=rtl] .prose *, [dir=rtl] label, [dir=rtl] .block { direction: rtl; text-align: right; }
[dir=rtl] label { gap: 0.5rem; }
bdi { white-space: nowrap; }
"""


def ref_choices(lang):
    return [(TEXTS[lang]["card"], "card"), (TEXTS[lang]["a4"], "a4")]


def design_choices(lang):
    t = TEXTS[lang]
    return [(t["designs"][d], d) for d in DESIGNS] + [(t["other_design"], "other")]


def true_size_file(picture):
    if picture is None:
        return gr.update(value=None, visible=False)
    # in gradio's own folder, so it gets deleted with the uploaded photos
    folder = Path(download.GRADIO_CACHE)
    folder.mkdir(parents=True, exist_ok=True)
    path = Path(tempfile.mkdtemp(dir=folder)) / "hand_true_size.jpg"
    save_true_size(path, picture)
    return gr.update(value=str(path), visible=True)


def run(photo, ref, design="phoenix", design_width=None, lang="en"):
    t = TEXTS[lang]
    if photo is None:
        return None, t["no_photo"], true_size_file(None)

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
            return None, text, true_size_file(None)
        small = cv2.resize(flat, None, fx=0.25, fy=0.25, interpolation=cv2.INTER_AREA)
        return cv2.cvtColor(small, cv2.COLOR_BGR2RGB), f"{text}\n\n{t['only_flat']}\n\n{t['flat_help']}", true_size_file(flat)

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
    elif width:
        parts = ["## " + t["scale"].format(percent=r.scale_percent), table]
    else:
        parts = [table, t["need_width"]]

    if r.true_size is not None:
        details.insert(0, t["flat_help"])
    more = "".join(f"<p>{d}</p>" for d in details)
    parts += [f"*{t['note']}*", f"<details><summary>{t['more']}</summary>{more}</details>"]
    text = "\n\n".join(parts)

    return cv2.cvtColor(r.annotated, cv2.COLOR_BGR2RGB), text, true_size_file(r.true_size)


def set_language(lang):
    t = TEXTS[lang]
    return (
        t["intro"],
        gr.update(label=t["photo"], placeholder=t["upload"]),
        gr.update(label=t["what_ref"], choices=ref_choices(lang)),
        gr.update(label=t["what_design"], choices=design_choices(lang)),
        gr.update(label=t["design"]),
        gr.update(value=t["measure"]),
        t["tips"],
        # clear the old result, its text is in the other language
        gr.update(label=t["result"], value=None),
        "",
        gr.update(label=t["download"], value=None, visible=False),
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
            go = gr.Button(en["measure"], variant="primary")
            tips = gr.Markdown(en["tips"])
        with gr.Column():
            out_img = gr.Image(label=en["result"])
            out_txt = gr.Markdown()
            download = gr.DownloadButton(en["download"], visible=False)

    go.click(run, [photo, ref, design, design_width, lang], [out_img, out_txt, download])
    design.change(lambda d: gr.update(visible=d == "other"), design, design_width, api_name=False)
    page = [intro, photo, ref, design, design_width, go, tips, out_img, out_txt, download]
    lang.change(set_language, lang, page, js=SET_DIRECTION, api_name=False)
    demo.load(visitor_language, None, lang, api_name=False)

if __name__ == "__main__":
    demo.launch()
