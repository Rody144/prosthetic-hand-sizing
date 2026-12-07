# Prosthetic Hand Sizing

[![tests](https://github.com/Rody144/prosthetic-hand-sizing/actions/workflows/tests.yml/badge.svg)](https://github.com/Rody144/prosthetic-hand-sizing/actions/workflows/tests.yml)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)
![License: MIT](https://img.shields.io/badge/license-MIT-green)
[![Try it online](https://img.shields.io/badge/%F0%9F%A4%97%20Try%20it-online-yellow)](https://huggingface.co/spaces/Rody144/prosthetic-hand-sizing)

Measure a child's hand from one phone photo and get the numbers needed to scale a 3D-printed e-NABLE prosthetic hand. No tape measure or clinic visit is needed, only a phone and a bank/ID card.

**Try it in your browser:** [huggingface.co/spaces/Rody144/prosthetic-hand-sizing](https://huggingface.co/spaces/Rody144/prosthetic-hand-sizing). Upload a photo of a hand next to a card and get the measurements. The web demo code is in `space/`.

![Example result](docs/images/example_1.jpg)

## Why I built this

I'm a physiotherapist and 3D designer. 3D-printed upper-limb devices like e-NABLE hands are scaled from the size of the child's sound hand. Getting those measurements usually means a family travels to a clinic, or someone measures by hand and sends the numbers. Both are slow, and that's hard for children in places like Gaza.

The idea: a parent takes one photo of the child's hand next to any standard card, and the team gets the hand length and width in millimetres, plus a suggested print scale.

## How it works

1. **Find the reference object.** A bank/ID card is 85.6 × 54 mm everywhere in the world (ISO ID-1), and A4 paper also works. The tool finds its four corners, whether the card is brighter, darker or more colourful than the table.
2. **Convert pixels to millimetres.** A homography maps the card's corners to their real size, so any point on the table can be measured in mm, even if the phone was a bit tilted.
3. **Find the hand.** MediaPipe Hands gives 21 landmarks (wrist, knuckles, finger joints, fingertips).
4. **Measure.**
   - Hand length: wrist to the tip of the middle finger.
   - Knuckle width: index knuckle to little-finger knuckle (joint centres).
   - Palm width (skin): a colour model is learned from the middle of the palm and from the table around the hand. The tool then walks outward along the knuckle line until the pixels stop looking like skin. It tries a few lines just below the knuckles and keeps the median.
5. **Suggest a print scale.** Palm width ÷ the width the design fits at 100%.
6. **Protect privacy.** Anything printed on the card (names, schools, numbers) is blurred in the output image automatically.

Output: an annotated image and a row in `results/measurements.csv`.

## Test on a real hand

The hand belongs to a 13-year-old volunteer (with parental consent). I compared the tool with a ruler. There are three photos, each with a different card position and camera angle.

| Photo | Hand length | Knuckle width (joint centres) | Palm width (skin edges) |
|---|---|---|---|
| 1 | 168.4 mm | 60.5 mm | 79.2 mm |
| 2 | 181.5 mm | 65.8 mm | 75.3 mm |
| 3 | 163.3 mm | 57.5 mm | 71.9 mm |
| **Ruler** | **165 mm** | – | **85 mm** |

What I learned:

- **Length is accurate.** Photos 1 and 3 average 165.9 mm against 165 mm with the ruler, a difference of under 1%.
- **Photo 2 shows why the reference matters.** The card I used has a printed sticker that doesn't reach its edges. In photo 2 the tool found the sticker instead of the card, so it thought the card was smaller and the hand came out ~10% too big. A plain bank card avoids this.
- **Width needed a second method.** MediaPipe gives the *centre* of each knuckle, about 25 mm narrower than the skin-to-skin width a ruler measures (roughly half a knuckle on each side). So I added the skin-edge measurement. It closes most of that gap: photos 1 and 3 average 75.6 mm against 85 mm, now about 11% short instead of 30%.
- **Why it's still short:** the skin colour at the hand's edge is close to this beige table, and from directly above the rounded side of the hand looks slightly narrower than a ruler pressed over the knuckles. A darker, plain background should help, and that's the next thing I'll test.

| Photo 1 | Photo 2 (sticker problem) | Photo 3 |
|---|---|---|
| ![](docs/images/example_1.jpg) | ![](docs/images/example_2.jpg) | ![](docs/images/example_3.jpg) |

## Try it

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows  (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
pip install -e .

python -m hand_sizing photo.jpg --ref card
python -m hand_sizing photo.jpg --ref a4 --design-width 70
```

- `--ref`: `card` (bank/ID card), `a4`, or a custom size like `148x210` (mm).
- `--design-width`: the knuckle width (mm) the prosthetic design fits at 100%. When given, the tool prints the suggested scale.

Run the tests with `pytest`.

## Taking a good photo

- Put the hand flat with the fingers a little apart, so all 5 fingers can be seen.
- Put the card next to the hand, not under it, with the whole card visible.
- Take the photo from straight above, in good light.
- A plain table works best. A plain bank card works better than a card with a sticker.

## Limitations

- One test subject so far. It needs more hands and ages before anyone relies on it.
- The hand has thickness, so it sits slightly above the table plane the card defines (a small error).
- The skin-edge width depends on contrast between skin and table; on a beige table it reads ~11% short (see above).
- The design width for 100% scale depends on the specific e-NABLE model.

## Next steps

- Re-test the skin-edge width on a dark plain background and more volunteers.
- Add wrist and forearm measurements for wrist-powered devices.
- Test on more volunteers and report the average error.
- A simple phone/web version so families can upload a photo directly.

## Author

**Raghad Kafafy**: Physical Therapist · Computer Vision · 3D Design

MIT License
