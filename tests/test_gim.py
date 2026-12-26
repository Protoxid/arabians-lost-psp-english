import glob
import os
import struct
import sys

import pytest
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, ROOT)
from tools.gim import decode, encode, read_layout
from tools.localize_graphics import GRAPHICS, textures

COLOURS = [(0, 0, 0, 0), (255, 0, 0, 255), (0, 255, 0, 255), (0, 0, 255, 255)]


def sample_gim(width=16, height=8):
    """A minimal GIM laid out like the game's own files."""
    data = bytearray(0x4D0 + width * height)
    data[:12] = b'MIG.00.1PSP\x00'
    end = len(data)
    struct.pack_into('<HHIII', data, 0x10, 2, 0, end - 0x10, 0x10, 0x10)
    struct.pack_into('<HHIII', data, 0x20, 3, 0, end - 0x20, 0x10, 0x10)
    struct.pack_into('<HHIII', data, 0x30, 5, 0, 0x450, 0x450, 0x10)
    struct.pack_into('<I', data, 0x40 + 0x1C, 0x40)
    struct.pack_into('<HHIII', data, 0x480, 4, 0, end - 0x480, end - 0x480, 0x10)
    struct.pack_into('<HH', data, 0x490 + 0x08, width, height)
    struct.pack_into('<I', data, 0x490 + 0x1C, 0x40)
    for i, colour in enumerate(COLOURS):
        data[0x80 + i * 4:0x84 + i * 4] = bytes(colour)
    for y in range(height):
        for x in range(width):
            data[0x4D0 + y * 16 + x] = x % 4
    return bytes(data)


def test_palette_starts_where_the_header_says():
    # Reading it 16 bytes early shifted every colour by four entries.
    gim = sample_gim()
    assert read_layout(gim)['palette'] == 0x80
    image = decode(gim)
    assert [image.getpixel((x, 0)) for x in range(4)] == COLOURS


def test_encode_changes_only_pixels():
    gim = sample_gim()
    drawn = Image.new('RGBA', (16, 8), (0, 250, 5, 255))
    out = encode(drawn, gim)
    assert out[:0x4D0] == gim[:0x4D0] and len(out) == len(gim)
    assert set(decode(out).getdata()) == {(0, 255, 0, 255)}


def test_encode_rejects_wrong_size():
    with pytest.raises(ValueError):
        encode(Image.new('RGBA', (8, 8)), sample_gim())


def test_every_texture_in_the_repo_has_a_label():
    on_disk = {os.path.relpath(p, GRAPHICS).replace(os.sep, '/')
               for p in glob.glob(os.path.join(GRAPHICS, '**', '*.gim'), recursive=True)}
    assert {path for path, _ in textures()} == on_disk
