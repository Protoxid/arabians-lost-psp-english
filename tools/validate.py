#!/usr/bin/env python3
"""
Linter for translated dialogue and choice records.

Errors are things that display wrongly or can confuse the script engine:
unencodable characters, unknown or unbalanced tags, overfull boxes, missing
quotation marks, untidy fragments, off-glossary names.

    python tools/validate.py translations/reviewed/master_translated.jsonl
"""

import json
import re
import sys
from collections import Counter
from typing import List, Optional, Tuple

import os
sys.path.insert(0, os.path.abspath('.'))
from tools.layout import (BR, FONT_CLOSE, FONT_OPEN, LINE_WIDTH, MAX_LINES, PAGE,
                          TAG, VALUE_TAGS, cells, flatten)

# Choice buttons have no wrapping of their own and [br] cannot live inside a tag
# attribute. The longest original choice is 21 characters.
MAX_CHOICE = 21

# Misspellings that earlier drafts used, mapped to the glossary form.
NAME_VARIANTS = {
    'Cejka': ('Cheika', 'Chaika', 'Cheyka', 'Chayka', 'Chieka'),
    'Lyle': ('Ryle', 'Lille', 'Lile', 'Raile'),
    'Sluman': ('Surman', 'Thurman', 'Suleiman', 'Slumann', 'Slooman'),
    'Tyrone': ('Tyron', 'Tylon', 'Tairon'),
    'Bale': ('Veil', 'Beil', 'Beyl'),
    'Sink': ('Sinc', 'Synk', 'Sync', 'Shink'),
    'Meisen': ('Meissen', 'Maisen', 'Mycen', 'Mysen', 'Maizen'),
    'Hildegarde': ('Hildegard', 'Hildegald'),
    'Michael': ('Mihael', 'Mikhael', 'Mikhail', 'Mihail'),
    'Maze': ('Maize', 'Mayes', 'Meiz', 'Mays', 'Maise', 'Meize'),
    'Joshua': ('Yoshua', 'Josua'),
    'Totam': ('Totem', 'Totum', 'Tautam', 'Tortam'),
    'Elza': ('Elsa',),
    'Camilla': ('Camila', 'Kamila', 'Kamilla'),
    'Lastia': ('Rustia', 'Rastia', 'Lustia'),
    'Gardin': ('Gardine', 'Gaudin'),
    'Almeida': ('Almeda', 'Alameda', 'Armeda'),
    'Roberto': ('Robert',),
    'Karakush': ('Karakushu', 'Karakshu'),
    'Runevinas': ('Runebinas', 'Lunvinas'),
    'Lyzeshex': ('Ryzeshex', 'Raizeshex'),
    'Eugene': ('Eugine',),
    'Simon': ('Simoon', 'Shimon'),
    'Aileen': ('Eileen', 'Irene'),
}
_BAD_NAMES = {bad: good for good, bads in NAME_VARIANTS.items() for bad in bads}
_BAD_NAME = re.compile(r'\b(' + '|'.join(_BAD_NAMES) + r')\b')


def _line_metrics(page: str) -> List[Tuple[float, float]]:
    """(width, height) of every line on a page, following font tags."""
    scale, out = 1.0, []
    for line in page.split(BR):
        width = 0.0
        height = 0.0
        for part in re.split(r'(\[f size="\d+"\]|\[/f\])', line):
            m = FONT_OPEN.fullmatch(part)
            if m:
                scale = int(m.group(1)) / 100
            elif part == FONT_CLOSE:
                scale = 1.0
            elif part:
                width += cells(part) * scale
                height = max(height, scale)
        out.append((width, height or 1.0))
    return out


def is_spoken(japanese: str) -> bool:
    """True when the whole source box is one quoted utterance."""
    text = re.sub(r'\[/?f[^\]]*\]|\s', '', japanese)
    if not (text.startswith('「') and text.endswith('」')):
        return False
    depth = 0
    for i, ch in enumerate(text):
        depth += (ch == '「') - (ch == '」')
        if depth == 0 and i < len(text) - 1:
            return False
    return True


def validate_choice(en: str) -> List[str]:
    errors = []
    if TAG.search(en) or '"' in en or "'" in en:
        errors.append('Choice text must not contain tags or quotation marks')
    if len(en) > MAX_CHOICE:
        errors.append(f'Choice too long ({len(en)} > {MAX_CHOICE})')
    return errors


def validate_translation_entry(entry_id: str, jp_text: str, en_text: str) -> List[str]:
    if not en_text or not en_text.strip():
        return ['Empty translation']
    errors = []

    try:
        en_text.encode('cp932')
    except UnicodeEncodeError as e:
        errors.append(f'Contains non-CP932 character: {e.object[e.start:e.end]!r}')
    if re.search(r'[\u3040-\u30ff\u4e00-\u9fff]', en_text):
        errors.append('Contains untranslated Japanese')

    if entry_id.endswith(':select'):
        return errors + validate_choice(en_text)

    # Tags
    allowed = {BR, PAGE, FONT_CLOSE, *VALUE_TAGS}
    for tag in TAG.findall(en_text):
        if tag not in allowed and not FONT_OPEN.fullmatch(tag):
            errors.append(f'Unknown tag {tag}')
    for tok in set(TAG.findall(jp_text)) & set(VALUE_TAGS):
        if tok not in en_text:
            errors.append(f"Missing required token '{tok}' from source text")
    if FONT_OPEN.search(jp_text) and not FONT_OPEN.search(en_text):
        errors.append('Lost the font-size emphasis of the source text')
    if re.search(r'[\[\]]', TAG.sub('', en_text)):
        errors.append('Stray bracket')

    spoken = is_spoken(jp_text)
    for n, page in enumerate(en_text.split(PAGE), 1):
        where = f'Page {n}: ' if PAGE in en_text else ''
        plain = TAG.sub(lambda m: m.group(0) if m.group(0) in VALUE_TAGS else '', page)
        if len(FONT_OPEN.findall(page)) != page.count(FONT_CLOSE):
            errors.append(where + 'Unbalanced font tags')
        metrics = _line_metrics(page)
        if sum(h for _, h in metrics) > MAX_LINES:
            errors.append(where + f'Exceeds the box height ({len(metrics)} lines)')
        for i, (width, _) in enumerate(metrics, 1):
            if width > LINE_WIDTH:
                errors.append(where + f'Line {i} exceeds {LINE_WIDTH} cells ({width:g})')
        if any(l != l.strip() or not l for l in
               (FONT_OPEN.sub('', x).replace(FONT_CLOSE, '') for x in page.split(BR))):
            errors.append(where + 'Blank line or stray space at a line edge')
        if plain.count('"') % 2:
            errors.append(where + 'Unbalanced double quotes')
        if spoken and not (plain.startswith('"') and plain.endswith('"')):
            errors.append(where + 'Spoken line without quotation marks')

    text = TAG.sub(lambda m: m.group(0) if m.group(0) in VALUE_TAGS else '', flatten(en_text))
    if re.search(r'\w- \w', text):
        errors.append('Word sliced by a hyphen')
    if re.search(r'  | [,.!?;:](?!\.)', text):
        errors.append('Stray space')
    if not re.search(r'[.!?~\-:)"\'>\]\u2605\u3011*\d]$', text):
        errors.append('Ends without punctuation (possibly cut off)')
    for bad in _BAD_NAME.findall(text):
        errors.append(f"Off-glossary name '{bad}' (use {_BAD_NAMES[bad]})")
    return errors


def validate_file(jsonl_path: str) -> Tuple[int, int, List[str]]:
    total = valid = 0
    all_errors = []
    with open(jsonl_path, 'r', encoding='utf-8') as f:
        for line in f:
            if not line.strip():
                continue
            d = json.loads(line)
            total += 1
            errs = validate_translation_entry(d['id'], d['japanese'], d.get('english') or '')
            valid += not errs
            all_errors += [f"[{d['id']}] {e}" for e in errs]
    return total, valid, all_errors


def main(argv: Optional[List[str]] = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        print('Usage: python tools/validate.py <path_to_jsonl> [max_shown]')
        return 2
    tot, val, errs = validate_file(argv[0])
    print(f'Validated {tot} records: {val} valid, {len(errs)} issues found.')
    kinds = Counter(re.sub(r"Page \d+: |\(.*?\)|'.*?'|\[(?!\w+\.ks).*?\]|\d+", '',
                           e.split('] ', 1)[1]).strip() for e in errs)
    for kind, n in kinds.most_common():
        print(f'  {n:6}  {kind}')
    for e in errs[:int(argv[1]) if len(argv) > 1 else 20]:
        print('  ', e)
    return 1 if errs else 0


if __name__ == '__main__':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
    sys.exit(main())
