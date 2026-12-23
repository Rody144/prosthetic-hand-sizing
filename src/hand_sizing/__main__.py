# usage: python -m hand_sizing photo.jpg [--design-width 70]

import argparse
import sys
from pathlib import Path

import cv2

from .a4 import parse_reference
from .pipeline import MeasureError, measure_photo
from .report import append_csv


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Measure a hand from a photo with a card or A4 sheet beside it."
    )
    parser.add_argument("images", nargs="+", type=Path, help="photo(s) to measure")
    parser.add_argument(
        "--design-width",
        type=float,
        default=None,
        help="palm width (mm, skin to skin) the prosthesis design fits at 100%% scale",
    )
    parser.add_argument(
        "--ref",
        default="a4",
        help="reference object in the photo: a4, card (bank/ID card), or WxH in mm",
    )
    parser.add_argument("--out", type=Path, default=Path("results"), help="output folder")
    args = parser.parse_args(argv)

    try:
        ref_size = parse_reference(args.ref)
    except ValueError as e:
        parser.error(str(e))
    # PowerShell/cmd don't expand *.jpg like bash does, so do it here
    paths = []
    for p in args.images:
        if any(ch in str(p) for ch in "*?["):
            paths.extend(sorted(Path().glob(str(p).replace("\\", "/"))))
        else:
            paths.append(p)
    if not paths:
        print("no photos found")
        return 1

    # start a fresh CSV each run so old results don't pile up
    csv_path = args.out / "measurements.csv"
    csv_path.unlink(missing_ok=True)

    failed = 0
    for path in paths:
        image = cv2.imread(str(path))
        if image is None:
            print(f"{path.name}: could not read the image")
            failed += 1
            continue

        try:
            r = measure_photo(image, ref_size, args.design_width)
        except MeasureError as e:
            print(f"{path.name}: {e}")
            failed += 1
            continue

        args.out.mkdir(parents=True, exist_ok=True)
        cv2.imwrite(str(args.out / f"{path.stem}_annotated.jpg"), r.annotated)
        append_csv(
            args.out / "measurements.csv",
            {
                "image": path.name,
                "hand": r.handedness,
                "hand_length_mm": round(r.hand_length_mm, 1),
                "knuckle_width_mm": round(r.knuckle_width_mm, 1),
                "palm_width_mm": round(r.palm_width_mm, 1),
                "scale_percent": round(r.scale_percent, 1) if r.scale_percent is not None else "",
                "warning": "; ".join(r.problems),
            },
        )

        summary = f"{path.name}: length {r.hand_length_mm:.1f} mm, knuckle width {r.knuckle_width_mm:.1f} mm"
        summary += f", palm width (skin) {r.palm_width_mm:.1f} mm"
        if r.scale_percent is not None:
            summary += f", print at {r.scale_percent:.0f}%"
        print(summary)
        if r.problems:
            print(f"  WARNING: {'; '.join(r.problems)}. Retake the photo.")

    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
