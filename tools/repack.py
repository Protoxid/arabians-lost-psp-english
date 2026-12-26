#!/usr/bin/env python3
"""
Scenario Script Repacker for Arabians Lost (PSP).
Replaces Japanese text in .ks files with English translations, ensuring 100% round-trip fidelity.
"""

import os
import sys
import re
import json
from typing import Dict, List, Optional

sys.path.insert(0, os.path.abspath('.'))
from tools.layout import PAGE


def render_message(open_line: str, close_line: str, english: str, eol: str) -> List[str]:
    """
    Script lines for one translated message. Text with several pages becomes
    several consecutive [message] blocks, which the game shows one click at a
    time. Only the first keeps the voice clip, so it plays once.
    """
    out: List[str] = []
    pages = english.split(PAGE)
    continued = re.sub(r'\s+voice=("[^"]*"|\'[^\']*\'|[^\s\]]+)', '', open_line)
    for n, page in enumerate(pages):
        out.append(open_line if n == 0 else continued)
        out.extend(f"\t{line}{eol}" for line in page.split('\n'))
        if n == len(pages) - 1:
            out.append(close_line)
        else:
            out.extend((f"[/message]{eol}", eol))
    return out


def repack_file(orig_fpath: str, translations_by_id: Dict[str, str], rel_path: str) -> str:
    # Use newline='' to preserve original CRLF line endings byte-identically
    with open(orig_fpath, 'r', encoding='cp932', newline='') as fp:
        lines = fp.readlines()
        
    out_lines = []
    in_message = False
    current_msg_id = None
    open_line = ''
    msg_lines = []
    
    for line_idx, line in enumerate(lines, 1):
        # Keep original line ending
        has_crlf = line.endswith('\r\n')
        line_ending = '\r\n' if has_crlf else '\n'
        line_clean = line.rstrip('\r\n')
        line_s = line_clean.strip()

        # Comments, including disabled dialogue blocks, pass through untouched.
        if line_s.startswith(';'):
            (msg_lines if in_message else out_lines).append(line)
            continue

        # Check select tag
        if '[select' in line_s:
            rec_id = f"{rel_path}:L{line_idx}:select"
            if rec_id in translations_by_id and translations_by_id[rec_id]:
                eng_word = translations_by_id[rec_id]
                new_line = re.sub(r'word=("[^"]*"|\'[^\']*\')', lambda _: f'word="{eng_word}"', line_clean)
                out_lines.append(new_line + line_ending)
            else:
                out_lines.append(line)
            continue
            
        # Check message opening tag
        if '[message' in line_s and not in_message:
            in_message = True
            current_msg_id = f"{rel_path}:L{line_idx}:msg"
            msg_lines = []
            open_line = line
            continue
            
        # Check message closing tag
        if '[/message]' in line_s and in_message:
            in_message = False
            # Check if translation exists
            eng_text = translations_by_id.get(current_msg_id)
            if eng_text:
                out_lines.extend(render_message(open_line, line, eng_text, line_ending))
            else:
                # Keep original lines untouched
                out_lines.extend([open_line, *msg_lines, line])
            current_msg_id = None
            msg_lines = []
            continue
            
        if in_message:
            msg_lines.append(line)
        else:
            out_lines.append(line)

    if in_message:  # never closed: keep the block exactly as it was
        out_lines.extend([open_line, *msg_lines])

    return ''.join(out_lines)

def repack_all(scenario_dir: str, translations_jsonl: Optional[str], output_dir: str):
    translations = {}
    if translations_jsonl and os.path.exists(translations_jsonl):
        with open(translations_jsonl, 'r', encoding='utf-8') as f:
            for line in f:
                if not line.strip(): continue
                rec = json.loads(line)
                if rec.get('english'):
                    translations[rec['id']] = rec['english']
                    
    print(f"Loaded {len(translations)} active translations")
    import glob
    ks_files = glob.glob(os.path.join(scenario_dir, '**', '*.ks'), recursive=True)
    os.makedirs(output_dir, exist_ok=True)
    
    for fpath in ks_files:
        rel = os.path.relpath(fpath, scenario_dir).replace('\\', '/')
        out_path = os.path.join(output_dir, rel.replace('/', os.sep))
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        repacked_content = repack_file(fpath, translations, rel)
        with open(out_path, 'w', encoding='cp932', newline='') as out_f:
            out_f.write(repacked_content)

if __name__ == '__main__':
    scenario_in = 'extracted/data_cpk/scenario'
    trans_file = 'translations/reviewed/master_translated.jsonl'
    out_dir = 'build/scenario'
    repack_all(scenario_in, trans_file, out_dir)
