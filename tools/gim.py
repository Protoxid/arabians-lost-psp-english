#!/usr/bin/env python3
"""Decode and encode the PSP GIM textures used by Arabians Lost.

All of the game's UI textures are 8-bit indexed, swizzled, with an RGBA8888
palette.  A GIM file is a tree of blocks; the palette (block 0x05) and the
image (block 0x04) each carry a header that says where their data starts, so
both offsets are read from the file rather than assumed.
"""

import os
import struct
import sys

from PIL import Image

MAGIC = b'MIG.00.1PSP\x00'
BLOCK_ROOT, BLOCK_PICTURE, BLOCK_IMAGE, BLOCK_PALETTE = 0x02, 0x03, 0x04, 0x05


def _blocks(data: bytes) -> dict:
    """Map block type -> offset of that block's payload header."""
    if not data.startswith(MAGIC):
        raise ValueError('not a PSP GIM file')
    found = {}
    pos = 0x10
    while pos + 16 <= len(data):
        kind, _, size, step, body = struct.unpack_from('<HHIII', data, pos)
        found.setdefault(kind, pos + body)
        # Root and picture blocks contain the others, so step inside them.
        pos += body if kind in (BLOCK_ROOT, BLOCK_PICTURE) else step
        if step == 0:
            break
    return found


def read_layout(data: bytes) -> dict:
    """Return width, height, and the offsets of the palette and the pixels."""
    blocks = _blocks(data)
    image, palette = blocks[BLOCK_IMAGE], blocks[BLOCK_PALETTE]
    width, height = struct.unpack_from('<HH', data, image + 0x08)
    return {
        'width': width,
        'height': height,
        'pixels': image + struct.unpack_from('<I', data, image + 0x1C)[0],
        'palette': palette + struct.unpack_from('<I', data, palette + 0x1C)[0],
    }


def _swizzled_index(x: int, y: int, row_blocks: int) -> int:
    return ((y // 8) * row_blocks + x // 16) * 128 + (y % 8) * 16 + x % 16


def unswizzle_8bpp(src: bytes, width: int, height: int) -> bytearray:
    row_blocks = (width + 15) // 16
    dest = bytearray(width * height)
    for y in range(height):
        for x in range(width):
            i = _swizzled_index(x, y, row_blocks)
            if i < len(src):
                dest[y * width + x] = src[i]
    return dest


def swizzle_8bpp(src: bytes, width: int, height: int) -> bytearray:
    row_blocks = (width + 15) // 16
    dest = bytearray(((height + 7) // 8) * row_blocks * 128)
    for y in range(height):
        for x in range(width):
            dest[_swizzled_index(x, y, row_blocks)] = src[y * width + x]
    return dest


def read_palette(data: bytes) -> list:
    start = read_layout(data)['palette']
    return [tuple(data[start + i * 4:start + i * 4 + 4]) for i in range(256)]


def decode(data: bytes) -> Image.Image:
    layout = read_layout(data)
    width, height = layout['width'], layout['height']
    palette = read_palette(data)
    pixels = unswizzle_8bpp(data[layout['pixels']:], width, height)
    raw = b''.join(bytes(palette[i]) for i in pixels)
    return Image.frombytes('RGBA', (width, height), raw)


def _nearest(colour: tuple, palette: list) -> int:
    """Closest palette entry as seen on screen (colour weighted by its alpha)."""
    r, g, b, a = colour
    best, best_distance = 0, None
    for i, (pr, pg, pb, pa) in enumerate(palette):
        distance = ((r * a - pr * pa) / 255) ** 2 + ((g * a - pg * pa) / 255) ** 2 \
            + ((b * a - pb * pa) / 255) ** 2 + 3 * (a - pa) ** 2
        if best_distance is None or distance < best_distance:
            best, best_distance = i, distance
    return best


def encode(image: Image.Image, template: bytes) -> bytes:
    """Draw `image` into a copy of `template`, reusing its header and palette."""
    layout = read_layout(template)
    size = (layout['width'], layout['height'])
    if image.size != size:
        raise ValueError(f'image is {image.size}, template is {size}')
    palette = read_palette(template)
    raw = image.convert('RGBA').tobytes()
    cache = {}
    linear = bytearray()
    for i in range(0, len(raw), 4):
        colour = tuple(raw[i:i + 4])
        if colour not in cache:
            cache[colour] = _nearest(colour, palette)
        linear.append(cache[colour])
    swizzled = swizzle_8bpp(linear, *size)
    out = bytearray(template)
    out[layout['pixels']:layout['pixels'] + len(swizzled)] = swizzled
    if len(out) != len(template):
        raise ValueError('template is too small for its own dimensions')
    return bytes(out)


def _write(path: str, data: bytes) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, 'wb') as f:
        f.write(data)


def decode_gim(gim_path: str, png_path: str) -> Image.Image:
    with open(gim_path, 'rb') as f:
        image = decode(f.read())
    os.makedirs(os.path.dirname(os.path.abspath(png_path)), exist_ok=True)
    image.save(png_path)
    return image


def encode_gim_from_template(png_path: str, template_gim_path: str, out_gim_path: str) -> int:
    with open(template_gim_path, 'rb') as f:
        data = encode(Image.open(png_path), f.read())
    _write(out_gim_path, data)
    return len(data)


if __name__ == '__main__':
    if len(sys.argv) == 4 and sys.argv[1] == 'decode':
        decode_gim(sys.argv[2], sys.argv[3])
    elif len(sys.argv) == 5 and sys.argv[1] == 'encode':
        encode_gim_from_template(sys.argv[2], sys.argv[3], sys.argv[4])
    else:
        print('Usage:')
        print('  python tools/gim.py decode <in.gim> <out.png>')
        print('  python tools/gim.py encode <in.png> <template.gim> <out.gim>')
        sys.exit(1)
