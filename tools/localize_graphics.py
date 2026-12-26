#!/usr/bin/env python3
"""Draw every English UI texture.

Each texture is composed from a text-free background in
translations/graphics_blank/ and the label below, then written back into the
matching GIM under translations/graphics/, keeping that file's own header and
palette.  Run it after changing a label:

    python tools/localize_graphics.py
"""

import os
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, ROOT)
from tools.gim import encode  # noqa: E402

BLANKS = os.path.join(ROOT, 'translations', 'graphics_blank')
GRAPHICS = os.path.join(ROOT, 'translations', 'graphics')

# Georgia Bold is the preferred face; DejaVu Serif Bold is the free fallback.
FONTS = [
    os.environ.get('ARABIANS_FONT', ''),
    r'C:\Windows\Fonts\georgiab.ttf',
    '/Library/Fonts/Georgia Bold.ttf',
    '/System/Library/Fonts/Supplemental/Georgia Bold.ttf',
    '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf',
]

# Texture ids keep the developers' spelling; only the label is what players see.
NAMEPLATES = {
    'nam_almeida': 'Almeida',
    'nam_aric': 'Aric',
    'nam_bartender': 'Bartender',
    'nam_buka': 'Henchman',
    'nam_cejka': 'Cejka',
    'nam_curtis': 'Curtis',
    'nam_dealer': 'Dealer',
    'nam_eugine': 'Eugene',
    'nam_hatena': '???',
    'nam_idit': 'Idit',
    'nam_joshua': 'Joshua',
    'nam_king': 'King',
    'nam_lille': 'Lyle',
    'nam_man': 'Man',
    'nam_maze': 'Maze',
    'nam_meissen': 'Meisen',
    'nam_michael': 'Michael',
    'nam_queen': 'Queen',
    'nam_roberto': 'Roberto',
    'nam_roley': 'Roley',
    'nam_shark': 'Shark',
    'nam_stuart': 'Stuart',
    'nam_totem': 'Totam',
    'nam_tyrone': 'Tyrone',
    'nam_woman': 'Woman',
    'nam_yuu': 'Yuu',
}

TITLE_MENU = {
    'title_0': 'New Game',
    'title_1': 'Continue',
    'title_2': 'CG Gallery',
    'title_3': 'Scene Recall',
    'title_4': 'Options',
    'title_5': 'Data Install',
    'title_6': 'Uninstall',
}

# The Japanese label is given where the English one is not a direct reading.
SYSTEM_MENU = {
    'sys_btn_0': ['Save'],
    'sys_btn_1': ['Load'],
    'sys_btn_2': ['Text &', 'Screen'],     # ... 画面設定
    'sys_btn_3': ['Font'],                 # 字体設定
    'sys_btn_4': ['Sound'],
    'sys_btn_5': ['Voice'],
    'sys_btn_6': ['Backlog'],              # バックログ
    'sys_btn_7': ['Recall', 'Name'],       # 回想名前設定
    'sys_btn_8': ['Restore', 'Defaults'],  # 元の設定に戻す
    'sys_btn_9': ['Return', 'to Title'],   # タイトルに戻る
}

HINTS = {'sys_btn_back': ('hint_back', 'Back'), 'sys_btn_use': ('hint_use', 'Use')}

GOLD_BANNERS = {
    'bnr_load': ['System data loaded.'],
    'bnr_save1': ['Saving system data.', 'Do not remove the Memory Stick™.'],
    'bnr_save2': ['System data saved.'],
    'bnr_start': ['This game has an autosave feature.',
                  'Do not remove the Memory Stick™',
                  'while the access lamp is blinking.'],
    'bnr_font': ['Loading font...', 'Please wait a moment.'],
    'bnr_capt': ['Capturing screenshot.', 'Do not remove the Memory Stick™.'],
}

PURPLE_DIALOGS = {
    'dlog_qsave': ['Quick Save?'],
    'dlog_qload': ['Quick Load?'],
    'dlog_title': ['Return to the title screen?'],
    'dlog_reset': ['Restore the default settings?'],
    'dlog_ndat': ['System data was not found.', 'Create new system data?'],
    'dlog_emem': ['Exit Scene Recall?'],
}

DIALOG_BUTTONS = {'dlog_btny': 'Yes', 'dlog_btnn': 'No'}

CREAM = (255, 253, 235, 255)
WHITE = (255, 255, 255, 255)
UMBER = (58, 32, 18, 255)
OUTLINE = (91, 45, 22, 255)


def font(size: int) -> ImageFont.FreeTypeFont:
    for path in FONTS:
        if path and os.path.exists(path):
            return ImageFont.truetype(path, size)
    raise SystemExit('No serif font found; set ARABIANS_FONT to a .ttf file.')


def fitted(text: str, size: int, width: int, outline: int = 0) -> ImageFont.FreeTypeFont:
    """The largest font up to `size` that keeps `text` inside `width` pixels."""
    while size > 6:
        face = font(size)
        left, _, right, _ = face.getbbox(text, stroke_width=outline)
        if right - left <= width:
            return face
        size -= 1
    raise ValueError(f'{text!r} does not fit in {width} pixels')


def centred(draw, text, face, cx, cy, fill, outline=None, shadow=None):
    """Draw one line with its capital letters centred on (cx, cy)."""
    left, _, right, _ = face.getbbox(text)
    _, top, _, bottom = face.getbbox('H')
    x, y = round(cx - (left + right) / 2), round(cy - (top + bottom) / 2)
    if shadow:
        draw.text((x + 1, y + 1), text, font=face, fill=shadow)
    draw.text((x, y), text, font=face, fill=fill,
              stroke_width=1 if outline else 0, stroke_fill=outline)


def blank(name: str) -> Image.Image:
    return Image.open(os.path.join(BLANKS, name + '.png')).convert('RGBA')


def nameplate(text):
    image = blank('nameplate')
    centred(ImageDraw.Draw(image), text, fitted(text, 12, 72), 52, 11,
            (255, 248, 235, 255), shadow=(20, 10, 10, 255))
    return image


def title_item(text):
    image = blank('title')
    draw, face = ImageDraw.Draw(image), fitted(text, 14, 134, 1)
    centred(draw, text, face, 104, 17, WHITE, outline=(100, 66, 48, 255))
    centred(draw, text, face, 104, 52, WHITE, outline=(159, 89, 41, 255))
    return image


def menu_lamp(lines):
    image = blank('lamp')
    draw = ImageDraw.Draw(image)
    size = min(fitted(line, 13, 78, 1).size for line in lines)
    for state in (0, 70):
        for i, line in enumerate(lines):
            y = 32 + (i - (len(lines) - 1) / 2) * 14
            centred(draw, line, font(size), 43, y + state, CREAM, outline=(89, 30, 8, 255))
    return image


def hint(background, text):
    image = blank(background)
    centred(ImageDraw.Draw(image), text, font(10), 61, 15, CREAM, outline=(96, 48, 24, 255))
    return image


def panel(background, lines):
    image = blank(background)
    draw = ImageDraw.Draw(image)
    size = min(fitted(line, {1: 15, 2: 14}.get(len(lines), 13), 300).size for line in lines)
    for i, line in enumerate(lines):
        y = 46 + (i - (len(lines) - 1) / 2) * (size + 6)
        centred(draw, line, font(size), 174, y, UMBER)
    return image


def dialog_button(text):
    image = Image.new('RGBA', (50, 36), OUTLINE[:3] + (0,))
    draw, face = ImageDraw.Draw(image), font(11)
    centred(draw, f'<{text}>', face, 25, 9, WHITE, outline=OUTLINE)
    centred(draw, text, face, 25, 27, OUTLINE)
    return image


def textures():
    """Yield (path below translations/graphics, finished image)."""
    common = 'sysmedia/sysimage/common/'
    menu = 'sysmedia/sysimage/sysmenu/'
    for name, text in NAMEPLATES.items():
        yield f'image/{name}.gim', nameplate(text)
    for name, text in TITLE_MENU.items():
        yield f'sysmedia/sysimage/title/{name}.gim', title_item(text)
    for name, lines in SYSTEM_MENU.items():
        yield f'{menu}{name}.gim', menu_lamp(lines)
    for name, (background, text) in HINTS.items():
        yield f'{menu}{name}.gim', hint(background, text)
    for name, lines in GOLD_BANNERS.items():
        yield f'{common}{name}.gim', panel('gold', lines)
    for name, lines in PURPLE_DIALOGS.items():
        yield f'{common}{name}.gim', panel('purple', lines)
    for name, text in DIALOG_BUTTONS.items():
        yield f'{common}{name}.gim', dialog_button(text)


def main():
    count = 0
    for path, image in textures():
        full = os.path.join(GRAPHICS, path)
        with open(full, 'rb') as f:
            template = f.read()
        with open(full, 'wb') as f:
            f.write(encode(image, template))
        count += 1
    print(f'Drew {count} textures.')


if __name__ == '__main__':
    main()
