# web demo: upload a photo of a hand next to a card, get the measurements
# run locally:  python space/app.py

import cv2
import gradio as gr
import numpy as np

from hand_sizing.a4 import REFERENCES
from hand_sizing.pipeline import MeasureError, measure_photo
from texts import TEXTS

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


def run(photo, ref, design_width, lang="en"):
    t = TEXTS[lang]
    if photo is None:
        return None, t["no_photo"]

    # gradio gives RGB, opencv works in BGR
    image = cv2.cvtColor(np.asarray(photo), cv2.COLOR_RGB2BGR)
    width = design_width if design_width and design_width > 0 else None

    try:
        r = measure_photo(image, REFERENCES[ref], width)
    except MeasureError as e:
        return None, t["errors"].get(str(e), str(e))

    # keep "85.7 mm" in one piece inside right-to-left text
    mm = lambda v: f"<bdi>{v:.1f} {t['mm']}</bdi>"
    rows = [
        f"| {t['hand']} | {t[r.handedness]} |",
        f"| {t['length']} | **{mm(r.hand_length_mm)}** |",
        f"| {t['knuckles']} | {mm(r.knuckle_width_mm)} |",
        f"| {t['palm']} | **{mm(r.palm_width_mm)}** |",
    ]
    if r.scale_percent is not None:
        rows.append(f"| {t['scale']} | **{r.scale_percent:.0f}%** |")

    text = ""
    if r.problems:
        reasons = "\n".join(f"- {t['problems'].get(p, p)}" for p in r.problems)
        text = f"### ⚠️ {t['dont_use']}\n{t['retake']}\n{reasons}\n\n"
    text += "| | |\n|---|---|\n" + "\n".join(rows)
    if width is None:
        text += f"\n\n{t['need_width']}"
    text += f"\n\n*{t['note']}*"

    return cv2.cvtColor(r.annotated, cv2.COLOR_BGR2RGB), text


def set_language(lang):
    t = TEXTS[lang]
    return (
        t["intro"],
        gr.update(label=t["photo"], placeholder=t["upload"]),
        gr.update(label=t["what_ref"], choices=ref_choices(lang)),
        gr.update(label=t["design"]),
        gr.update(value=t["measure"]),
        t["tips"],
        # clear the old result, its text is in the other language
        gr.update(label=t["result"], value=None),
        "",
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
            design = gr.Number(label=en["design"], value=None)
            go = gr.Button(en["measure"], variant="primary")
            tips = gr.Markdown(en["tips"])
        with gr.Column():
            out_img = gr.Image(label=en["result"])
            out_txt = gr.Markdown()

    go.click(run, [photo, ref, design, lang], [out_img, out_txt])
    page = [intro, photo, ref, design, go, tips, out_img, out_txt]
    lang.change(set_language, lang, page, js=SET_DIRECTION, api_name=False)
    demo.load(visitor_language, None, lang, api_name=False)

if __name__ == "__main__":
    demo.launch()
