#!/usr/bin/env python3
"""Rebuild translations/translation_memory.json from the master database.

When one Japanese line has several translations, a hand-reviewed one wins, then
the most common.  Run it after a round of edits:

    python tools/rebuild_tm.py
"""

import json
import os
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.abspath('.'))
from tools.apply_edits import load

TM_PATH = 'translations/translation_memory.json'


def build(records) -> dict:
    choices = defaultdict(Counter)
    for r in records:
        if r.get('english') and r['type'] == 'message':
            weight = 1000 if r.get('translation_status') == 'reviewed' else 1
            choices[r['japanese'].strip()][r['english']] += weight
    return {japanese: found.most_common(1)[0][0] for japanese, found in choices.items()}


if __name__ == '__main__':
    memory = build(load())
    with open(TM_PATH, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(memory, f, ensure_ascii=False, indent=2)
        f.write('\n')
    print(f'Wrote {len(memory)} entries to {TM_PATH}.')
