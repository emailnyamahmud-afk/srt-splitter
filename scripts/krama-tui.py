#!/usr/bin/env python3
"""
krama-tui.py — TUI #22 — Konversi SRT Jawa ngoko → krama + tambah kosakata.

Pipeline dubbing Jawa: SRT Jawa (ngoko, hasil translate) masih ngoko — TTS krama
butuh register krama. Pasangan ngoko→krama SUDAH ADA di jv.wiktionary.json
(SOURCE OF TRUTH — field 'ngoko' + 'krama', 2.396 pasangan usable).

TUI ini:
  1. Konversi SRT ngoko → krama (drag SRT Jawa dari Finder ke terminal)
     - timestamps + nomor cue PRESERVE EXACT (hanya baris teks berubah)
     - resolusi varian konflik: first-variant + OVERRIDE sens-matched + EXCLUDE
       salah-makna (semua berbasis definisi kamus, NO krama karangan AI)
     - normalisasi ê/è/é → e (ejaan plain utk TTS)
     - laporan .md sebelah output (mapping + justifikasi + kata tanpa pasangan)
  2. Tambah kosakata ngoko→krama langsung ke jv.wiktionary.json (edit in-place
     + backup .bak; Supabase sync tetap via kamus-tui #3)
  3. Cek coverage SRT vs kamus (tanpa convert)
  4. Info kamus

Cara pakai (Mac):
  cd ~/Dubbing && source venv/bin/activate && python3 krama-tui.py

Output: <base>-krama.srt + <base>-krama-laporan.md (sebelah input)

Install: pip3 install questionary   # biasanya sudah ada di venv Dubbing
"""

import os
import re
import sys
import json
import shutil
from pathlib import Path
from collections import Counter
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent))
import config  # noqa: E402

try:
    import questionary
    HAS_QUESTIONARY = True
except ImportError:
    questionary = None
    HAS_QUESTIONARY = False

VERSION = 'v1.0'
REPO_RAW = 'https://raw.githubusercontent.com/emailnyamahmud-afk/srt-splitter/main'

# ============================================================
# CORE KONVERSI (embed dari scripts/convert-srt-ngoko-krama.py v1.0)
# ============================================================

# OVERRIDE — pilihan varian utk true-conflicts (justifikasi dari field definisi
# JSON vs konteks SRT; alternatif dicatat di laporan). Format:
#   ngoko -> (krama_dipilih, justifikasi, [alternatif])
OVERRIDE = {
    'aja': ('ampun', 'id165 larang-jangan (pemakaian "Aja nganti/ngomong" = larangan); id119 sampun kurang pas utk larangan berdiri sendiri', ['sampun']),
    'arep': ('ajeng', 'id27406 definisi "nedya bakal (nindakaké)" = maksud/akan; id24007 ngajeng = arah depan', ['ngajeng']),
    'weruh': ('sumerep', 'id26574 definisi "weruh; sumurup" — pas; id474 priksa = memeriksa (beda makna)', ['priksa', 'meninga']),
    'njaluk': ('nyuwun', 'id15511 varian ke-2 "nyuwun" = minta; nedha dobel dgn krama mangan', ['nedha', 'mundhut']),
    'tuku': ('tumbas', 'id44344 definisi "tuku" exact; id20329 mundhut = mengambil', ['mundhut']),
    'dhuwit': ('arta', 'id27456 definisi "dhuwit" exact; yatra = istilah klasik langka', ['yatra']),
    'katon': ('ketingal', 'id41481 definisi "katon" exact (terlihat); kaot krama tinggi archaic', ['kaot']),
    'mandheg': ('kendel', 'id23010 definisi "lèrèn mari mlaku (-obah); andheg" — pas dgn konteks berhenti', ['mendel']),
    'godhong': ('ron', 'id27206 "péranganing wit-witan awujud lembaran" = daun; ujungan = krama tinggi langka', ['ujungan']),
    'beras': ('uwos', 'id11213 definisi "beras" exact; wos = gabah/beras digiling', ['wos']),
    'aran': ('wasta', 'id27481 definisi "aran; jeneng" exact; id31240 = kelas kata (tembung aran)', ['nama', 'asma']),
    'kepriye': ('kados-pundi', 'id32036 definisi exact (pitakon caraning) + entry tertua', ['kaspundi', 'sepundi', 'prahpun']),
    'kowe': ('sampeyan', 'id27219 "panyebut marang wong kang diajak wawan gunem" — pas', ['mpéan']),
    'kuwat': ('kiyat', 'id17752 definisi "kelas, keconggah, kuwagang" = kuat; kuwawi variant', ['kuwawi']),
    'liya': ('sanes', 'id18069+18920 "séjé, dudu" — mayoritas entry; senes variant', ['senes']),
    'luwih': ('langkung', 'id18259 entry inti "turah (punjul)"; saklangkung = intensifier', ['saklangkung']),
    'kabeh': ('sedaya', 'id11437 definisi "ora ana sing ora katut kapétung" exact; sadaya variant', ['sadaya']),
    'karo': ('kaliyan', 'id44122 entry tertua (definisi sama utk semua varian)', ['kalawan', 'kalihan']),
    'ana': ('wonten', 'id31146 entry inti + mayoritas entry (2/4) pakai wonten', ['onten', 'enten']),
    'apa': ('punapa', 'id27220 entry inti definisi lengkap (pitakon) + mayoritas', ['menapa', 'punapi']),
    'iki': ('punika', 'id11705 entry inti definisi exact (panuduh cedhak); menika = varian', ['menika', 'puniki']),
    'mung': ('namong', 'id19812 entry tertua; namung (id19822) = variant ejaan', ['namung']),
    'dhisik': ('rumiyin', 'id17695+18792 mayoritas (2/3)', ['rumuhun']),
    'siji': ('satunggal', 'id4526+44300 mayoritas (2/3)', ['setunggil']),
    'papat': ('kawan', 'id2772 definisi "wilangan 4" exact', ['sekawan']),
    'diarani': ('dipun-wastani', 'id31241 definisi "disebut arané, dijenengi" exact', ['dipunnamani']),
    'dodolan': ('sadean', 'id20087 definisi "adol apa-apa" exact', ['wadean']),
    'ngimpi': ('nyupena', 'id43932 definisi "ngimpi" exact (verba); supena = mimpi (nomina)', ['supena']),
    'ngliwati': ('nglangkungi', 'id7158+20783 mayoritas (2/3)', ['nglintangi']),
    'iya': ('inggih', 'id11883+20871 mayoritas (2/3)', ['enggih']),
    'alangan': ('pambeng', 'id2127+25371 mayoritas (2/3)', ['pambengan']),
    'nggawa': ('mbekta', 'id20543 varian pertama (ejaan pepet standar krama)', ['mbeta']),
    'ngandhani': ('nyriyosi', 'id6543 entry tertua, definisi "nuturi, kandha marang" exact', ['ngendikani']),
    'menehi': ('nyukani', 'id9971 entry tertua, varian pertama', ['maringi', 'nyaosi', 'nukani']),
    'ngarep': ('ngajeng', 'varian pertama kedua entry; ngarsa = varian ke-2', ['ngarsa']),
    'mikir': ('menggalih', 'id10071 varian ke-2 (verba "nggalih/menggalih"); varian pertama manah dobel dgn nomina "isi ati"', ['manah', 'nggalih']),
}

# EXCLUDE — kata dengan pasangan di JSON tapi TIDAK diganti (konteks beda makna).
# Key = field ngoko RAW (lowercase, diakritik dipertahankan).
EXCLUDE = {
    'catur': 'pemakaian = permainan catur, bukan "berbicara" (krama wicanten/canten)',
    'lawang': 'id8427 = makna arkaik "butulan omah (senthong)" (krama konten = lubang), BUKAN lawang=pintu',
    'jaran': 'id15160 krama "kapal, titihan" tidak cocok utk kuda; "jaran" wajar di krama madya',
    'lebu': 'id27239 entry mencampur makna debu + masuk (krama lebet) — kabur makna',
    'nyilih': 'id6062 krama "nyambut" (menyambut) tidak pas utk meminjam',
    'malam': 'id9526 = makna lilin/pelita; pemakaian = malam hari (krama: bengi/dalu)',
    'si': 'id27503 entry gabungan noise; pemakaian = komponen nama/jabatan ("Xuanfu Si")',
    'enom': 'id21797 krama "enèm" homofon dgn angka enem (6) — makna kabur di audio',
    'kandha': 'id16375 krama "criyos" (menceritakan) tidak pas utk "kandha yen" (= berkata)',
    'cathetan': 'id44515 krama "pémutan" = kata langka batch-noise; "cathetan" wajar di madya',
    'ngétok': 'id32456 = makna "kétok, katon" (ngatingal); pemakaian = mengetuk pintu',
    'nyerèt': 'id32406 krama "ses" langka/tidak jelas; "nyeret" wajar di madya',
    'klambèn': 'id13893 krama "nganggérasukan" = verba "memakai pakaian"; pemakaian = nomina',
}


def norm_key(s):
    return re.sub(r'[êèé]', 'e', s.strip().lower())


def norm_out(s):
    """Normalisasi ejaan output: ê/è/é -> e (standar TTS, konsisten dgn input)."""
    return re.sub(r'[êèé]', 'e', s)


def first_variant(krama_field):
    """Varian pertama sebelum koma (field krama bisa 'nedha, nyuwun, mundhut')."""
    return krama_field.split(',')[0].strip()


def load_pairs(json_path):
    """Load pasangan ngoko->krama dari jv.wiktionary.json.

    Return (pairs_single, pairs_multi, dup_info):
      pairs_single: {ngoko_low: krama_out} (override + first-variant + lowest-id)
      pairs_multi:  {ngoko_multi_low: krama_out} (phrase multi-kata)
      dup_info:     {ngoko: [(entry_id, krama_raw)]}
    """
    with open(json_path, 'r', encoding='utf-8') as f:
        words = json.load(f)['words']
    groups = {}
    for w in words:
        ng, kr = w.get('ngoko', '').strip(), w.get('krama', '').strip()
        if ng and kr:
            groups.setdefault(ng.lower(), []).append((w['entry_id'], kr))

    pairs_single, pairs_multi, dup_info = {}, {}, {}
    for ng, entries in groups.items():
        dup_info[ng] = entries
        entries_sorted = sorted(entries, key=lambda x: x[0])
        if ng in OVERRIDE:
            chosen = OVERRIDE[ng][0]
        elif ng in EXCLUDE:
            continue
        else:
            chosen = norm_out(first_variant(entries_sorted[0][1]))
        key = norm_key(ng)
        if ' ' in ng:
            pairs_multi[key] = chosen
        else:
            pairs_single[key] = chosen
    return pairs_single, pairs_multi, dup_info


def build_regex(pairs_single, pairs_multi):
    """Regex longest-match-first, CASE-INSENSITIVE (kata kapital awal kalimat keganti)."""
    all_keys = sorted(set(pairs_multi) | set(pairs_single), key=len, reverse=True)
    return re.compile(
        r'(?<![a-zA-Z])(' + '|'.join(re.escape(k) for k in all_keys) + r')(?![a-zA-Z])',
        re.IGNORECASE,
    )


def replace_text(text, pattern, pairs_single, pairs_multi):
    """Ganti token dgn word-boundary, preserve kapital awal. Skip isi tag <...> {..}."""
    parts = re.split(r'(<[^>]+>|\{[^}]*\})', text)
    out_parts = []
    for part in parts:
        if part.startswith('<') or part.startswith('{'):
            out_parts.append(part)
            continue

        def _sub(m):
            key = m.group(0).lower()
            rep = pairs_multi.get(key) or pairs_single.get(key)
            if rep is None:
                return m.group(0)
            if m.group(0)[0].isupper():
                return rep[0].upper() + rep[1:]
            return rep

        out_parts.append(pattern.sub(_sub, part))
    return ''.join(out_parts)


def parse_srt_lines(content):
    """Flag per baris: is_index / timestamp / text (preserve urutan asli)."""
    lines = content.replace('\r\n', '\n').replace('\r', '\n').split('\n')
    flags = []
    ts_re = re.compile(r'^\s*\d{1,2}:\d{2}:\d{2}[,.]\d{3}\s*-->\s*\d{1,2}:\d{2}:\d{2}[,.]\d{3}')
    prev_blank = True
    for ln in lines:
        if ln.strip() == '':
            flags.append('blank')
            prev_blank = True
        elif ' --> ' in ln or ts_re.match(ln):
            flags.append('timestamp')
            prev_blank = False
        elif prev_blank and ln.strip().isdigit():
            flags.append('index')
            prev_blank = False
        else:
            flags.append('text')
            prev_blank = False
    return lines, flags


def text_of(content):
    """Gabung teks cue (tanpa index/timestamp) utk statistik."""
    lines, flags = parse_srt_lines(content)
    return ' '.join(l for l, fl in zip(lines, flags) if fl == 'text')


def convert_srt(srt_path, json_path, out_path=None):
    """Konversi SRT ngoko->krama. Return dict hasil + stats."""
    srt_path, json_path = Path(srt_path), Path(json_path)
    if out_path is None:
        out_path = srt_path.with_name(srt_path.stem + '-krama.srt')
    out_path = Path(out_path)

    pairs_single, pairs_multi, dup_info = load_pairs(json_path)
    pattern = build_regex(pairs_single, pairs_multi)

    content = open(srt_path, encoding='utf-8-sig').read()
    lines, flags = parse_srt_lines(content)
    text_join = ' '.join(l for l, fl in zip(lines, flags) if fl == 'text')
    tok_freq = Counter(re.findall(r"[a-zA-Zêèéāīūō'-]+", text_join.lower()))
    total_tokens = sum(tok_freq.values())

    replaced_counts = Counter()
    n_changed = 0
    out_lines = []
    for ln, fl in zip(lines, flags):
        if fl != 'text':
            out_lines.append(ln)
            continue
        new = replace_text(ln, pattern, pairs_single, pairs_multi)
        if new != ln:
            n_changed += 1
            for m in pattern.finditer(ln.lower()):
                k = m.group(0)
                rep = pairs_multi.get(k) or pairs_single.get(k)
                if rep:
                    replaced_counts[(k, rep)] += 1
        out_lines.append(new)

    result_lines = [norm_out(l) if fl == 'text' else l for l, fl in zip(out_lines, flags)]
    result = '\n'.join(result_lines)
    out_path.write_text(result, encoding='utf-8')

    # verifikasi timestamps identik
    ts_ok = [l for l in content.split('\n') if ' --> ' in l] == [l for l in result.split('\n') if ' --> ' in l]
    rep_tokens = sum(replaced_counts.values())
    cov = rep_tokens / total_tokens * 100 if total_tokens else 0.0

    # kata tanpa pasangan (freq desc, bukan exclude)
    no_pair = [(t, c) for t, c in tok_freq.most_common()
               if t not in pairs_single and t not in pairs_multi and t not in EXCLUDE]

    stats = {
        'cues': sum(1 for l in content.split('\n') if ' --> ' in l),
        'total_tokens': total_tokens,
        'rep_tokens': rep_tokens,
        'coverage': cov,
        'unique_replaced': len(replaced_counts),
        'changed_lines': n_changed,
        'ts_ok': ts_ok,
        'replaced_counts': replaced_counts,
        'no_pair': no_pair,
        'pairs_single': pairs_single,
        'pairs_multi': pairs_multi,
        'dup_info': dup_info,
        'tok_freq': tok_freq,
        'out_path': out_path,
    }
    return stats


def write_report(stats, srt_path, json_path):
    """Tulis laporan .md sebelah output SRT."""
    out_path = Path(stats['out_path'])
    rep_path = out_path.with_name(out_path.stem + '-laporan.md')
    tok_freq = stats['tok_freq']
    with open(rep_path, 'w', encoding='utf-8') as f:
        f.write('# Laporan Konversi Ngoko → Krama\n\n')
        f.write(f'- Input: `{srt_path.name}` ({stats["cues"]} cue)\n')
        f.write(f'- Output: `{out_path.name}`\n')
        f.write(f'- Kamus: `{Path(json_path).name}` — SOURCE OF TRUTH, gak ada krama karangan AI\n')
        f.write(f'- Timestamps: {"IDENTIK ✓" if stats["ts_ok"] else "BEDA ✗"} | Token terganti: '
                f'{stats["rep_tokens"]}/{stats["total_tokens"]} ({stats["coverage"]:.1f}%) | '
                f'Kata unik terganti: {stats["unique_replaced"]}\n')
        f.write('- Normalisasi ejaan: ê/è/é → e (standar TTS)\n\n')
        f.write('## Mapping dipakai (freq desc)\n\n| ngoko | krama | freq | sumber |\n|---|---|---|---|\n')
        for (k, rep), c in sorted(stats['replaced_counts'].items(), key=lambda x: -x[1]):
            src = 'OVERRIDE (sens-matched)' if k in OVERRIDE else 'kamus first-variant'
            f.write(f'| {k} | {rep} | {c} | {src} |\n')
        f.write('\n## Kata ambigu yg DIGANTI via OVERRIDE (justifikasi + alternatif)\n\n')
        for ng, (rep, just, alts) in sorted(OVERRIDE.items()):
            if ng in stats['replaced_counts'] or norm_key(ng) in stats['replaced_counts']:
                f.write(f'- **{ng} → {rep}** ({tok_freq.get(ng, 0)}×): {just}. Alternatif: {", ".join(alts) if alts else "-"}\n')
        f.write('\n## Kata dgn pasangan tapi TIDAK diganti (EXCLUDE — konteks beda makna)\n\n')
        for ng, why in sorted(EXCLUDE.items()):
            f.write(f'- **{ng}** ({tok_freq.get(ng, 0)}×): {why}\n')
        no_pair = stats['no_pair'][:100]
        f.write('\n## Kata TANPA pasangan di kamus (dibiarkan ngoko) — top 100\n\n')
        f.write('Tambah via krama-tui menu [Tambah kosakata] → re-run konversi.\n\n')
        f.write('| kata | freq | | kata | freq |\n|---|---|---|---|---|\n')
        half = (len(no_pair) + 1) // 2
        for i in range(half):
            l = no_pair[i]
            r = no_pair[i + half] if i + half < len(no_pair) else ('', '')
            f.write(f'| {l[0]} | {l[1]} | | {r[0]} | {r[1]} |\n')
        input_text_low = text_of(open(srt_path, encoding='utf-8-sig').read()).lower()
        mw_used = [(k, v) for k, v in stats['pairs_multi'].items() if f' {k} ' in f' {input_text_low} ']
        f.write(f'\n## Phrase multi-kata kepakai ({len(mw_used)})\n\n')
        for k, v in sorted(mw_used):
            f.write(f'- {k} → {v}\n')
    return rep_path


# ============================================================
# KOSAKATA — tambah/edit pasangan langsung ke jv.wiktionary.json
# ============================================================

def load_kamus_raw(json_path):
    with open(json_path, 'r', encoding='utf-8') as f:
        return json.load(f)


def add_pair(json_path, ngoko, krama, kelas='', definisi='', mode='auto'):
    """Tambah pasangan ngoko->krama ke JSON.

    mode: 'auto'  = kalau ngoko sudah ada krama → return (False, 'exists', existing)
                    kalau ada entry dgn krama kosong → update entry itu
                    kalau belum ada → entry baru
           'append' = paksa entry baru (varian tambahan)
           'replace' = update krama di SEMUA entry existing utk ngoko ini
    Return (ok, action, existing_entries)
    """
    data = load_kamus_raw(json_path)
    words = data['words']
    ngoko_clean, krama_clean = ngoko.strip(), krama.strip()
    if not ngoko_clean or not krama_clean:
        return False, 'empty', []

    existing = [w for w in words if w.get('ngoko', '').strip().lower() == ngoko_clean.lower()]
    filled = [w for w in existing if w.get('krama', '').strip()]

    if mode == 'auto':
        if filled:
            return False, 'exists', existing
        if existing:
            for w in existing:
                w['krama'] = krama_clean
                w['keterangan'] = f"fill krama via krama-tui {datetime.now().strftime('%d %b %Y')}"
            action = 'fill-empty'
        else:
            action = 'new'
    elif mode == 'replace':
        if not existing:
            return False, 'no-existing', []
        for w in existing:
            w['krama'] = krama_clean
            w['keterangan'] = f"replace krama via krama-tui {datetime.now().strftime('%d %b %Y')}"
        action = 'replace'
    else:  # append
        action = 'new'

    if action == 'new':
        next_id = max((w.get('entry_id', 0) for w in words), default=0) + 1
        entry = {
            'entry_id': next_id,
            'word': ngoko_clean,
            'aksara': '',
            'kelas': kelas.strip(),
            'definisi': definisi.strip(),
            'terjemahan_indo': '',
            'ngoko': ngoko_clean,
            'krama': krama_clean,
            'keterangan': f'manual via krama-tui #22 {datetime.now().strftime("%d %b %Y")}',
        }
        words.append(entry)

    # backup + save (backup lama di-prune: sisain 5 terbaru aja)
    bak = Path(json_path).with_name(Path(json_path).name + f'.bak-{datetime.now().strftime("%Y%m%d-%H%M%S")}')
    shutil.copy2(json_path, bak)
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    baks = sorted(Path(json_path).parent.glob(Path(json_path).name + '.bak-*'))
    for old in baks[:-5]:
        old.unlink()
    return True, action, existing


def find_kamus():
    """Cari jv.wiktionary.json: config.KAMUS_JSON → cwd → repo public/ → minta path."""
    candidates = [
        Path(config.KAMUS_JSON),
        Path.cwd() / 'jv.wiktionary.json',
        Path(__file__).parent.parent / 'public' / 'jv.wiktionary.json',
    ]
    for c in candidates:
        if c.exists() and c.stat().st_size > 1_000_000:  # kamus real > 1MB
            return c
    return None


def normalize_drag_path(raw):
    """Normalize path hasil drag Finder: buang quotes + escape backslash, expanduser."""
    p = raw.strip().strip("'\"").replace('\\ ', ' ').strip()
    return Path(os.path.expanduser(p)).expanduser()


def pick_srt(title='Drag SRT Jawa ke terminal (ENTER kosong = pilih dari HDD/input):'):
    """Input SRT via drag path ATAU pilih dari HDD/input + cwd."""
    raw = questionary.text(title).ask()
    if raw and raw.strip():
        p = normalize_drag_path(raw)
        if p.is_file():
            return p
        print(f'❌ File tidak ada: {p}')
        return None
    # scan HDD/input + cwd
    scan_dirs = []
    if Path(config.INPUT_DIR).exists():
        scan_dirs.append(Path(config.INPUT_DIR))
    scan_dirs.append(Path.cwd())
    srts = sorted({p for d in scan_dirs for p in d.glob('*.srt')}, key=lambda p: p.stat().st_mtime, reverse=True)
    if not srts:
        print('❌ Gak ada *.srt di HDD/input maupun cwd.')
        return None
    choices = [questionary.Choice(f'{p.name}  ({p.parent})', value=str(p)) for p in srts[:30]]
    pick = questionary.select('Pilih SRT:', choices=choices).ask()
    return Path(pick) if pick else None


def show_kamus_stats(json_path):
    """Semua lapisan angka biar gak membingungkan (raw vs unik vs dipakai)."""
    data = load_kamus_raw(json_path)
    words = data['words']
    both = [w for w in words if w.get('ngoko', '').strip() and w.get('krama', '').strip()]
    with_indo = [w for w in both if w.get('terjemahan_indo', '').strip()]
    uniq_norm = {norm_key(w['ngoko']) for w in both}
    ps, pm, dup = load_pairs(json_path)
    n_conflict = sum(1 for v in dup.values() if len(v) > 1)
    print(f'  Total entry          : {len(words)}')
    print(f'  Entry dgn pasangan   : {len(both)} (raw — termasuk varian/duplikat kata sama)')
    print(f'  Pasangan + indo      : {len(with_indo)} (ngoko+krama+terjemahan_indo terisi)')
    print(f'  Kata unik (normal)   : {len(uniq_norm)} (setelah dedup varian + diakritik)')
    print(f'  Dipakai konversi     : {len(ps)} tunggal + {len(pm)} multi = {len(ps) + len(pm)}')
    print(f'  Ngoko multi-entry    : {n_conflict} kata (varian → first-variant/OVERRIDE)')
    print(f'  OVERRIDE aktif       : {len(OVERRIDE)} kata | EXCLUDE: {len(EXCLUDE)} kata')


def print_no_pair_table(no_pair, n=100, cols=5):
    """Top-N kata tanpa pasangan, compact multi-kolom (utk scan cepat user)."""
    sel = no_pair[:n]
    if not sel:
        print('  (semua kata transkrip sudah ada pasangan di kamus 🎉)')
        return
    rows = (len(sel) + cols - 1) // cols
    print(f'\n  Top {len(sel)} kata TANPA pasangan di kamus (freq desc) — tinggal tambah via menu [Tambah kosakata]:')
    width = 26
    for r in range(rows):
        cells = []
        for c in range(cols):
            i = r + c * rows
            if i < len(sel):
                t, cnt = sel[i]
                cells.append(f'{t} {cnt}×'.ljust(width))
            else:
                cells.append(' ' * width)
        print('   ' + ''.join(cells).rstrip())


# ============================================================
# TUI FLOWS
# ============================================================

def print_banner():
    gpu_line = 'local — jv.wiktionary.json'
    print('╔' + '═' * 64 + '╗')
    print(f'║  📖  Krama TUI {VERSION} (TUI #22) — SRT ngoko → krama         ║')
    print('║' + ' ' * 64 + '║')
    print(f'║  Kamus   : jv.wiktionary.json (SOURCE OF TRUTH, {gpu_line[:28]}) ║')
    print('║  Output  : {base}-krama.srt + laporan.md (timestamps PRESERVE)  ║')
    print('║  Menu    : konversi / tambah kosakata / cek coverage / info    ║')
    print('╚' + '═' * 64 + '╝')


def mode_konversi():
    print('\n═══ MODE: Konversi SRT ngoko → krama ═══\n')
    # Step 1: kamus
    print('▶ Step 1/5: Load kamus')
    kamus = find_kamus()
    if kamus is None:
        print('❌ jv.wiktionary.json tidak ketemu. Download dulu:')
        print(f'   curl -L -o ~/Dubbing/jv.wiktionary.json "{REPO_RAW}/public/jv.wiktionary.json"')
        return
    print(f'  ✓ {kamus}')
    show_kamus_stats(kamus)
    print()

    # Step 2: input SRT
    print('▶ Step 2/5: Pilih SRT Jawa')
    srt_path = pick_srt()
    if srt_path is None:
        return
    print(f'  ✓ {srt_path.name} ({srt_path.stat().st_size/1024:.0f} KB)')
    print()

    # Step 3: coverage preview + contoh
    print('▶ Step 3/5: Preview coverage')
    stats = convert_srt(srt_path, kamus, out_path=Path(os.devnull))
    print(f'  Cues     : {stats["cues"]}')
    print(f'  Token    : {stats["total_tokens"]}')
    print(f'  Terganti : {stats["rep_tokens"]} ({stats["coverage"]:.1f}%), {stats["unique_replaced"]} kata unik')
    no_pair = stats['no_pair'][:10]
    if no_pair:
        print(f'  Tanpa pasangan (top 10): {", ".join(f"{t}({c})" for t, c in no_pair)}')
    # contoh 3 cue hasil konversi (compute ulang inline)
    content = open(srt_path, encoding='utf-8-sig').read()
    lines, flags = parse_srt_lines(content)
    pattern = build_regex(stats['pairs_single'], stats['pairs_multi'])
    shown = 0
    for ln, fl in zip(lines, flags):
        if fl == 'text' and shown < 3:
            new = replace_text(ln, pattern, stats['pairs_single'], stats['pairs_multi'])
            if new != ln:
                shown += 1
                print(f'    contoh: {ln.strip()[:60]}')
                print(f'       →   {norm_out(new)[:60]}')
    print()

    # Step 4: konfirmasi + output
    print('▶ Step 4/5: Output')
    default_out = str(srt_path.with_name(srt_path.stem + '-krama.srt'))
    out_raw = questionary.text('Output SRT krama:', default=default_out).ask()
    if not out_raw or not out_raw.strip():
        print('❌ Dibatalkan.')
        return
    out_path = normalize_drag_path(out_raw)
    if not questionary.confirm('Lanjut konversi?', default=True).ask():
        return
    print()

    # Step 5: konversi
    print('▶ Step 5/5: Konversi')
    stats = convert_srt(srt_path, kamus, out_path=out_path)
    rep = write_report(stats, srt_path, kamus)
    ts_label = '✓' if stats['ts_ok'] else '✗ CEK!'
    print(f'  ✓ Cues: {stats["cues"]} | timestamps identik: {ts_label}')
    print(f'  ✓ Token terganti: {stats["rep_tokens"]}/{stats["total_tokens"]} = {stats["coverage"]:.1f}% '
          f'({stats["unique_replaced"]} kata unik)')
    print(f'  ✓ Output : {stats["out_path"]}')
    print(f'  ✓ Laporan: {rep}')
    print('  → Feed ke gemini-tts-tui #15 SRT mode (JV) untuk TTS krama.')
    print_no_pair_table(stats['no_pair'], n=100)

    # Step 6 (opsional): tambah kosakata utk kata tanpa pasangan → re-run
    if stats['no_pair']:
        top_no_pair = [t for t, c in stats['no_pair'][:10]]
        if questionary.confirm(
                f'Kata tanpa pasangan (top 10): {", ".join(top_no_pair)} — tambah kosakata sekarang?',
                default=False).ask():
            added = 0
            while True:
                ngoko = questionary.text('Ngoko (kosong = selesai):').ask() or ''
                if not ngoko.strip():
                    break
                existing_raw = load_kamus_raw(kamus)['words']
                ex = [w for w in existing_raw
                      if w.get('ngoko', '').strip().lower() == ngoko.strip().lower()]
                if ex:
                    for w in ex:
                        print(f"    existing id={w['entry_id']} krama='{w.get('krama','')}' kelas='{w.get('kelas','')}'")
                krama = questionary.text('Krama (boleh multi varian koma):').ask() or ''
                if not krama.strip():
                    print('    ⚠ krama kosong — skip')
                    continue
                mode = 'auto'
                if any(w.get('krama', '').strip() for w in ex):
                    m = questionary.select(
                        'Ngoko sudah ada krama. Aksi:',
                        choices=[
                            questionary.Choice('Ganti krama di entry existing', value='replace'),
                            questionary.Choice('Tambah entry baru (varian)', value='append'),
                            questionary.Choice('Batal', value='cancel'),
                        ]).ask()
                    if m in (None, 'cancel'):
                        continue
                    mode = m
                kelas = questionary.text('Kelas (opsional, ENTER skip):').ask() or ''
                definisi = questionary.text('Definisi (opsional, ENTER skip):').ask() or ''
                ok, action, _ = add_pair(kamus, ngoko, krama, kelas, definisi, mode)
                if ok:
                    added += 1
                    print(f'    ✓ disimpan ({action}); backup .bak dibuat')
                else:
                    print(f'    ⚠ skip ({action})')
            if added:
                print(f'\n  {added} pasangan baru ditambah. Re-run konversi biar kepakai?')
                if questionary.confirm('Konversi ulang?', default=True).ask():
                    stats = convert_srt(srt_path, kamus, out_path=out_path)
                    write_report(stats, srt_path, kamus)
                    print(f'  ✓ Re-run: {stats["rep_tokens"]}/{stats["total_tokens"]} = {stats["coverage"]:.1f}%')
                    print(f'  ✓ Output : {stats["out_path"]}')
            print('  Note: sync ke Supabase tetap via kamus-tui #3 (upload).')


def mode_kosakata():
    print('\n═══ MODE: Tambah kosakata ngoko→krama ═══\n')
    kamus = find_kamus()
    if kamus is None:
        print('❌ jv.wiktionary.json tidak ketemu (lihat menu konversi).')
        return
    print(f'  Kamus: {kamus}')
    show_kamus_stats(kamus)
    print('  (Kosong = kembali ke menu utama)')
    while True:
        ngoko = questionary.text('\nNgoko:').ask() or ''
        if not ngoko.strip():
            return
        ex = [w for w in load_kamus_raw(kamus)['words']
              if w.get('ngoko', '').strip().lower() == ngoko.strip().lower()]
        if ex:
            print(f'  ⚠ "{ngoko}" sudah ada ({len(ex)} entry):')
            for w in ex:
                print(f"    id={w['entry_id']} krama='{w.get('krama','')}' kelas='{w.get('kelas','')}' definisi='{(w.get('definisi','') or '')[:40]}'")
        krama = questionary.text('Krama (boleh multi varian koma):').ask() or ''
        if not krama.strip():
            print('  ⚠ krama kosong — batal')
            continue
        mode = 'auto'
        if ex and any(w.get('krama', '').strip() for w in ex):
            mode = questionary.select(
                'Ngoko sudah ada krama. Aksi:',
                choices=[
                    questionary.Choice('Ganti krama di entry existing (replace)', value='replace'),
                    questionary.Choice('Tambah entry baru sbg varian (append)', value='append'),
                    questionary.Choice('Batal', value='cancel'),
                ]).ask()
            if mode in (None, 'cancel'):
                continue
        kelas = questionary.text('Kelas (opsional, ENTER skip):').ask() or ''
        definisi = questionary.text('Definisi (opsional, ENTER skip):').ask() or ''
        ok, action, _ = add_pair(kamus, ngoko, krama, kelas, definisi, mode)
        if ok:
            print(f'  ✓ Tersimpan ({action}) → {kamus.name}; backup .bak dibuat')
            show_kamus_stats(kamus)
            print('  Note: sync ke Supabase via kamus-tui #3.')
        else:
            print(f'  ⚠ Tidak tersimpan ({action})')
        if not questionary.confirm('Tambah lagi?', default=True).ask():
            return


def mode_cek():
    print('\n═══ MODE: Cek coverage SRT vs kamus (tanpa convert) ═══\n')
    kamus = find_kamus()
    if kamus is None:
        print('❌ jv.wiktionary.json tidak ketemu.')
        return
    srt_path = pick_srt()
    if srt_path is None:
        return
    stats = convert_srt(srt_path, kamus, out_path=Path(os.devnull))
    print(f'  Cues     : {stats["cues"]}')
    print(f'  Token    : {stats["total_tokens"]}')
    print(f'  Terganti : {stats["rep_tokens"]} ({stats["coverage"]:.1f}%), {stats["unique_replaced"]} kata unik')
    print_no_pair_table(stats['no_pair'], n=100)


def main():
    if not HAS_QUESTIONARY:
        print('❌ questionary belum ter-install: pip3 install questionary')
        sys.exit(1)
    print_banner()
    # kamus check awal (warning saja, jangan exit — user bisa masih mau lihat info)
    if find_kamus() is None:
        print(f'⚠ Kamus gak ketemu di {config.KAMUS_JSON} (cwd / repo public/ juga dicari)')
    while True:
        print()
        choice = questionary.select(
            'Menu utama:',
            choices=[
                questionary.Choice('🔄  Konversi SRT ngoko → krama', value='convert'),
                questionary.Choice('📝  Tambah kosakata ngoko→krama (ke jv.wiktionary.json)', value='vocab'),
                questionary.Choice('🔍  Cek coverage SRT vs kamus (tanpa convert)', value='check'),
                questionary.Choice('📊  Info kamus', value='info'),
                questionary.Choice('❌  Keluar', value='exit'),
            ]).ask()
        if choice in (None, 'exit'):
            print('Sampai jumpa!')
            return
        if choice == 'convert':
            mode_konversi()
        elif choice == 'vocab':
            mode_kosakata()
        elif choice == 'check':
            mode_cek()
        elif choice == 'info':
            kamus = find_kamus()
            if kamus is None:
                print('❌ Kamus gak ketemu.')
            else:
                print(f'\n  {kamus}')
                show_kamus_stats(kamus)


if __name__ == '__main__':
    main()
