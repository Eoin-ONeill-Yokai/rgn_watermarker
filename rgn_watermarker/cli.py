"""
MIT License

Copyright (c) 2025-2026 Eoin O'Neill <eoinoneill1991@gmail.com>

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
from io import BytesIO, StringIO
from PIL import Image
import argparse, os, sys, hashlib, random, yaml, tempfile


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
    offset = (0,0)
    match f_position:
        case OverlayCorner.UPRIGHT:
            offset = (f_base.size[0] - f_overlay.size[0], 0)
        case OverlayCorner.DOWNLEFT:
            offset = (0, f_base.size[1] - f_overlay.size[1])
        case OverlayCorner.DOWNRIGHT:
            offset = (f_base.size[0] - f_overlay.size[0], f_base.size[1] - f_overlay.size[1])
        case _:
            pass # For upleft, we don't need to modify the coordinates at all.


    f_base.paste(f_overlay, offset, f_overlay)
    return f_base

def open_image_path(p_path):
    if not os.path.exists(p_path):
        raise ValueError(f"No file {p_path} exists..")
    
    if check_svg(p_path):
        image = get_image_from_svg(p_path)
    else:
        image = Image.open(p_path)
    
    return image

def fetch_input_image(p_env):
    if p_env.use_stdin:
        stdin_data = yaml.load(sys.stdin, Loader=yaml.Loader)
        image_intermediate = Image.open(stdin_data['baselayer'])
        os.remove(stdin_data['baselayer'])
        return image_intermediate
    else:
        return open_image_path(p_env.baselayer_file)



def app():
    parser = argparse.ArgumentParser()
    
    input_args = parser.add_mutually_exclusive_group(required=True)
    input_args.add_argument("-i", "--input", dest="baselayer_file", type=validate_file, help="Base layer file..", metavar="FILE")
    input_args.add_argument('--stdin', dest="use_stdin", action="store_true")

    parser.add_argument("-w", "--watermark", dest="overlaylayer_file", required=True, type=validate_file, help="Watermark layer file..", metavar="FILE")
    parser.add_argument("-p", "--position", dest="position", type=OverlayCorner, default=OverlayCorner.DOWNLEFT, required=False, choices=list(OverlayCorner))
    parser.add_argument('--overwrite', action=argparse.BooleanOptionalAction)

    output_args = parser.add_mutually_exclusive_group(required=True)
    output_args.add_argument("-o", "--output", dest="output_file", type=str, help="Path to save the file..")
    output_args.add_argument('--stdout', dest="use_stdout", action="store_true", help="Spit file binary out via stdout. Useful for chaining operations..")
    output_args.add_argument('--preview', action=argparse.BooleanOptionalAction, help="Do not save, preview the file contents instead..")

    env = parser.parse_args()
    baselayer = fetch_input_image(env)
    overlaylayer = open_image_path(env.overlaylayer_file)

    if not baselayer or not overlaylayer:
        raise ValueError("Invalid layers")
    
    resulting_image = composite_watermark(baselayer, overlaylayer, env.position)
    
    if env.preview:
        resulting_image.show()
    elif env.output_file:
        if not os.path.exists(env.output_file) or env.overwrite:
            resulting_image.save(env.output_file)
        else:
            raise ValueError(f"File {env.output_file} cannot be saved because it already exists. Try argument '--overwrite' if you meant to overwrite.")
    elif env.use_stdout:
        def generate_hashed_filename():
            hash = random.getrandbits(128)
            return format("tmp_%032x.png" % hash)
        
        temp_save = f"{tempfile.gettempdir()}/{generate_hashed_filename()}" 
        resulting_image.save(temp_save)
        data = {
            'baselayer': temp_save
        }

        yaml.dump(data, sys.stdout)
