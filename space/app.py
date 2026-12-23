# web demo: upload a photo of a hand next to a card, get the measurements
# run locally:  python space/app.py

import cv2
import gradio as gr
import numpy as np

from hand_sizing.a4 import REFERENCES
from hand_sizing.pipeline import MeasureError, measure_photo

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

REF_CHOICES = {
    "Bank / ID card (85.6 × 54 mm)": REFERENCES["card"],
    "A4 paper (297 × 210 mm)": REFERENCES["a4"],
}

TIPS = """
**For a good result**
- Hand flat on a plain table, fingers a little apart.
- The card next to the hand (not under it), all 4 corners visible.
- Photo from straight above, in good light.
- A plain card works better than one with a sticker or a photo on it.
"""

HELP = {
    "reference not found": "Couldn't find the card/paper. Make sure all 4 corners are visible and it isn't touching the photo's edge.",
    "no hand found": "Couldn't find a hand. Try a flat, open hand with all 5 fingers visible.",
}


def run(photo, ref_name, design_width):
    if photo is None:
        return None, "Upload a photo first."

    # gradio gives RGB, opencv works in BGR
    image = cv2.cvtColor(np.asarray(photo), cv2.COLOR_RGB2BGR)
    width = design_width if design_width and design_width > 0 else None

    try:
        r = measure_photo(image, REF_CHOICES[ref_name], width)
    except MeasureError as e:
        return None, HELP.get(str(e), str(e))

    rows = [
        f"| Hand | {r.handedness} |",
        f"| Hand length (wrist → middle fingertip) | **{r.hand_length_mm:.1f} mm** |",
        f"| Knuckle width (joint centres) | {r.knuckle_width_mm:.1f} mm |",
        f"| Palm width (skin to skin) | **{r.palm_width_mm:.1f} mm** |",
    ]
    if r.scale_percent is not None:
        rows.append(f"| Suggested print scale | **{r.scale_percent:.0f}%** |")
    warning = ""
    if r.problems:
        warning = f"### ⚠️ Don't use this result\nRetake the photo: {'; '.join(r.problems)}.\n\n"
    table = warning + "| | |\n|---|---|\n" + "\n".join(rows)
    if width is None:
        table += "\n\nEnter the design's 100% palm width to get a suggested print scale."
    table += "\n\n*Checked on 220 photos of 110 adult hands: palm width and hand length are each off by about 3% on average. Card reading was only checked on drawn cards. Not tested on children beyond one volunteer. It's a prototype, not a medical device.*"

    return cv2.cvtColor(r.annotated, cv2.COLOR_BGR2RGB), table


# delete uploaded photos every hour (they're only needed for the measurement)
with gr.Blocks(title="Prosthetic Hand Sizing", delete_cache=(3600, 3600)) as demo:
    gr.Markdown(
        "# Prosthetic Hand Sizing\n"
        "Measure a hand from **one phone photo** with a bank card or A4 sheet beside it, "
        "to help scale 3D-printed e-NABLE prosthetic hands. "
        "[Code on GitHub](https://github.com/Rody144/prosthetic-hand-sizing)\n\n"
        "Photos are only used for the measurement and are deleted automatically within an hour. Anything printed on the card is blurred in the result."
    )
    with gr.Row():
        with gr.Column():
            photo = gr.Image(label="Photo of the hand + card", type="numpy", sources=["upload", "webcam"])
            ref = gr.Radio(list(REF_CHOICES), value=list(REF_CHOICES)[0], label="What's next to the hand?")
            design = gr.Number(label="Design width at 100% scale, mm (optional)", value=None)
            go = gr.Button("Measure", variant="primary")
            gr.Markdown(TIPS)
        with gr.Column():
            out_img = gr.Image(label="Result")
            out_txt = gr.Markdown()
    go.click(run, [photo, ref, design], [out_img, out_txt])

if __name__ == "__main__":
    demo.launch()
