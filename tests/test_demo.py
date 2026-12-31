import sys
from pathlib import Path

import numpy as np
import pytest

pytest.importorskip("gradio")
sys.path.insert(0, str(Path(__file__).parents[1] / "space"))
import app  # noqa: E402
from app import middle, too_different  # noqa: E402
from sheet import PAGE, save_sheet  # noqa: E402


def make_photo(length, palm=82.0):
    return {"length": length, "knuckles": palm / 1.38, "palm": palm, "hand": "Right"}


def test_one_bad_photo_does_not_pull_the_middle():
    assert middle([make_photo(180), make_photo(182), make_photo(230)])["length"] == 182


def test_photos_that_disagree():
    assert not too_different([make_photo(180)])
    assert not too_different([make_photo(180), make_photo(186)])
    assert too_different([make_photo(180), make_photo(200)])
    assert not too_different([make_photo(180), make_photo(200), make_photo(182)])  # two against one
    assert too_different([make_photo(160), make_photo(180), make_photo(200)])


@pytest.mark.parametrize("rtl", [False, True])
def test_everything_fits_on_the_page(tmp_path, rtl, monkeypatch):
    import sheet
    from hand_sizing.designs import ARMS, DESIGNS
    from texts import SPACE, TEXTS

    t = TEXTS["ar" if rtl else "en"]
    pages = []
    make = sheet.Page
    monkeypatch.setattr(sheet, "Page", lambda rtl: pages.append(make(rtl)) or pages[-1])
    lines = [t["length"], t["palm"], t["sheet_photos"], t["sheet_design"], ARMS["unlimbited-arm"].url, t["sheet_forearm"], t["sheet_upper_arm"], t["sheet_side"], t["sheet_wrist"], f"{t['growth_sheet']} {t['growth_years']}"]
    for before in (t["arm_before"], t["before"].format(inside=66)):
        path = tmp_path / "result.pdf"
        save_sheet(path, np.zeros((1600, 1200, 3), np.uint8), t["arm_title"].format(hand=190), t["sheet_name"], lines, before, [t["note"], SPACE], rtl)
        assert path.read_bytes().startswith(b"%PDF")
        assert pages[-1].y < PAGE[1] - 40


def test_marking_a_card_that_was_not_found():
    # no hand in the photo, and a card with hardly any contrast
    picture = np.full((900, 1200, 3), 200, np.uint8)
    picture[300:570, 400:828] = 204
    first = app.measure(picture, "card")
    assert not first[2]["visible"] and first[11]["open"]
    corners = [[405, 296], [825, 304], [832, 566], [396, 573]]
    marked = app.measure_marked(picture, "card", "phoenix", None, "en", [], False, "", "", corners)
    assert marked[2]["visible"]  # now there is a photo at its real size
    assert marked[13] == corners


def test_marking_the_same_photo_again_does_not_count_it_twice(monkeypatch):
    seen = []
    monkeypatch.setattr(app, "run", lambda *a: seen.append(a[5:7]) or (None,) * 12)
    photo, corners = np.zeros((90, 120, 3), np.uint8), [[10, 10], [60, 10], [60, 40], [10, 40]]
    app.measure_marked(photo, "card", "phoenix", None, "en", ["one", "two"], False, "", "", corners)
    app.measure_marked(photo, "card", "phoenix", None, "en", ["one"], True, "", "", corners)  # it wasn't added
    assert seen == [(["one"], True), (["one"], True)]


def test_comparing_with_a_ruler():
    tool = {"length": 176.0, "palm": 84.0, "photos": 1, "distance": 503, "ref": "card", "marked": False, "design": "phoenix", "width": None, "trusted": True}
    text, line, _ = app.compare(tool, "160", "8,0", "child", "en")  # one in mm, one in cm
    assert "+10.0%" in text and "+5.0%" in text
    assert line["value"] == (
        "length: tool 176.0, ruler 160 mm (+10.0%); palm width: tool 84.0, ruler 80 mm (+5.0%); child; card; 1 photo; phone about 50 cm away"
    )
    assert app.compare(tool, "", "٨٠", None, "ar")[1]["visible"]  # one of them is enough


def test_ruler_numbers_that_cannot_be_a_hand():
    tool = {"length": 176.0, "palm": 84.0, "photos": 1, "distance": 503, "ref": "card", "marked": False, "design": "phoenix", "width": None, "trusted": True}
    for length, palm in ((None, None), ("1750", ""), ("175", "5000"), ("0", "0"), ("abc", "80"), ("nan", "")):
        text, line, _ = app.compare(tool, length, palm, None, "en")
        assert text == app.TEXTS["en"]["compare_check"] and not line["visible"]


def test_height_is_read_the_way_people_write_it():
    for text in ("140", " 140 cm", "1.40", "1,4 m", "١٤٠", "١٤٠ سم", "١٫٤ متر"):
        assert app.person_height(text) == pytest.approx(1400), text
    for text in ("", None, "abc", "12", "900", "nan"):
        assert app.person_height(text) is None


def test_the_ruler_decides_the_print_size():
    tool = {"length": 150.0, "palm": 72.0, "photos": 1, "distance": 503, "ref": "card", "marked": False, "design": "phoenix", "width": None, "trusted": True}
    assert "125%" in app.compare(tool, "", "80", None, "en")[0]  # 111% from the photo
    assert app.size_from_ruler(tool, {"length": 150, "palm": None}, app.TEXTS["en"]) is None
    assert "160 mm" in app.compare({**tool, "design": "unlimbited-arm"}, "160", "", None, "en")[0]
    assert "200%" in app.compare({**tool, "design": "other", "width": 40}, "", "80", None, "en")[0]


def test_the_page_gets_the_ruler_size(monkeypatch):
    pages = []
    monkeypatch.setattr(app, "save_sheet", lambda path, rgb, title, name, lines, before, small, rtl: pages.append((title, "\n".join(lines), before)))
    photo = np.zeros((90, 120, 3), np.uint8)
    tool = {"length": 150.0, "palm": 72.0, "photos": 3, "distance": 503, "ref": "card", "marked": False, "design": "phoenix", "width": None, "trusted": True}
    assert app.compare(tool, "", "80", None, "en", photo)[2]["visible"]
    title, lines, before = pages[-1]
    assert "125%" in title and "80 mm (measured with a ruler)" in lines and "150.0 mm" in lines
    assert "72.0" not in lines and "64 mm" in before  # 51 mm at 125%

    # the photo was wrong, so none of its numbers go on the page
    app.compare({**tool, "trusted": False}, "", "80", None, "en", photo)
    assert "150.0" not in pages[-1][1]
    # so far apart that one of them must be wrong
    text = app.compare(tool, "", "110", None, "en", photo)[0]
    assert app.TEXTS["en"]["ruler_far"] in text and app.TEXTS["en"]["ruler_far"] in pages[-1][1]
    # only the length: it can't give a print size, so the page stays as it was
    count = len(pages)
    app.compare(tool, "150", "", None, "en", photo)
    assert len(pages) == count


def test_only_the_photo_boxes_take_a_photo():
    images = [b for b in app.demo.blocks.values() if isinstance(b, app.gr.Image)]
    assert {b.elem_id for b in images if b.interactive is not False} == {"hand-photo", "wrist-down", "wrist-up"}


def test_the_camera_does_not_mirror_the_hand():
    camera = app.photo.webcam_options
    assert camera.mirror is False
    assert camera.constraints["video"]["facingMode"] == {"ideal": "environment"}


@pytest.mark.parametrize("lang", ["en", "ar"])
def test_a_photo_that_cannot_be_opened(tmp_path, lang):
    from gradio.data_classes import ImageData
    from texts import TEXTS

    path = tmp_path / "photo.heic"
    path.write_bytes(b"\0\0\0\x18ftypheic" + b"\0" * 100)
    # gradio makes the box again when its language changes
    box = type(app.photo)(**app.photo.constructor_args)
    picture = box.preprocess(ImageData(path=str(path), orig_name="photo.heic"))
    out = app.measure(picture, "card", lang=lang)
    assert out[0] is None and out[1] == TEXTS[lang]["cant_open"]


def test_an_iphone_photo(tmp_path):
    from gradio.data_classes import ImageData
    from PIL import Image

    # half red, half blue, with the turn that phones write in the file
    picture = Image.new("RGB", (3000, 1500), "red")
    picture.paste("blue", (1500, 0, 3000, 1500))
    turn = Image.Exif()
    turn[0x0112] = 6
    heic, jpg = tmp_path / "photo.heic", tmp_path / "photo.jpg"
    picture.save(heic, exif=turn.tobytes())  # as bytes, or the turn is lost
    picture.save(jpg, exif=turn)

    read = app.photo.preprocess(ImageData(path=str(heic), orig_name="photo.heic"))
    same = app.photo.preprocess(ImageData(path=str(jpg), orig_name="photo.jpg"))
    assert read.shape == same.shape and abs(read.astype(int) - same).mean() < 5

    shown = Image.open(app.show_iphone_photo({"path": str(heic)}))
    assert shown.format == "JPEG" and shown.size == (1000, 2000)
    # other photos stay as they are
    assert not isinstance(app.show_iphone_photo({"path": str(jpg)}), str)


def test_a_big_photo_gets_smaller(tmp_path):
    from gradio.data_classes import ImageData
    from PIL import Image

    for size, shape in [((6000, 4500), (1500, 2000, 3)), ((800, 600), (600, 800, 3))]:
        path = tmp_path / "photo.jpg"
        Image.new("RGB", size, "gray").save(path)
        assert app.photo.preprocess(ImageData(path=str(path), orig_name="photo.jpg")).shape == shape


def test_age_is_read_the_way_people_write_it():
    for text, age in (("7", 7), (" 7.5 ", 7.5), ("7 years", 7), ("٧", 7), ("٧ سنوات", 7), ("٧٫٥", 7.5)):
        assert app.years_old(text) == age, text
    for text in ("", None, "abc", "0", "-3", "900", "nan"):
        assert app.years_old(text) is None


@pytest.mark.parametrize("lang", ["en", "ar"])
def test_growth_plan(lang):
    t = app.TEXTS[lang]
    text = "\n".join(app.growth_text("phoenix", 65, 7, t))
    assert text.count("%**") == 4 and "**100%**" in text and "**115%**" in text
    assert app.growth_text("phoenix", 65, 2, t) == [t["too_young"]]
    assert app.growth_text("phoenix", 75, 13, t) == [t["growth_teen"]]
    assert app.growth_text("phoenix", 80, 30, t) == [] == app.growth_text("phoenix", 65, None, t)
    assert app.growth_text("unlimbited-arm", 65, 7, t) == []


def test_the_growth_plan_follows_the_ruler(monkeypatch):
    pages = []
    monkeypatch.setattr(app, "save_sheet", lambda path, rgb, title, name, lines, before, small, rtl: pages.append("\n".join(lines)))
    tool = {"length": 150.0, "palm": 60.0, "photos": 1, "distance": 503, "ref": "card", "marked": False, "design": "phoenix", "width": None, "trusted": True, "years": 7.0}
    text = app.compare(tool, "", "65", "child", "en", np.zeros((90, 120, 3), np.uint8))[0]
    assert "**100%**" in text and "**115%**" in text
    assert "115%" in pages[-1]


@pytest.mark.parametrize("lang", ["en", "ar"])
def test_wrist_from_two_side_photos(lang):
    from types import SimpleNamespace

    t = app.TEXTS[lang]
    photo = np.zeros((1500, 2000, 3), np.uint8)  # shown at half its size
    points = []
    for click in ((100, 300), (500, 300), (600, 400), (700, 700)):  # the last one is extra
        _, board, points, angle, hint, *_ = app.wrist_parts(photo, points, lang)
        _, board, points, angle, hint, *_ = app.add_wrist_point(photo, points, lang, SimpleNamespace(index=click))
    assert len(points) == 3 and angle == pytest.approx(45) and "45" in hint
    assert board["value"].shape == (750, 1000, 3) and not photo.any()  # it draws on a copy
    assert app.undo_wrist_point(photo, points, lang)[3] is None
    assert app.add_wrist_point(photo, [], lang, SimpleNamespace(index=[None, None]))[2] == []  # the photo was still loading
    assert app.wrist_parts(photo, [[0, 0], [900, 0], [901, 0]], lang)[4] == t["wrist_bad"]
    assert app.wrist_parts(app.UNREADABLE, [], lang)[4] == t["cant_open"]

    assert app.wrist_answer(None, None, lang)[0] == ""
    assert app.wrist_answer(50.0, None, lang)[0] == t["wrist_other"]
    for angles, answer in (((50.0, 45.0), "yes"), ((50.0, 31.0), "unsure"), ((8.0, 50.0), "no")):
        text, line = app.wrist_answer(*angles, lang)
        assert t["wrist_result"][answer] in text and f"{angles[0]:.0f} degrees towards the palm" in line["value"]


@pytest.mark.parametrize("lang", ["en", "ar"])
def test_changing_the_language_updates_every_part(lang):
    change = next(f for f in app.demo.fns.values() if f.fn is app.set_language)
    assert len(app.set_language(lang)) == len(change.outputs)


@pytest.mark.parametrize("lang", ["en", "ar"])
def test_what_to_do_after_the_hand_arrives(lang):
    t = app.TEXTS[lang]
    assert app.check_after([], lang)[0] == t["after_fine"]
    text, message = app.check_after(["tight", "skin"], lang)
    # take it off first, whatever was ticked first
    assert text.index(t["after_stop"]) < text.index(t["after_problems"]["skin"][1]) < text.index(t["after_fix"]) < text.index(t["after_problems"]["tight"][1])
    assert t["after_problems"]["tight"][0] in message["value"]
    assert message["value"].count(app.TEXTS["en"]["after_hello"]) == 1
    text, _ = app.check_after(["loose"], lang)
    assert t["after_stop"] not in text
    assert list(app.TEXTS["en"]["after_problems"]) == list(t["after_problems"])


@pytest.mark.parametrize("lang", ["en", "ar"])
def test_the_follow_up_page_fits(tmp_path, lang, monkeypatch):
    import sheet
    from PIL import ImageFont

    pages = []
    make = sheet.Page
    monkeypatch.setattr(sheet, "Page", lambda rtl: pages.append(make(rtl)) or pages[-1])
    t = app.TEXTS[lang]
    sheet.save_follow_up(tmp_path / "page.pdf", t["follow_up"], [t["note"], app.SPACE], lang == "ar")
    assert (tmp_path / "page.pdf").read_bytes().startswith(b"%PDF")
    assert pages[-1].y < PAGE[1] - 40
    # the text doesn't reach the boxes
    font = ImageFont.truetype(str(sheet.FONTS / "DejaVuSans.ttf"), 24)
    room = PAGE[0] - 2 * sheet.MARGIN - 110 * len(t["follow_up"]["when"])
    assert max(font.getlength(sheet.shaped(row, lang == "ar")) for row in t["follow_up"]["checks"]) < room


def test_the_palm_page_gives_the_same_size_as_the_tool():
    from hand_sizing.designs import DESIGNS, scale_for

    bands = app.size_bands()
    assert (bands[0][0], bands[-1][1]) == app.PALMS
    for tenth in range(app.PALMS[0] * 10 + 1, app.PALMS[1] * 10):
        palm = tenth / 10
        percent = next(p for low, high, p in bands if palm <= high)
        assert percent == scale_for(DESIGNS["phoenix"], palm, palm).percent == scale_for(DESIGNS["phoenix-v3"], palm, palm).percent, palm


@pytest.mark.parametrize("lang", ["en", "ar"])
def test_the_palm_page_is_true_size(tmp_path, lang, monkeypatch):
    import sheet

    pages = []
    make = sheet.Page
    monkeypatch.setattr(sheet, "Page", lambda rtl: pages.append(make(rtl)) or pages[-1])
    starts = []
    scale = sheet.palm_scale
    monkeypatch.setattr(sheet, "palm_scale", lambda page, *a, **k: (scale(page, *a, **k), starts.append(page.y)))
    t = app.TEXTS[lang]
    path = tmp_path / "page.pdf"
    guide = Path(app.__file__).with_name("palm_guide.jpg")
    sheet.save_palm_page(path, t["palm_page"], app.size_bands(), guide, [t["note"], app.SPACE], lang == "ar")
    # A4 in points, so 100% in the printer is the real size
    box = [float(v) for v in path.read_bytes().split(b"/MediaBox")[1].split(b"]")[0].strip(b" [").split()]
    assert abs(box[2] / 72 * 25.4 - 210) < 0.2 and abs(box[3] / 72 * 25.4 - 297) < 0.2
    assert pages[-1].y < PAGE[1] - 60
    image = np.asarray(pages[-1].image.convert("RGB")).astype(int)
    red = (image[..., 0] > 180) & (image[..., 1] < 60)
    per_mm = sheet.DPI / 25.4
    for bottom, from_right in zip(starts, (False, True)):
        # from the red line to the end of the scale
        row = bottom - 44 - 64
        line = np.flatnonzero(red[row])
        dark = np.flatnonzero(image[row - 30].sum(axis=1) < 300)
        if from_right:
            zero, marks = line.min(), dark[dark < line.min() - 5]
            far = zero - marks.min()
        else:
            zero, marks = line.max(), dark[dark > line.max() + 5]
            far = marks.max() - zero
        assert abs(far / per_mm - app.PALMS[1]) < 0.5


def test_which_design_follows_the_rules():
    which = app.which_design
    assert which("ok", "palm", "yes", None) == ("phoenix", None)
    assert which("ok", "palm", "unsure", None) == ("check", None)
    # the wrist can't move a hand, so it depends on the elbow
    assert which("ok", "palm", "no", None) == (None, "elbow")
    assert which("ok", "palm", "no", "yes") == ("arm", None)
    assert which("ok", "forearm", None, "yes") == ("arm", None)
    assert which("ok", "forearm", "yes", "no") == ("none", None)
    assert which("ok", "above", "yes", "yes") == ("above", None)
    assert which("ok", "fingers", "yes", "yes") == ("fingers", None)
    assert which("young", "palm", "yes", "yes") == ("young", None)
    assert which(None, "palm", "yes", "yes") == (None, "age")


@pytest.mark.parametrize("lang", ["en", "ar"])
def test_every_answer_has_a_text_and_picks_the_design(lang):
    from itertools import product

    t = app.TEXTS[lang]
    asked = [[None, *t["which_ask"][key][1]] for key in app.WHICH]
    assert asked == [[None, *app.TEXTS["en"]["which_ask"][key][1]] for key in app.WHICH]
    seen = set()
    for answers in product(*asked):
        found, missing = app.which_design(*answers)
        assert (found is None) != (missing is None)
        text, design = app.show_design(*answers, "phoenix-v3", lang)
        assert "{" not in text and text
        seen.add(found)
        if found == "arm":
            assert design == "unlimbited-arm"
        elif found:
            assert design == "phoenix-v3"  # already a Phoenix, so it stays
    assert seen == {None, *t["which_result"]}
    assert app.show_design("ok", "palm", "yes", None, "unlimbited-arm", lang)[1] == "phoenix"


def test_the_printed_palm_has_the_right_size():
    from hand_sizing.designs import DESIGNS
    from overlay import SHAPE, place_palm

    inside, outside = np.array(SHAPE["inside"]), np.array(SHAPE["outside"])
    v3 = DESIGNS["phoenix-v3"]
    # the same numbers as in designs.py: 51 mm inside at the wrist, about 65 outside without the thumb
    assert abs(np.ptp(inside[inside[:, 1] < 10][:, 0]) - v3.inside_mm) < 3
    assert abs(np.ptp(outside[outside[:, 1] > 45][:, 0]) - v3.hand_width_mm) < 2
    # 150% on a level wrist, thumb on the left, fingers to the top
    lines = place_palm([[100, 200], [160, 200], [135, 130]], 150)
    assert abs(np.ptp(lines["outside"][:, 0]) - 1.5 * np.ptp(outside[:, 0])) < 0.01
    assert lines["inside"][:, 1].max() <= 200.1 and lines["inside"][:, 1].min() < 110
    assert 130 - lines["outside"][:, 0].min() > lines["outside"][:, 0].max() - 130


@pytest.mark.parametrize("turn", [0, 90, 180, 250])
@pytest.mark.parametrize("thumb", [1, -1])
def test_the_palm_follows_the_hand_from_any_side(turn, thumb):
    from overlay import SHAPE, limb_size, place_palm

    a = np.radians(turn)
    spin = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
    points = np.array([[30 * thumb, 0], [-30 * thumb, 0], [5, -70]]) @ spin.T + 300
    assert np.allclose(limb_size(points), (60, 70))
    # turned back, the thumb side is where the click was and the fingers are at the top
    outside = (place_palm(points, 120)["outside"] - 300) @ spin
    x, y = 1.2 * np.array(SHAPE["outside"]).T
    assert np.allclose(outside, np.stack([x * thumb, -y], 1))


@pytest.mark.parametrize("lang", ["en", "ar"])
def test_trying_the_palm_on_a_photo(tmp_path, lang):
    from types import SimpleNamespace

    import cv2

    t = app.TEXTS[lang]
    path = str(tmp_path / "flat.jpg")
    cv2.imwrite(path, np.full((2400, 2000, 3), 200, np.uint8))
    tool = {"palm": 81.0, "length": 169.0, "trusted": True, "design": "phoenix"}
    box, board, limb, text, size, healthy, beside, sheet = app.start_palm(path, tool, "phoenix", lang)
    assert healthy == {"percent": 125, "palm": 81.0, "ruler": False} and beside is None
    assert box["visible"] and not box["open"] and size == 125 and text == t["fit_clicks"][0]
    # the hand that needs the device can't be measured, so the size from before stays and the box opens
    second = app.start_palm(path, None, "phoenix", lang)
    assert second[0]["open"] and second[4] == app.gr.skip()
    assert not app.start_palm(path, tool, "unlimbited-arm", lang)[0]["visible"]
    assert not app.start_palm(None, None, "phoenix", lang)[0]["visible"]

    def click(limb, x, y):
        return app.add_limb_point(path, limb, 125, lang, None, True, SimpleNamespace(index=[x, y]))[1:3]

    limb, text = click([], 300, 900)
    assert text == t["fit_clicks"][1]
    assert click(limb, 310, 900)[1] == t["fit_close"]
    limb, text = click(limb, 550, 900)  # 50 mm, 5 pixels are 1 mm
    assert text == t["fit_clicks"][2]
    near, text = click(limb, 420, 880)
    assert text == t["fit_near"]
    assert app.undo_limb_point(path, near, 125, lang, None)[1:3] == (limb, t["fit_clicks"][2])
    limb, text = click(limb, 420, 600)  # 60 mm
    assert t["fit_gap"].format(gap=7) in text and "50" in text and "60" in text and t["fit_long"] not in text
    assert text.endswith(t["fit_wide"][0])
    assert t["fit_no_padding"].format(gap=1) in app.resize_palm(path, limb, 102, lang)[1]
    small = app.resize_palm(path, limb, 80, lang)[1]
    assert t["fit_tight"] in small and t["fit_long"] in small
    assert app.show_palm(None, limb, 125, lang)[2] == t["photo_gone"]
    # the palm is wider than the wrist, so 100% isn't enough any more
    wide, text = click(limb, 260, 750)
    assert text.endswith(t["fit_wide"][1])
    wide, text = click(wide, 590, 750)  # 66 mm
    size = next(p for p in range(50, 201, 5) if t["fit_smallest"].format(size=p, padding=2) in text)
    assert 125 <= size <= 135
    assert click(wide, 10, 10)[0] == wide  # there is no sixth point
    assert t["fit_out"] in app.resize_palm(path, wide, 100, lang)[1]
    assert t["fit_out"] not in app.resize_palm(path, wide, size, lang)[1]
    huge = [[0, 200], [150, 200], [75, 20], [0, 100], [150, 100]]
    assert t["fit_none"].format(most=200) in app.resize_palm(path, huge, 200, lang)[1]


def test_the_smallest_size_grows_with_the_hand():
    from overlay import room, smallest_size

    # a palm that just fits at 100% with 2 mm, checked on the outline itself
    points = [[23, 0], [-23, 0], [0, -50], [24, -32], [-24, -32]]
    rooms = [room(points, p) for p in range(50, 201, 5)]
    assert rooms == sorted(rooms)  # a bigger size never has less room
    assert 3 < room(points, 100) < 4.5
    for scale in (1, 1.2, 1.6):
        bigger = (scale * np.array(points)).tolist()
        size = smallest_size(bigger, range(50, 201, 5))
        assert room(bigger, size) >= 2 and 100 * scale - 5 <= size <= 100 * scale + 5
        # both hands need the same size, from any side of the photo
        turned = [[y, -x] for x, y in bigger]
        flipped = [[-x, y] for x, y in bigger]
        assert smallest_size(turned, range(50, 201, 5)) == size
        assert smallest_size(flipped, range(50, 201, 5)) == size


@pytest.mark.parametrize("lang", ["en", "ar"])
def test_one_size_from_both_hands(tmp_path, lang, monkeypatch):
    from types import SimpleNamespace

    import cv2
    import sheet

    pages = []
    make = sheet.Page
    monkeypatch.setattr(sheet, "Page", lambda rtl: pages.append(make(rtl)) or pages[-1])
    t = app.TEXTS[lang]
    path = str(tmp_path / "flat.jpg")
    cv2.imwrite(path, np.full((2700, 2400, 3), 200, np.uint8))
    limb = [[60, 180], [110, 180], [84, 120], [52, 150], [118, 150]]
    size = app.smallest(limb)

    def last_click(percent, design="phoenix", ruler=False):
        beside = {"percent": percent, "palm": 0.65 * percent, "ruler": ruler, "design": design}
        text, page = app.add_limb_point(path, limb[:4], 100, lang, beside, True, SimpleNamespace(index=[590, 750]))[2:]
        return text, page

    # the bigger one wins
    for percent, final, why in ((size + 15, size + 15, "fit_matches"), (size - 10, size, "fit_bigger")):
        text, page = last_click(percent)
        assert text.startswith(t["fit_final"].format(size=final)) and t[why] in text
        assert page["visible"] and open(page["value"], "rb").read(4) == b"%PDF"
        assert pages[-1].y < PAGE[1] - 40
    # too far apart: no size to print, and the page is a question for a volunteer
    text, page = last_click(size - 25)
    assert text.startswith(t["fit_far"]) and t["fit_far_why"] in text and t["fit_final"].split("{")[0] not in text
    assert page["visible"] and page["label"] == t["fit_ask"] and pages[-1].y < PAGE[1] - 40
    # the website of the UnLimbited one stops at 160%
    assert t["out_of_range"] in last_click(170)[0] and t["out_of_range"] not in last_click(170, "phoenix-v3")[0]
    assert t["sheet_by_ruler"] in last_click(size, ruler=True)[0]

    # the healthy hand is remembered for the next photo, and its ruler wins
    tool = {"palm": 81.0, "length": 169.0, "trusted": True, "design": "phoenix"}
    healthy = app.healthy_by_ruler(tool, "88", app.start_palm(path, tool, "phoenix", lang)[5])
    assert healthy == {"percent": 140, "palm": 88, "ruler": True}
    assert app.healthy_by_ruler(tool, "", healthy) == healthy
    assert app.start_palm(path, None, "phoenix-v3", lang, healthy)[5:7] == (healthy, {**healthy, "design": "phoenix-v3"})
    # a result that looked wrong isn't used
    assert app.start_palm(path, {**tool, "trusted": False}, "phoenix", lang, healthy)[5:7] == (None, None)


def test_a_small_miss_does_not_change_the_size_much():
    from overlay import place_palm, settle, smallest_size

    points = np.array([[25, 0], [-25, 0], [0, -66], [30, -30], [-30, -30]], float)
    size = smallest_size(points.tolist(), range(50, 201, 5))
    rng = np.random.default_rng(0)
    for _ in range(60):
        a = rng.uniform(0, 2 * np.pi, 5)
        off = points + np.stack([np.cos(a), np.sin(a)], 1)  # every click 1 mm off
        assert abs(smallest_size(off.tolist(), range(50, 201, 5)) - size) <= 5
    # the palm on the picture is in the same place as the one that was measured
    points[4] += (-2, 3)
    space, degrees, move = settle(points.tolist(), size)
    assert degrees or move
    inside = place_palm(points.tolist(), size)["inside"].astype(np.float32)
    import cv2

    assert abs(min(cv2.pointPolygonTest(inside, (float(x), float(y)), True) for x, y in points[2:]) - space) < 0.1


def test_a_click_moves_to_the_edge_of_the_hand():
    import cv2
    from overlay import to_edge

    # skin on a grey table with a soft shadow next to it, 5 px per mm. The edge is at 60 mm
    photo = np.full((600, 600, 3), 150, np.uint8)
    photo[:, 300:340] = 95
    photo = cv2.GaussianBlur(photo, (0, 0), 8)
    photo[:, :300] = (120, 150, 205)
    for x in (57, 59, 60, 61, 63):
        moved = to_edge(photo, [x, 70], 5)
        assert abs(moved[0] - 60) < 0.5 and abs(moved[1] - 70) < 0.5
    # nothing close enough, or right at the corner of the photo
    assert to_edge(photo, [40, 70], 5) == [40, 70]
    assert to_edge(photo, [0, 0], 5) == [0, 0]
    assert to_edge(photo, [119.8, 119.8], 5) == [119.8, 119.8]


def test_the_edge_can_be_turned_off(tmp_path):
    from types import SimpleNamespace

    import cv2

    photo = np.full((1200, 1200, 3), 150, np.uint8)
    photo[:, :600] = (120, 150, 205)
    path = str(tmp_path / "hand.jpg")
    cv2.imwrite(path, photo)
    click = SimpleNamespace(index=[310, 250])
    on, off = (app.add_limb_point(path, [], 100, "en", None, snap, click)[1][0] for snap in (True, False))
    assert abs(on[0] - 60) < 0.5 and off == [62, 50]


@pytest.mark.parametrize("lang", ["en", "ar"])
def test_the_place_that_makes_it_bigger(tmp_path, lang, monkeypatch):
    import cv2
    import sheet

    t = app.TEXTS[lang]
    pages = []
    make = sheet.Page
    monkeypatch.setattr(sheet, "Page", lambda rtl: pages.append(make(rtl)) or pages[-1])
    path = str(tmp_path / "flat.jpg")
    cv2.imwrite(path, np.full((2700, 2400, 3), 200, np.uint8))
    beside = {"percent": 100, "palm": 65, "ruler": False, "design": "phoenix"}
    # a wide base of the thumb, on both hands, and then the same on the other side
    for thumb, place in ((1, "thumb"), (-1, "thumb"), (1, "other"), (-1, "other")):
        wide = -48 if place == "thumb" else 48
        limb = [[85 - 22 * thumb, 180], [85 + 22 * thumb, 180], [85, 120], [85 + wide * thumb, 145], [85 - np.sign(wide) * 24 * thumb, 145]]
        name, without = app.why_so_big(limb)
        assert name == place and without + app.MUCH_BIGGER <= (app.smallest(limb) or 205)
        assert t["fit_why"][place].format(size=without) in app.size_message(limb, lang, beside)
    # nothing sticks out
    assert app.why_so_big([[63, 180], [107, 180], [85, 120], [60, 145], [110, 145]]) is None
    # doesn't go in at any size: still a page to ask with
    limb[3:] = [[5, 145], [165, 145]]
    assert app.smallest(limb) is None and app.size_message(limb, lang, beside)[0] == t["fit_none"].format(most=200)
    assert app.final_sheet(path, limb, lang, beside)["label"] == t["fit_ask"] and pages[-1].y < PAGE[1] - 40
