#!/usr/bin/env python3
"""coverage-impact.py — Proyeksi dampak 'lengkapi bertahap': kalau top-N kata
tanpa pasangan ditambah ke json, coverage konversi SRT naik berapa?"""
import importlib.util
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
_spec = importlib.util.spec_from_file_location('kt', Path(__file__).parent / 'krama-tui.py')
kt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(kt)

KAMUS = Path(__file__).parent.parent / 'public' / 'jv.wiktionary.json'
SRT = Path(__file__).parent.parent / 'upload' / 'S12 5 Tentara Modern di Dinasty Song new.en.jw.srt'

stats = kt.convert_srt(SRT, KAMUS, out_path=Path('/dev/null'))
base = stats['rep_tokens']
total = stats['total_tokens']
no_pair = stats['no_pair']

print(f'SRT tes: {SRT.name}')
print(f'Sekarang : {base}/{total} = {base/total*100:.1f}% ter-convert ({len(no_pair)} kata unik belum ada pasangan)')
print()
print(f'{"N kata ditambah":<18}{"freq kumulatif":<16}{"proyeksi coverage":<20}')
for n in (10, 20, 30, 50, 100):
    s = sum(c for _, c in no_pair[:n])
    cov = (base + s) / total * 100
    print(f'  top {n:<13} +{s:<14}{cov:.1f}%')
print()
print('Top 20 (perhatikan: zhao/lin/chen/haochuan = nama orang, skip):')
for t, c in no_pair[:20]:
    print(f'  {t:<14}{c}×')
