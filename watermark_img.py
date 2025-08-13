"""
MIT License

Copyright (c) 2025 Eoin O'Neill <eoinoneill1991@gmail.com>

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""

from cairosvg import svg2png
from enum import Enum
from io import BytesIO
from PIL import Image
import argparse, os


class OverlayCorner(Enum):
    UPLEFT = 'upleft'
    UPRIGHT = 'upright'
    DOWNLEFT = 'downleft'
    DOWNRIGHT = 'downright'

    def __str__(self):
        return self.value


def validate_file(f):
    if not os.path.exists(f):
        raise argparse.ArgumentTypeError("{0} does not exist".format(f))
    
    return f


def check_svg(f):
    try:
        with open(f, 'r', encoding='utf-8') as f:
            content = f.read(16)
            return "<?xml" in content
    except Exception:
        return False


def get_image_from_svg(f):
    try:
        with open(f, 'r', encoding='utf-8') as f:
            svg_content = f.read()
            png_content = svg2png(svg_content)
            return Image.open(BytesIO(png_content)).convert('RGBA')
    except Exception:
        return False


def composite_watermark(f_base, f_overlay, f_position):
    if not os.path.exists(f_base):
        raise ValueError(f"No file {f_base} exists..")
    if not os.path.exists(f_overlay):
        raise ValueError(f"No file {f_overlay} exists..")

    base_image = Image.open(f_base)
    if check_svg(f_overlay):
        overlay_image = get_image_from_svg(f_overlay)
    else:
        overlay_image = Image.open(f_overlay)
    
    offset = (0,0)
    match f_position:
        case OverlayCorner.UPRIGHT:
            offset = (base_image.size[0] - overlay_image.size[0], 0)
        case OverlayCorner.DOWNLEFT:
            offset = (0, base_image.size[1] - overlay_image.size[1])
        case OverlayCorner.DOWNRIGHT:
            offset = (base_image.size[0] - overlay_image.size[0], base_image.size[1] - overlay_image.size[1])


    base_image.paste(overlay_image, offset, overlay_image)
    return base_image


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("-i", "--input", dest="baselayer", required=True, type=validate_file, help="Base layer file..", metavar="FILE")
    parser.add_argument("-w", "--watermark", dest="overlaylayer", required=True, type=validate_file, help="Watermark layer file..", metavar="FILE")
    parser.add_argument("-p", "--position", dest="position", type=OverlayCorner, default=OverlayCorner.DOWNLEFT, required=False, choices=list(OverlayCorner))
    parser.add_argument('--overwrite', action=argparse.BooleanOptionalAction)
    parser.add_argument("output", type=str, help="Path to save the file..")
    args = parser.parse_args()
    resulting_image = composite_watermark(args.baselayer, args.overlaylayer, args.position)

    if not os.path.exists(args.output) or args.overwrite:
        resulting_image.save(args.output)
    else:
        raise ValueError(f"File {args.output} cannot be saved because it already exists. Try argument '--overwrite' if you meant to overwrite.")

