#!/usr/bin/env python3
"""
Import hand-edited lines into the master database.

    python tools/apply_edits.py edits.txt [more.txt ...]

One edit per line, as "<record>|<English>". <record> is a record id
(ac_ev1.ks:L14:msg) or its line number in master_translated.jsonl.
Write plain prose: wrapping, page breaks and quotation marks are added for you.
    //   force a line break          ||   force a new box
Lines starting with # are ignored. Edited records are marked "reviewed".
"""

import json
import os
import re
import sys
from typing import Dict, Iterable, List, Tuple

sys.path.insert(0, os.path.abspath('.'))
from tools.layout import LayoutError, layout
from tools.validate import is_spoken, validate_translation_entry

MASTER = 'translations/reviewed/master_translated.jsonl'


def format_edit(record: dict, text: str) -> str:
    if record['type'] == 'select':
        return text.strip()
    if is_spoken(record['japanese']):
        # Quotation marks inside speech become single quotes.
        return layout(re.sub(r'"(?![^\[]*\])', "'", text), quoted=True)
    return layout(text)


def apply(records: List[dict], lines: Iterable[str]) -> Tuple[int, List[str]]:
    by_id: Dict[str, dict] = {r['id']: r for r in records}
    done, problems = 0, []
    for raw in lines:
        raw = raw.strip()
        if not raw or raw.startswith('#'):
            continue
        key, sep, text = raw.partition('|')
        key = key.strip()
        rec = records[int(key) - 1] if key.isdigit() and 0 < int(key) <= len(records) \
            else by_id.get(key)
        if not sep or rec is None:
            problems.append(f'unknown record: {raw[:60]}')
            continue
        try:
            english = format_edit(rec, text)
        except LayoutError as e:
            problems.append(f"{key} {rec['id']}: {e}")
            continue
        errs = validate_translation_entry(rec['id'], rec['japanese'], english)
        if errs:
            problems.append(f"{key} {rec['id']}: {'; '.join(errs)} <- {text}")
            continue
        rec['english'] = english
        rec['translation_status'] = 'reviewed'
        done += 1
    return done, problems


def load(path: str = MASTER) -> List[dict]:
    with open(path, encoding='utf-8') as f:
        return [json.loads(l) for l in f if l.strip()]


def save(records: List[dict], path: str = MASTER) -> None:
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')


def main(paths: List[str]) -> int:
    if not paths:
        print(__doc__)
        return 2
    records = load()
    problems: List[str] = []
    total = 0
    for p in paths:
        with open(p, encoding='utf-8') as f:
            n, errs = apply(records, f)
        total += n
        problems += errs
    save(records)
    print(f'Applied {total} edits, {len(problems)} rejected.')
    for p in problems:
        print('  ', p)
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
