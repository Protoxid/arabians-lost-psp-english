#!/usr/bin/env python3
"""
Dialogue-box layout engine for Arabians Lost (PSP).

One dialogue box ("page") holds 4 lines of 18 fixed-width cells. The game shows
consecutive [message]...[/message] blocks one click at a time, so a line that
needs more room is continued on another page instead of being cut short.

Markup stored in the master database:
    [br]     line break inside a page
    [page]   page break. Project-only: tools/repack.py turns it into a new
             [message] block, so it never reaches the game.

Text handed to layout() may also contain:
    //       forced line break (stat read-outs, menus)
    ||       forced page break
"""

import re
import unicodedata
from functools import lru_cache
from typing import List, NamedTuple, Optional, Tuple

LINE_WIDTH = 18          # cells per line at normal size
MAX_LINES = 4            # normal-size lines per page
PAGE = '[page]'
BR = '[br]'

# Every tag the engine is known to accept inside message text, with the width
# its substituted value may need. Anything else in [brackets] is a bug.
VALUE_TAGS = {
    '[firstname]': 7,    # name entry allows 7 characters
    '[debt]': 9, '[debt_prev]': 9, '[debt_add]': 9, '[interest]': 9,
    '[input]': 9, '[hp]': 4, '[sp]': 4,
}
FONT_OPEN = re.compile(r'\[f size="(\d+)"\]')
FONT_CLOSE = '[/f]'
TAG = re.compile(r'\[[^\[\]]*\]')

_ASCII = {
    '\u201c': '"', '\u201d': '"', '\u2018': "'", '\u2019': "'",
    '\u2014': '--', '\u2015': '--', '\u2013': '-', '\u2026': '...',
    '\u3000': ' ', '\u00a0': ' ', '\t': ' ', '\r': '', '\u301c': '~', '\uff5e': '~',
}


class LayoutError(ValueError):
    """The text cannot be laid out without breaking the box."""


class Atom(NamedTuple):
    """An unbreakable run of text."""
    text: str            # visible text plus value tags, no font tags
    scale: float         # font scale (1.0, 1.5, 2.0)
    glue: bool           # True when no space separates it from the previous atom
    brk: Optional[str]   # None, 'line' or 'page': forced break before this atom


def to_ascii(text: str) -> str:
    """Normalise typographic characters and accents to what the font handles."""
    for src, dst in _ASCII.items():
        text = text.replace(src, dst)
    out = []
    for ch in text:
        if ord(ch) > 127:
            base = unicodedata.normalize('NFD', ch)[0]
            ch = base if ord(base) < 128 else ch
        out.append(ch)
    return ''.join(out)


def cells(text: str) -> int:
    """Visible width in cells at normal size, ignoring font tags."""
    text = FONT_OPEN.sub('', text).replace(FONT_CLOSE, '')
    for tag, width in VALUE_TAGS.items():
        text = text.replace(tag, 'x' * width)
    return len(text)


def _atoms(text: str) -> List[Atom]:
    atoms: List[Atom] = []
    scale, glue, brk = 1.0, False, None
    for token in re.split(r'(\[f size="\d+"\]|\[/f\]|\s+|//|\|\|)', text):
        if not token:
            continue
        m = FONT_OPEN.fullmatch(token)
        if m:
            scale = int(m.group(1)) / 100
        elif token == FONT_CLOSE:
            scale = 1.0
        elif token == '//':
            glue, brk = False, 'line'
        elif token == '||':
            glue, brk = False, 'page'
        elif token.isspace():
            glue = False
        else:
            # A long compound may break after its hyphens.
            parts = re.findall(r'(?:[^-]|^-+|--+|-(?=\W|$))+-?', token) or [token]
            if ''.join(parts) != token or cells(token) <= 9:
                parts = [token]
            for part in parts:
                atoms.append(Atom(part, scale, glue, brk))
                glue, brk = True, None
        if not token.isspace() and token not in ('//', '||') \
                and not m and token != FONT_CLOSE:
            glue = True
    return atoms


@lru_cache(maxsize=65536)
def _width(text: str) -> int:
    return cells(text)


def _measure(line: List[Atom]) -> Tuple[float, float]:
    width = 0.0
    for i, a in enumerate(line):
        if i and not a.glue:
            width += min(a.scale, line[i - 1].scale)
        width += _width(a.text) * a.scale
    return width, max((a.scale for a in line), default=1.0)


def _can_break(atoms: List[Atom], i: int) -> bool:
    """May a line start at atom i?"""
    if not atoms[i].glue or atoms[i].brk:
        return True
    prev = atoms[i - 1].text
    return prev.endswith('-') and len(prev) > 2 and atoms[i].text[0].isalpha()


def _wrap(atoms: List[Atom]) -> Optional[List[List[Atom]]]:
    """Balanced wrap: fewest lines first, then the least ragged."""
    n = len(atoms)
    best: List[Optional[Tuple]] = [None] * (n + 1)
    best[n] = (0.0, 0.0, None)
    for i in range(n - 1, -1, -1):
        for j in range(i + 1, n + 1):
            if j > i + 1 and atoms[j - 1].brk:
                break
            width, height = _measure(atoms[i:j])
            if width > LINE_WIDTH:
                break
            if best[j] is None or (j < n and not _can_break(atoms, j)):
                continue
            slack = LINE_WIDTH - width
            cost = slack ** 2 * (0.4 if j == n else 1.0)
            if j < n and atoms[j].glue and not atoms[j].brk:
                cost += 60                       # break inside a compound
            cand = (best[j][0] + height, best[j][1] + cost, j)
            if best[i] is None or cand[:2] < best[i][:2]:
                best[i] = cand
    if best[0] is None:
        return None
    lines, i = [], 0
    while i < n:
        j = best[i][2]
        lines.append(atoms[i:j])
        i = j
    return lines


def _fits(atoms: List[Atom]) -> Optional[List[List[Atom]]]:
    lines = _wrap(atoms)
    if lines is None or sum(_measure(l)[1] for l in lines) > MAX_LINES:
        return None
    return lines


def _split_penalty(atoms: List[Atom], j: int) -> float:
    """How bad is it to turn the page before atom j?"""
    if atoms[j].brk == 'page':
        return 0
    prev = atoms[j - 1].text.rstrip('"\')')
    if re.search(r'[.!?~]$', prev) and not re.search(r'(^|\W)(Mr|Mrs|Ms|Dr)\.$', prev):
        return 0
    if re.search(r'(--|[;:])$', prev):
        return 40
    if prev.endswith(','):
        return 60
    if atoms[j].text.lower() in ('and', 'but', 'or', 'so', 'because', 'when',
                                 'if', 'that', 'which', 'who', 'to', 'while'):
        return 110
    return 200


def _with_quotes(atoms: List[Atom]) -> List[Atom]:
    atoms = list(atoms)
    atoms[0] = atoms[0]._replace(text='"' + atoms[0].text)
    atoms[-1] = atoms[-1]._replace(text=atoms[-1].text + '"')
    return atoms


def _paginate(atoms: List[Atom], quoted: bool) -> List[List[List[Atom]]]:
    """Fewest pages first, then the most natural page turns."""
    n = len(atoms)
    best: List[Optional[Tuple]] = [None] * (n + 1)
    best[n] = (0.0, None, None)
    for i in range(n - 1, -1, -1):
        misses = 0
        for j in range(i + 1, n + 1):
            if j > i + 1 and atoms[j - 1].brk == 'page':
                break
            if best[j] is None or (j < n and atoms[j].glue and not atoms[j].brk):
                continue
            chunk = _with_quotes(atoms[i:j]) if quoted else atoms[i:j]
            lines = _fits(chunk)
            if lines is None:
                misses += 1
                if misses > 2:       # adding words will not make it fit again
                    break
                continue
            used = sum(_measure(l)[1] for l in lines)
            cost = 300 + (MAX_LINES - used) ** 2 + best[j][0]
            if j < n:
                cost += _split_penalty(atoms, j)
            if not quoted and sum(a.text.count('"') for a in chunk) % 2:
                cost += 1000             # do not turn the page inside a quotation
            if best[i] is None or cost < best[i][0]:
                best[i] = (cost, j, lines)
    if best[0] is None:
        raise LayoutError('a word is wider than the dialogue box')
    pages, i = [], 0
    while i < n:
        pages.append(best[i][2])
        i = best[i][1]
    return pages


def _render(lines: List[List[Atom]]) -> str:
    out, scale = [], 1.0
    for li, line in enumerate(lines):
        for ai, atom in enumerate(line):
            sep = BR if (li and not ai) else ('' if atom.glue or not ai else ' ')
            if atom.scale != scale:
                if scale != 1.0:
                    out.append(FONT_CLOSE)
                out.append(sep)
                if atom.scale != 1.0:
                    out.append(f'[f size="{round(atom.scale * 100)}"]')
                scale = atom.scale
            else:
                out.append(sep)
            out.append(atom.text)
    if scale != 1.0:
        out.append(FONT_CLOSE)
    return ''.join(out)


def flatten(text: str) -> str:
    """Undo layout(): one line of prose, page breaks and wrapping removed."""
    text = re.sub(r'"' + re.escape(PAGE) + r'"', ' ', text)
    text = re.sub(r'(?<=\w)-\[br\](?=\w)', '-', text)
    text = text.replace(PAGE, ' ').replace(BR, ' ')
    return re.sub(r'\s+', ' ', text).strip()


def layout(text: str, quoted: bool = False) -> str:
    """
    Lay text out as one or more tidy pages. Never drops a word.

    quoted=True wraps the text in dialogue quotes; every page gets its own pair,
    matching the way the original brackets each box with its own marks.
    """
    text = to_ascii(text).replace(BR, ' ').replace(PAGE, '||').strip()
    for tag in TAG.findall(text):
        if tag not in VALUE_TAGS and tag != FONT_CLOSE and not FONT_OPEN.fullmatch(tag):
            raise LayoutError(f'unknown tag {tag}')
    if not text:
        raise LayoutError('empty text')
    atoms = _atoms(text)
    return PAGE.join(_render(p) for p in _paginate(atoms, quoted))
