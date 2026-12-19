#!/usr/bin/env python3
"""test-krama-tui.py — sandbox test utk krama-tui.py (TUI #22).

Test core functions (non-interactive):
  1. find_kamus() ketemu jv.wiktionary.json di repo
  2. load_pairs counts = hasil CLI (1720 single + 108 multi)
  3. convert_srt di SRT upload = hasil CLI (9145/23677 = 38.6%, 384 unik, ts identik)
  4. EXCLUDE preserve + OVERRIDE jalan (mikir->menggalih)
  5. add_pair: new / exists / fill-empty / replace / append + backup .bak
  6. laporan .md ke-tulis
"""
import importlib.util
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

SCRIPTS = Path(__file__).parent
sys.path.insert(0, str(SCRIPTS))

# krama-tui.py pakai dash → import via importlib
_spec = importlib.util.spec_from_file_location('krama_tui', SCRIPTS / 'krama-tui.py')
kt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(kt)

REPO = SCRIPTS.parent
KAMUS = REPO / 'public' / 'jv.wiktionary.json'
SRT = REPO / 'upload' / 'S12 5 Tentara Modern di Dinasty Song new.en.jw.srt'

passed, failed = 0, 0


def check(name, cond, detail=''):
    global passed, failed
    if cond:
        passed += 1
        print(f'  ✓ {name} {detail}')
    else:
        failed += 1
        print(f'  ✗ {name} {detail}')


print('=== TEST 1: find_kamus ===')
kamus = kt.find_kamus()
check('find_kamus', kamus is not None and kamus.exists(), f'-> {kamus}')

print('\n=== TEST 2: load_pairs ===')
ps, pm, dup = kt.load_pairs(kamus)
check('pairs_single', len(ps) == 1720, f'-> {len(ps)} (expect 1720)')
check('pairs_multi', len(pm) == 108, f'-> {len(pm)} (expect 108)')

print('\n=== TEST 3: convert_srt di SRT upload ===')
tmp = Path(tempfile.mkdtemp(prefix='krama-test-'))
out_srt = tmp / 'out-krama.srt'
stats = kt.convert_srt(SRT, KAMUS, out_path=out_srt)
check('cues', stats['cues'] == 5014, f'-> {stats["cues"]}')
check('rep_tokens', stats['rep_tokens'] == 9145, f'-> {stats["rep_tokens"]} (expect 9145)')
check('total_tokens', stats['total_tokens'] == 23677, f'-> {stats["total_tokens"]}')
check('unique_replaced', stats['unique_replaced'] == 384, f'-> {stats["unique_replaced"]}')
check('timestamps identik', stats['ts_ok'], '')
check('output file ada', out_srt.exists() and out_srt.stat().st_size > 0, f'-> {out_srt.stat().st_size} B')

print('\n=== TEST 4: EXCLUDE preserve + OVERRIDE ===')
out_text = out_srt.read_text(encoding='utf-8').lower()
ok_ex = True
for w in ('jaran', 'lebu', 'nyilih', 'malam', 'kandha', 'cathetan', 'enom', 'klamben', 'nyeret', 'ngetok'):
    b = len(re.findall(rf'(?<![a-zA-Z]){w}(?![a-zA-Z])', SRT.read_text(encoding='utf-8-sig').lower()))
    a = len(re.findall(rf'(?<![a-zA-Z]){w}(?![a-zA-Z])', out_text))
    if b != a:
        ok_ex = False
        print(f'    ✗ EXCLUDE {w}: before={b} after={a}')
check('13 EXCLUDE preserve', ok_ex, '(10 sample dicek)')
check('OVERRIDE mikir->menggalih', len(re.findall(r'(?<![a-zA-Z])menggalih(?![a-zA-Z])', out_text)) == 34,
      f'-> {len(re.findall(r"(?<![a-zA-Z])menggalih(?![a-zA-Z])", out_text))}x')
check('normalisasi ê', out_text.count('ê') == 0 and out_text.count('è') == 0, '')
check('casing preserve (Aja->Ampun)', 'Ampun ngantos' in out_srt.read_text(encoding='utf-8'), '')

print('\n=== TEST 5: laporan .md ===')
rep = kt.write_report(stats, SRT, KAMUS)
check('laporan ada', rep.exists() and rep.stat().st_size > 1000, f'-> {rep.stat().st_size} B')
rep_text = rep.read_text(encoding='utf-8')
check('laporan no-pair top 100', 'top 100' in rep_text and rep_text.count('\n| ') > 40, '')

import io
from contextlib import redirect_stdout
buf = io.StringIO()
with redirect_stdout(buf):
    kt.print_no_pair_table(stats['no_pair'], n=100)
n_rows = buf.getvalue().count(chr(10))
check('tabel no-pair 100 (5 kolom)', 'Top 100' in buf.getvalue() and n_rows >= 21, f'-> {n_rows} baris terminal')
buf2 = io.StringIO()
with redirect_stdout(buf2):
    kt.print_no_pair_table([], n=100)
check('tabel kosong friendly', 'sudah ada pasangan' in buf2.getvalue(), '')

print('\n=== TEST 6: add_pair (temp JSON copy) ===')
tmp_json = tmp / 'jv.test.json'
shutil.copy2(KAMUS, tmp_json)
# 6a: entry baru
ok, action, _ = kt.add_pair(tmp_json, 'testngoko1', 'testkrama1', kelas='tmp', definisi='tes unit')
data = json.loads(tmp_json.read_text(encoding='utf-8'))
new_id = max(w['entry_id'] for w in data['words'])
added = [w for w in data['words'] if w.get('ngoko', '') == 'testngoko1']
check('add new', ok and action == 'new' and len(added) == 1, f'-> action={action}')
check('entry_id = max+1', added and added[0]['entry_id'] == new_id and added[0]['entry_id'] > 44585, f'-> id={new_id}')
check('schema fields', added and all(k in added[0] for k in ('word', 'aksara', 'kelas', 'definisi', 'terjemahan_indo', 'ngoko', 'krama', 'keterangan', 'entry_id')), '')
baks = list(tmp.glob('*.bak-*'))
check('backup .bak dibuat', len(baks) >= 1, f'-> {len(baks)} backup')

# 6b: dup → exists
ok2, action2, ex2 = kt.add_pair(tmp_json, 'testngoko1', 'testkrama1')
check('dup → exists', (not ok2) and action2 == 'exists' and len(ex2) == 1, f'-> action={action2}')

# 6c: fill-empty (entry krama kosong)
data['words'].append({'entry_id': new_id + 1, 'word': 'testngoko2', 'ngoko': 'testngoko2', 'krama': '', 'kelas': '', 'definisi': '', 'terjemahan_indo': '', 'aksara': '', 'keterangan': ''})
tmp_json.write_text(json.dumps(data, ensure_ascii=False), encoding='utf-8')
ok3, action3, _ = kt.add_pair(tmp_json, 'testngoko2', 'testkrama2')
data3 = json.loads(tmp_json.read_text(encoding='utf-8'))
filled = [w for w in data3['words'] if w.get('ngoko', '') == 'testngoko2']
check('fill-empty', ok3 and action3 == 'fill-empty' and len(filled) == 1 and filled[0]['krama'] == 'testkrama2', f'-> action={action3}')

# 6d: replace
ok4, action4, _ = kt.add_pair(tmp_json, 'testngoko2', 'testkramaREPLACED', mode='replace')
data4 = json.loads(tmp_json.read_text(encoding='utf-8'))
repl = [w for w in data4['words'] if w.get('ngoko', '') == 'testngoko2']
check('replace', ok4 and action4 == 'replace' and all(w['krama'] == 'testkramaREPLACED' for w in repl), f'-> action={action4}')

# 6e: append
n_before = len(data4['words'])
ok5, action5, _ = kt.add_pair(tmp_json, 'testngoko2', 'testkramaAPPEND', mode='append')
data5 = json.loads(tmp_json.read_text(encoding='utf-8'))
check('append', ok5 and action5 == 'new' and len(data5['words']) == n_before + 1, f'-> action={action5}')

# 6f: pair baru langsung kepakai di load_pairs
ps6, pm6, _ = kt.load_pairs(tmp_json)
# testngoko1 = 1 entry; testngoko2 = 2 entry (replace id kecil + append id besar)
# → lowest entry_id menang (aturan first-variant) = testkramaREPLACED
check('pair baru kepakai di load_pairs', ps6.get('testngoko1') == 'testkrama1' and ps6.get('testngoko2') == 'testkramaREPLACED',
      f'-> testngoko1={ps6.get("testngoko1")} testngoko2={ps6.get("testngoko2")} (lowest id menang, append = varian kedua)')

# 6g: backup prune — sisain 5 terbaru
for i in range(7):
    (tmp / f'{tmp_json.name}.bak-old{i:02d}').write_text('{}', encoding='utf-8')
ok7, _, _ = kt.add_pair(tmp_json, 'testngoko1', 'testkrama1', mode='append')
baks_now = sorted(tmp.glob('*.bak-*'))
check('backup prune (max 5)', ok7 and len(baks_now) == 5, f'-> {len(baks_now)} backup tersisa (expect 5, yg old* kebuang)')

print('\n=== TEST 7: normalize_drag_path (drag Finder) ===')
p = kt.normalize_drag_path("'/Volumes/HDD/Dubbing/input/S12 5 file jw.srt'")
check('strip quotes + spaces', str(p) == '/Volumes/HDD/Dubbing/input/S12 5 file jw.srt', f'-> {p}')
p2 = kt.normalize_drag_path('~/Dubbing/subs.srt')
check('expanduser', str(p2).startswith('/') and 'Dubbing' in str(p2), f'-> {p2}')

print(f'\n═══ HASIL: {passed} passed, {failed} failed ═══')
sys.exit(1 if failed else 0)
