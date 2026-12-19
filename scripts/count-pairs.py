#!/usr/bin/env python3
"""count-pairs.py — Rekonsiliasi jumlah pasangan ngoko-krama di jv.wiktionary.json.

User claim: harusnya 2164. krama-tui Info kamus: 1720 single + 108 multi = 1828.
Bedanya apa? Hitung semua lapisan: entry raw vs kata unik (case/diacritik).
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import importlib.util
_spec = importlib.util.spec_from_file_location('kt', Path(__file__).parent / 'krama-tui.py')
kt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(kt)

KAMUS = Path(__file__).parent.parent / 'public' / 'jv.wiktionary.json'
words = json.loads(KAMUS.read_text(encoding='utf-8'))['words']

print(f'Total entry (semua baris JSON)          : {len(words)}')

# 1) ENTRY RAW dgn kedua field terisi
both = [w for w in words if w.get('ngoko', '').strip() and w.get('krama', '').strip()]
print(f'Entry dgn ngoko+krama terisi (raw)      : {len(both)}')

# 2) kata unik — lowercase apa adanya (diakritik beda = beda kata)
raw_low = {w['ngoko'].strip().lower() for w in both}
print(f'Kata unik lowercase (diakritik asli)    : {len(raw_low)}')

# 3) kata unik — norm_key (ê/è/é → e, seperti konversi)
norm = {kt.norm_key(w['ngoko']) for w in both}
print(f'Kata unik ternormalisasi ê/è/é→e        : {len(norm)}')

# 4) pasangan yang dipakai krama-tui (single + multi, SETELAH EXCLUDE dibuang)
ps, pm, dup = kt.load_pairs(KAMUS)
print(f'krama-tui pairs_single + pairs_multi    : {len(ps)} + {len(pm)} = {len(ps) + len(pm)}')

# 5) EXCLUDE yang punya pasangan (dibuang dari 4)
ex_with_pair = [e for e in kt.EXCLUDE if kt.norm_key(e) in norm]
print(f'EXCLUDE dgn pasangan (dibuang dr no.4)  : {len(ex_with_pair)}  -> {", ".join(sorted(ex_with_pair))}')

# 6) multi-entry: entry raw berapa kata duplikat ngoko yang sama
from collections import Counter
c_raw = Counter(w['ngoko'].strip().lower() for w in both)
n_dup_words = sum(1 for v in c_raw.values() if v > 1)
n_dup_entries = sum(v - 1 for v in c_raw.values() if v > 1)
print(f'Kata dgn >1 entry (varian)              : {n_dup_words} kata, {n_dup_entries} entry ekstra')

# 7) diakritik: kata yang setelah norm jadi sama (collapse)
c_norm = Counter(kt.norm_key(w['ngoko']) for w in both)
n_collapsed = sum(v - 1 for v in c_norm.values() if v > 1)
print(f'Entry ekstra krn diakritik collapse     : {n_collapsed}')

# 8) REKONSILIASI (rantai benar): raw -> unik low -> unik norm -> dipakai
print(f'\nREKONSILIASI (rantai benar):')
print(f'  {len(both)} entry raw')
print(f'  - {n_dup_entries} entry ekstra (kata sama >1 entry → first-variant/OVERRIDE pilih 1)')
print(f'  = {len(raw_low)} kata unik lowercase (diakritik asli)')
print(f'  - {len(raw_low) - len(norm)} collapse diakritik (ê/è/é → e)')
print(f'  = {len(norm)} kata unik ternormalisasi')
print(f'  - {len(ex_with_pair)} EXCLUDE (ada pasangan, dibuang by design)')
print(f'  = {len(ps) + len(pm)} pasangan unik DIPAKAI krama-tui ✓')

# 9) KANDIDAT kriteria = 2164 (carilah mana yg cocok)
same_word = [w for w in both if kt.norm_key(w['krama'].split(',')[0]) == kt.norm_key(w['ngoko'])]
uniq_pairs_rawlow = {(w['ngoko'].strip().lower(), w['krama'].strip().lower()) for w in both}
uniq_pairs_norm = {(kt.norm_key(w['ngoko']), kt.norm_key(w['krama'].split(',')[0])) for w in both}
uniq_krama_fv = {kt.norm_key(w['krama'].split(',')[0]) for w in both}
print(f'\nKANDIDAT angka 2164:')
print(f'  entry dgn krama == ngoko (pasangan no-op)      : {len(same_word)}  (raw {len(both)} - ini = {len(both) - len(same_word)})')
print(f'  pasangan unik (ngoko,krama) lowercase apa adanya: {len(uniq_pairs_rawlow)}')
print(f'  pasangan unik (norm, norm first-variant)       : {len(uniq_pairs_norm)}')
print(f'  krama unik (norm first-variant)                : {len(uniq_krama_fv)}')
print(f'  kata unik ternormalisasi TANPA EXCLUDE         : {len(norm) - len(ex_with_pair)}')

# cek user claim 2164
print(f'\nUser claim 2164: {"COCOK dgn entry raw" if len(both) == 2164 else "TIDAK cocok — selisih " + str(len(both) - 2164)}')

# top contoh multi-entry
print('\nContoh kata multi-entry (10):')
shown = 0
for k, v in c_raw.most_common():
    if v > 1 and shown < 10:
        kr = [w['krama'] for w in both if w['ngoko'].strip().lower() == k]
        print(f'  {k:<14} {v} entry → {kr}')
        shown += 1
