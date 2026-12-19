#!/usr/bin/env python3
"""demo-krama-tui-reads-json.py — BUKTI LIVE: krama-tui membaca pasangan
ngoko-krama dari jv.wiktionary.json dan memakainya utk konversi.

Langkah:
 1. Buka jv.wiktionary.json ASLI, ambil pasangan pertama (by entry_id)
 2. Cetak pasangan itu — ambil LANGSUNG dari field 'ngoko' + 'krama' di JSON
 3. Bikin SRT mini yg isinya persis kata ngoko itu
 4. Jalankan convert_srt() milik krama-tui (fungsi yg sama dgn menu konversi)
 5. Cetak hasil sebelum/sesudah + assert setiap kata terganti ke krama JSON
"""
import importlib.util
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
_spec = importlib.util.spec_from_file_location('kt', Path(__file__).parent / 'krama-tui.py')
kt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(kt)

KAMUS = Path(__file__).parent.parent / 'public' / 'jv.wiktionary.json'

# 1+2: AMBIL PASANGAN LANGSUNG DARI JSON (bukan hardcoded!)
words = json.loads(KAMUS.read_text(encoding='utf-8'))['words']
picked = []
for w in sorted(words, key=lambda x: x['entry_id']):
    ng, kr = w.get('ngoko', '').strip(), w.get('krama', '').strip()
    fv = kt.norm_out(kr.split(',')[0].strip())
    if (ng and kr and ' ' not in ng and ' ' not in fv and ',' not in kr.split(',')[0]
            and len(ng) >= 3 and kt.norm_key(fv) != kt.norm_key(ng)
            and all(ng not in p[0] and p[0] not in ng for p in picked)):
        picked.append((ng, fv, w['entry_id']))
    if len(picked) == 8:
        break

print('STEP 1-2: pasangan diambil LANGSUNG dari jv.wiktionary.json (field ngoko + krama):')
for ng, fv, eid in picked:
    print(f'  entry_id={eid:<6} json bilang: {ng:<12} → {fv}')

# 3: bikin SRT mini — tiap cue isinya persis kata ngoko dari json
cues = []
for i, (ng, fv, _) in enumerate(picked, 1):
    cues.append(f'{i}\n00:00:{(i-1):02d},000 --> 00:00:{i:02d},000\n{ng.capitalize()}. {ng}.\n')
mini = Path('/tmp/demo-krama-mini.srt')
mini.write_text('\n'.join(cues), encoding='utf-8')
print(f'\nSTEP 3: SRT mini dibuat ({mini}) — isi cue = kata ngoko persis dari json di atas')

# 4: jalankan FUNGSI KONVERSI krama-tui (yang sama dipanggil menu [Konversi])
out = Path('/tmp/demo-krama-mini-krama.srt')
stats = kt.convert_srt(mini, KAMUS, out_path=out)
result = out.read_text(encoding='utf-8')
print(f'\nSTEP 4: convert_srt() krama-tui dijalankan → coverage {stats["rep_tokens"]}/{stats["total_tokens"]} token')

# 5: bukti per kata
print('\nSTEP 5: HASIL (sebelum → sesudah):')
ok = 0
for i, (ng, fv, _) in enumerate(picked):
    segs = result.split('\n\n')
    before = f'{ng.capitalize()}. {ng}.'
    after = ' '.join(segs[i].split('\n')[2:]).strip()
    got = kt.norm_out(after)
    good = got == f'{fv.capitalize()}. {fv}.'
    ok += good
    print(f'  {"✓" if good else "✗"} {before:<28} → {got}')
print(f'\n═══ {ok}/{len(picked)} kata ngoko dari json terkonversi ke krama json ═══')
sys.exit(0 if ok == len(picked) else 1)
