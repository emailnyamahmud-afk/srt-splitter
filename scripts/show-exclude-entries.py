#!/usr/bin/env python3
"""show-exclude-entries.py — Dump entry kamus ASLI utk 13 kata EXCLUDE (bukti
keputusan berbasis data kamus, bukan karangan AI)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import importlib.util
_spec = importlib.util.spec_from_file_location('kt', Path(__file__).parent / 'krama-tui.py')
kt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(kt)

KAMUS = Path(__file__).parent.parent / 'public' / 'jv.wiktionary.json'
words = json.loads(KAMUS.read_text(encoding='utf-8'))['words']

for ex in sorted(kt.EXCLUDE):
    entries = [w for w in words if w.get('ngoko', '').strip().lower() == ex]
    print(f'\n=== {ex} ===')
    for w in entries:
        print(f"  id={w['entry_id']}  krama='{w.get('krama','')}'  kelas='{w.get('kelas','')}'")
        print(f"    definisi : {w.get('definisi','')}")
        if w.get('terjemahan_indo'):
            print(f"    indo     : {w.get('terjemahan_indo','')}")
        print(f"    alasan EXCLUDE: {kt.EXCLUDE[ex]}")
