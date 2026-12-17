#!/usr/bin/env python3
"""Crop an actual browser screenshot and outline its evidence in red."""

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps


def contains(outer, inner):
    left, top, right, bottom = inner
    return outer[0] <= left < right <= outer[2] and outer[1] <= top < bottom <= outer[3]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--crop", nargs=4, type=int, required=True, metavar=("LEFT", "TOP", "RIGHT", "BOTTOM"))
    parser.add_argument("--box", nargs=4, type=int, action="append", required=True,
                        metavar=("LEFT", "TOP", "RIGHT", "BOTTOM"))
    args = parser.parse_args()

    if args.source.resolve() == args.output.resolve():
        parser.error("choose an output path separate from the original capture")
    if args.output.suffix.lower() != ".png":
        parser.error("use a .png output path")

    with Image.open(args.source) as source:
        screenshot = ImageOps.exif_transpose(source)
        if not contains((0, 0, screenshot.width, screenshot.height), args.crop):
            parser.error("the crop must fit inside the screenshot")
        cropped = screenshot.crop(args.crop).convert("RGB")

    draw = ImageDraw.Draw(cropped)
    crop_left, crop_top = args.crop[:2]
    for box in args.box:
        if not contains(args.crop, box):
            parser.error("each red box must fit inside the crop")
        left, top, right, bottom = box
        draw.rectangle(
            (left - crop_left, top - crop_top, right - crop_left - 1, bottom - crop_top - 1),
            outline="#e00024",
            width=3,
        )

    args.output.parent.mkdir(parents=True, exist_ok=True)
    cropped.save(args.output)


if __name__ == "__main__":
    main()
