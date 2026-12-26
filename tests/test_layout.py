import os
import random
import re
import sys

import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from tools.apply_edits import apply
from tools.layout import PAGE, LayoutError, flatten, layout
from tools.validate import is_spoken, validate_translation_entry

LONG = ("I have no objection to your being a perfectly ordinary girl, but in this "
        "country an ordinary girl still needs to know how to pick a lock, and yours "
        "has been jammed for the last ten minutes.")


def words(text):
    text = re.sub(r'\[/?f[^\]]*\]', '', text)
    return re.sub(r'["\s]', '', flatten(text))


@pytest.mark.parametrize('quoted', [True, False])
def test_long_text_is_paged_not_cut(quoted):
    out = layout(LONG, quoted)
    assert PAGE in out
    assert words(out) == words(LONG)
    jp = '「長い」' if quoted else '長い'
    assert validate_translation_entry('x:msg', jp, out) == []


def test_random_prose_always_fits_and_keeps_every_word():
    rng = random.Random(1)
    vocab = ('a', 'princess', 'well-mannered', 'Gilkhatar', 'oh,', 'wait...', 'no!',
             '[firstname]', 'so', 'it', 'is', 'assassination', "Lyle's", 'heart-stopping')
    for _ in range(150):
        text = ' '.join(rng.choice(vocab) for _ in range(rng.randint(1, 45))) + '.'
        for quoted in (True, False):
            out = layout(text, quoted)
            assert words(out) == words(text)
            errs = validate_translation_entry('x:msg', '「あ」' if quoted else 'あ', out)
            assert errs == [], (text, out)


def test_enlarged_text_takes_more_room():
    out = layout('[f size="150"]I absolutely refuse to do it![/f]')
    for page in out.split(PAGE):
        assert page.count('[f size="150"]') == page.count('[/f]') == 1
    assert validate_translation_entry('x:msg', '[f size="150"]嫌！[/f]', out) == []


def test_unknown_tag_and_overlong_word_are_rejected():
    with pytest.raises(LayoutError):
        layout('Dealt 10 damage to [Monster].')
    with pytest.raises(LayoutError):
        layout('A' * 19)


def test_forced_breaks():
    assert layout('HP: [hp]//SP: [sp]') == 'HP: [hp][br]SP: [sp]'
    assert layout('One.||Two.', True) == '"One."[page]"Two."'


@pytest.mark.parametrize('jp,spoken', [
    ('「あ」', True), ('[f size="150"]「あ」[/f]', True), ('「『あ』」', True),
    ('あ', False), ('「あ」と言った。', False), ('「あ」「い」', False)])
def test_is_spoken(jp, spoken):
    assert is_spoken(jp) is spoken


@pytest.mark.parametrize('jp,en', [
    ('「あ」', 'No quotes.'), ('あ', 'Cut off because'), ('あ', 'Fior- entnaguria.'),
    ('あ', 'Hit [Monster]!'), ('あ', '[f size="150"]Huh?[/- f]'), ('あ', 'Ms. Chaika.'),
    ('あ', 'This line is too wide.'), ('[f size="150"]あ[/f]', 'Quiet.'),
    ('あ', 'a[br]b[br]c[br]d[br]e.')])
def test_linter_catches_known_defects(jp, en):
    assert validate_translation_entry('x:msg', jp, en)


@pytest.mark.parametrize('en,ok', [
    ('Invite Curtis anyway.', True), ('Go to the[br]room.', False),
    ("Don't go.", False), ('This is far too long a choice.', False)])
def test_choices(en, ok):
    assert (validate_translation_entry('x:select', '行く。', en) == []) is ok


def test_apply_edits_rejects_bad_lines_and_keeps_old_text():
    recs = [{'id': 'a.ks:L1:msg', 'type': 'message', 'japanese': '「あ」',
             'english': '"Old."', 'translation_status': 'localized'}]
    n, problems = apply(recs, ['# note', '1|See Chaika.', 'zzz|Hi.', '1|New line.'])
    assert (n, len(problems)) == (1, 2)
    assert recs[0]['english'] == '"New line."'
    assert recs[0]['translation_status'] == 'reviewed'
