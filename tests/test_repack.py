import json
import os
import re
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from tools.extract import extract_file
from tools.repack import repack_file

SCRIPT = (
    '; sample.ks\r\n\r\n[bgm file="a.wav"]\r\n'
    '[message window="kya" name="nam_lille.png" face="a.png" voice="lil_001.wav"]\r\n'
    '\t「長い台詞。[br]\r\n\t続き」\r\n[/message]\r\n\r\n'
    ';[message window="tog"]\r\n;\t没テキスト\r\n;[/message]\r\n'
    '[message window="tog"]\r\n\t地の文。\r\n;0114 メモ\r\n[/message]\r\n'
    '[select word="はい。" file="b.ks"]\r\n[stop]\r\n')


def make(tmp_path):
    p = tmp_path / 'sample.ks'
    p.write_bytes(SCRIPT.encode('cp932'))
    return str(p)


def test_untranslated_file_is_byte_identical(tmp_path):
    assert repack_file(make(tmp_path), {}, 'sample.ks') == SCRIPT


def test_extract_ignores_comments(tmp_path):
    recs = extract_file(make(tmp_path), str(tmp_path))
    assert [(r['line_num'], r['japanese']) for r in recs] == [
        (4, '「長い台詞。[br]\n\t続き」'), (12, '地の文。'), (16, 'はい。')]


def test_pages_become_blocks_and_voice_plays_once(tmp_path):
    out = repack_file(make(tmp_path), {
        'sample.ks:L4:msg': '"One."[page]"Two."',
        'sample.ks:L9:msg': 'must never appear',
        'sample.ks:L12:msg': 'Narration.',
        'sample.ks:L16:select': 'Yes.'}, 'sample.ks')
    assert out.count('voice=') == 1
    assert ('[message window="kya" name="nam_lille.png" face="a.png"]\r\n\t"Two."\r\n[/message]'
            in out)
    assert '[page]' not in out and 'must never appear' not in out
    assert ';\t没テキスト\r\n' in out
    assert '[select word="Yes." file="b.ks"]' in out
    assert out.count('[message') == out.count('[/message]')
    # Nothing but tags, comments and blank lines may sit outside a message.
    outside = re.sub(r'(?m)^\[message.*?^\[/message\]', '', out, flags=re.S)
    assert all(not l.strip() or l.lstrip()[0] in ';[' for l in outside.splitlines())


def test_shipped_database_is_clean():
    from tools.validate import validate_file
    root = os.path.join(os.path.dirname(__file__), '..', 'translations')
    total, valid, errors = validate_file(os.path.join(root, 'reviewed', 'master_translated.jsonl'))
    assert errors == []
    with open(os.path.join(root, 'source', 'scenario_all.jsonl'), encoding='utf-8') as f:
        assert total == valid == sum(1 for l in f if json.loads(l))
