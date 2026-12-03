# usage: python -m hand_sizing photo.jpg [--design-width 70]

import argparse
import sys
from pathlib import Path

import cv2
import numpy as np

from .a4 import detect_reference, image_to_mm_transform, parse_reference, pixels_to_mm
from .hand import detect_hand
from .measure import measure_hand, scaling_percent
from .outline import palm_edges
from .report import annotate, append_csv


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
    # a card is small in the photo, so accept smaller shapes for it
    min_area = 0.05 if ref_size[1] >= 200 else 0.003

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

        corners = detect_reference(image, ref_size, min_area_ratio=min_area)
        if corners is None:
            print(f"{path.name}: reference ({args.ref}) not found")
            failed += 1
            continue

        hand = detect_hand(image)
        if hand is None:
            print(f"{path.name}: no hand found")
            failed += 1
            continue

        transform = image_to_mm_transform(corners, ref_size)
        m = measure_hand(pixels_to_mm(hand.landmarks_px, transform))

        edges = palm_edges(image, hand.landmarks_px)
        palm_mm = None
        if edges is not None:
            e = pixels_to_mm(np.array(edges), transform)
            palm_mm = float(np.linalg.norm(e[0] - e[1]))

        # scale from the skin width when we have it (that's what the device has to fit)
        width_for_scale = palm_mm if palm_mm is not None else m.knuckle_width_mm
        scale = scaling_percent(width_for_scale, args.design_width) if args.design_width else None

        args.out.mkdir(parents=True, exist_ok=True)
        cv2.imwrite(
            str(args.out / f"{path.stem}_annotated.jpg"),
            annotate(image, corners, hand, m, scale, edges, palm_mm),
        )
        append_csv(
            args.out / "measurements.csv",
            {
                "image": path.name,
                "hand": hand.handedness,
                "hand_length_mm": round(m.hand_length_mm, 1),
                "knuckle_width_mm": round(m.knuckle_width_mm, 1),
                "palm_width_mm": round(palm_mm, 1) if palm_mm is not None else "",
                "scale_percent": round(scale, 1) if scale is not None else "",
            },
        )

        summary = f"{path.name}: length {m.hand_length_mm:.1f} mm, knuckle width {m.knuckle_width_mm:.1f} mm"
        if palm_mm is not None:
            summary += f", palm width (skin) {palm_mm:.1f} mm"
        if scale is not None:
            summary += f", print at {scale:.0f}%"
        print(summary)

    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
