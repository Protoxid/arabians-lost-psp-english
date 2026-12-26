"""With no translations, every original script must repack byte for byte."""

import glob
import os
import sys

import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from tools.repack import repack_file

# Extracted game files are never committed, so this runs only after tools/extract.py.
SCENARIO = os.environ.get('ARABIANS_SCENARIO_DIR', 'extracted/data_cpk/scenario')


def test_roundtrip():
    scripts = glob.glob(os.path.join(SCENARIO, '**', '*.ks'), recursive=True)
    if not scripts:
        pytest.skip(f'no extracted scripts in {SCENARIO}')
    changed = []
    for path in scripts:
        rel = os.path.relpath(path, SCENARIO).replace('\\', '/')
        with open(path, 'rb') as f:
            original = f.read()
        if repack_file(path, {}, rel).encode('cp932') != original:
            changed.append(rel)
    assert not changed
