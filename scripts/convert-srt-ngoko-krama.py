#!/usr/bin/env python3
"""convert-srt-ngoko-krama.py v1.0 — Konversi SRT Jawa ngoko → krama pakai jv.wiktionary.json.

PRINSIP (sesuai PROJECT_RULES.md):
- jv.wiktionary.json = SOURCE OF TRUTH. AI GAK NEMUIN krama sendiri — hanya pasangan
  ngoko→krama dari field 'ngoko' + 'krama' di JSON (2.396 pasangan usable).
- Register = tugas user: semua pilihan varian terdokumentasi di laporan .md, kata
  yang ambigu/risky dibiarkan + dilaporkan, kata tanpa pasangan dibiarkan apa adanya.
- Timestamps + nomor cue PRESERVE EXACT (hanya baris teks yang diubah).

Aturan pemilihan varian (kalau 1 ngoko punya >1 entry):
1. Varian pertama sebelum koma di field 'krama'.
2. Kalau varian beda antar entry → pakai tabel OVERRIDE di bawah (dipilih berdasar
   field 'definisi' vs konteks SRT, semua punya justifikasi + alternatif dicatat).
3. Kata yang konteksnya tidak bisa dipastikan → EXCLUDE (dibiarkan) + dilaporkan.

Normalisasi output: ê/è/é → e (ejaan standar TTS; input SRT pakai plain 'e').
Multi-word phrase (110 di JSON) dicoba dulu (longest-match-first) sebelum kata tunggal.

Usage:
  python3 convert-srt-ngoko-krama.py <input.srt> [--json public/jv.wiktionary.json] [--out out.srt]
"""
import argparse
import json
import os
import re
import sys
from collections import Counter

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_JSON = os.path.join(SCRIPT_DIR, '..', 'public', 'jv.wiktionary.json')

# ============================================================
# OVERRIDE — pilihan varian utk true-conflicts (justifikasi dari field definisi
# JSON vs konteks SRT "S12 5 Tentara Modern di Dinasty Song" — narasi perang).
# Format: ngoko -> (krama_dipilih, justifikasi, [alternatif])
# ============================================================
OVERRIDE = {
    'aja': ('ampun', 'id165 larang-jangan (pemakaian SRT: "Aja nganti/ngomong" = larangan); id119 sampun kurang pas utk larangan berdiri sendiri', ['sampun']),
    'arep': ('ajeng', 'id27406 definisi "nedya bakal (nindakaké)" = maksud/akan — pas dgn pemakaian future di SRT; id24007 ngajeng = arah depan', ['ngajeng']),
    'weruh': ('sumerep', 'id26574 definisi "weruh; sumurup" — pas; id474 priksa = memeriksa (beda makna)', ['priksa', 'meninga']),
    'njaluk': ('nyuwun', 'id15511 varian ke-2 "nyuwun" = minta (sens permintaan); nedha dobel dgn krama mangan', ['nedha', 'mundhut']),
    'tuku': ('tumbas', 'id44344 definisi "tuku" exact; id20329 mundhut = mengambil', ['mundhut']),
    'dhuwit': ('arta', 'id27456 definisi "dhuwit" exact; yatra (id17738) = istilah klasik langka', ['yatra']),
    'katon': ('ketingal', 'id41481 definisi "katon" exact (pemakaian SRT: terlihat/terlihat seperti); kaot (id12575) krama tinggi archaic', ['kaot']),
    'mandheg': ('kendel', 'id23010 definisi "lèrèn mari mlaku (-obah); andheg" — pas dgn konteks berhenti', ['mendel']),
    'godhong': ('ron', 'id27206 "péranganing wit-witan awujud lembaran" = daun; id10852 ujungan = krama tinggi langka', ['ujungan']),
    'beras': ('uwos', 'id11213 definisi "beras" exact; wos = gabah/beras digiling (id21190)', ['wos']),
    'aran': ('wasta', 'id27481 definisi "aran; jeneng" exact; id31240 = kelas kata (tembung aran)', ['nama', 'asma']),
    'kepriye': ('kados-pundi', 'id32036 definisi exact (pitakon caraning) + entry tertua', ['kaspundi', 'sepundi', 'prahpun']),
    'kowe': ('sampeyan', 'id27219 "panyebut marang wong kang diajak wawan gunem" — pas; note: hasil = sama dgn kata "sampeyan" yg sudah ada di SRT', ['mpéan']),
    'kuwat': ('kiyat', 'id17752 definisi "kelas, keconggah, kuwagang" = kuat; id44245 kuwawi variant', ['kuwawi']),
    'liya': ('sanes', 'id18069+18920 "séjé, dudu" — mayoritas entry; id19094 senes variant', ['senes']),
    'luwih': ('langkung', 'id18259 entry inti "turah (punjul)"; saklangkung = intensifier "luwih banget"', ['saklangkung']),
    'kabeh': ('sedaya', 'id11437 definisi "ora ana sing ora katut kapétung" exact; id44092 sadaya variant', ['sadaya']),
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
    'ngimpi': ('nyupena', 'id43932 definisi "ngimpi" exact (verba); supena (id6895) = mimpi (nomina)', ['supena']),
    'ngliwati': ('nglangkungi', 'id7158+20783 mayoritas (2/3)', ['nglintangi']),
    'iya': ('inggih', 'id11883+20871 mayoritas (2/3)', ['enggih']),
    'alangan': ('pambeng', 'id2127+25371 mayoritas (2/3)', ['pambengan']),
    'nggawa': ('mbekta', 'id20543 varian pertama (ejaan pepet standar krama)', ['mbeta']),
    'ngandhani': ('nyriyosi', 'id6543 entry tertua, definisi "nuturi, kandha marang" exact', ['ngendikani']),
    'menehi': ('nyukani', 'id9971 entry tertua, varian pertama', ['maringi', 'nyaosi', 'nukani']),
    'ngarep': ('ngajeng', 'varian pertama kedua entry; ngarsa = varian ke-2', ['ngarsa']),
    'mikir': ('menggalih', 'id10071 varian ke-2 (verba "nggalih/menggalih"); varian pertama manah dobel dgn nomina "isi ati" — pemakaian SRT verba berpikir', ['manah', 'nggalih']),
}

# EXCLUDE — kata dengan pasangan di JSON tapi TIDAK diganti (konteks beda makna).
# Key = field ngoko RAW (lowercase, diakritik dipertahankan).
EXCLUDE = {
    'catur': 'pemakaian SRT = permainan catur ("Catur dimainake"), bukan "berbicara" (krama wicanten/canten) — salah makna kalau diganti',
    'lawang': 'entry kamus id8427 = makna arkaik "butulaning omah (senthong) sing dianggo mlebu-metu" (krama konten = lubang), BUKAN "lawang"=pintu yg dipakai SRT ("mbukak lawang") — salah makna kalau diganti',
    'jaran': 'id15160 krama "kapal, titihan" tidak cocok utk kuda ("jaran prajurit"); krama "jaran" wajar di krama madya — diganti = salah makna',
    'lebu': 'id27239 entry mencampur makna debu ("bledug") + masuk ("menyang ing jero", krama lebet) — pemakaian SRT = debu; diganti = kabur makna',
    'nyilih': 'id6062 krama "nyambut" (menyambut) tidak pas utk meminjam ("nyilih pedhang") — salah makna',
    'malam': 'id9526 = makna lilin/pelita (asal tawon); pemakaian SRT = malam hari ("jam malam") — krama malam = bengi/dalu, bukan lilin',
    'si': 'id27503 entry gabungan noise; pemakaian SRT = komponen nama/jabatan ("Xuanfu Si") — diganti = merusak nama',
    'enom': 'id21797 krama "enèm" homofon dgn angka enem (6) — di audio makna kabur ("wong enom" -> terdengar "enem orang")',
    'kandha': 'id16375 krama "criyos" (menceritakan) tidak pas utk "kandha yen" (= berkata bahwa); krama tepat "ngendika/pajar" gak ada sbg pasangan bare',
    'cathetan': 'id44515 krama "pémutan" = kata langka batch-noise; "cathetan" wajar di krama madya',
    'ngétok': 'id32456 = makna "kétok, katon" (ngatingal); pemakaian SRT = mengetuk pintu ("ngetok tutup") — salah makna',
    'nyerèt': 'id32406 krama "ses" langka/tidak jelas; "nyeret" wajar di krama madya',
    'klambèn': 'id13893 krama "nganggérasukan" = verba "memakai pakaian"; pemakaian SRT = nomina ("Ganti klamben") — diganti merusak tata bahasa',
}


def norm_key(s):
    return re.sub(r'[êèé]', 'e', s.strip().lower())


def norm_out(s):
    """Normalisasi ejaan output: ê/è/é -> e (standar TTS, konsisten dgn input)."""
    return re.sub(r'[êèé]', 'e', s)


def first_variant(krama_field):
    """Varian pertama sebelum koma (field krama bisa berisi 'nedha, nyuwun, mundhut')."""
    return krama_field.split(',')[0].strip()


def load_pairs(json_path):
    """Load pasangan ngoko->krama dari jv.wiktionary.json.

    Return (pairs_single, pairs_multi, dup_info):
      pairs_single: {ngoko_low: krama_out}  (sudah override + first-variant + lowest-id)
      pairs_multi:  {ngoko_multi_low: krama_out} (phrase multi-kata)
      dup_info:     {ngoko: [(entry_id, krama_raw)]} utk laporan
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
        # resolusi varian:
        if ng in OVERRIDE:
            chosen = OVERRIDE[ng][0]
        elif ng in EXCLUDE:
            continue
        else:
            # first variant dari entry id terendah (inti kamus), sudah normalize
            chosen = norm_out(first_variant(entries_sorted[0][1]))
        key = norm_key(ng)
        if ' ' in ng:
            pairs_multi[key] = chosen
        else:
            pairs_single[key] = chosen
    return pairs_single, pairs_multi, dup_info


def build_regex(pairs_single, pairs_multi):
    """Regex longest-match-first: phrase multi-kata dulu, lalu kata tunggal.
    CASE-INSENSITIVE — kata kapital di awal kalimat (Telu, Aja, Wong) juga keganti.
    """
    all_keys = sorted(set(pairs_multi) | set(pairs_single), key=len, reverse=True)
    pattern = re.compile(
        r'(?<![a-zA-Z])(' + '|'.join(re.escape(k) for k in all_keys) + r')(?![a-zA-Z])',
        re.IGNORECASE,
    )
    return pattern


def replace_text(text, pattern, pairs_single, pairs_multi):
    """Ganti token dgn word-boundary, preserve kapital awal. Skip isi tag <...> {..}."""
    # proteksi tag HTML/an8: split dgn pertahanan tag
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
            # preserve kapitalisasi huruf pertama
            if m.group(0)[0].isupper():
                return rep[0].upper() + rep[1:]
            return rep
        out_parts.append(pattern.sub(_sub, part))
    return ''.join(out_parts)


def parse_srt_lines(content):
    """Return list baris dgn flag: is_index/is_timestamp/text (preserve urutan asli)."""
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('input', help='SRT Jawa (ngoko) input')
    ap.add_argument('--json', default=DEFAULT_JSON, help='path jv.wiktionary.json')
    ap.add_argument('--out', default=None, help='path output SRT krama')
    args = ap.parse_args()

    if not os.path.isfile(args.input):
        print(f'❌ Input tidak ada: {args.input}')
        sys.exit(1)
    if not os.path.isfile(args.json):
        print(f'❌ JSON tidak ada: {args.json}')
        sys.exit(1)

    base = os.path.splitext(os.path.basename(args.input))[0]
    out_path = args.out or os.path.join(
        os.path.dirname(os.path.abspath(args.input)) or '.', f'{base}-krama.srt')

    pairs_single, pairs_multi, dup_info = load_pairs(args.json)
    pattern = build_regex(pairs_single, pairs_multi)
    print(f'✓ Kamus: {len(pairs_single)} pasangan tunggal + {len(pairs_multi)} phrase multi-kata')

    content = open(args.input, encoding='utf-8-sig').read()
    lines, flags = parse_srt_lines(content)

    # hitung frekuensi token teks utk statistik
    text_join = ' '.join(l for l, fl in zip(lines, flags) if fl == 'text')
    tok_freq = Counter(re.findall(r"[a-zA-Zêèéāīūō'-]+", text_join.lower()))
    total_tokens = sum(tok_freq.values())

    replaced_counts = Counter()
    n_changed_lines = 0
    out_lines = []
    for ln, fl in zip(lines, flags):
        if fl != 'text':
            out_lines.append(ln)
            continue
        new = replace_text(ln, pattern, pairs_single, pairs_multi)
        # hitung apa yang keganti
        if new != ln:
            n_changed_lines += 1
            for m in pattern.finditer(ln.lower()):
                k = m.group(0)
                if k in pairs_single or k in pairs_multi:
                    replaced_counts[(k, (pairs_multi.get(k) or pairs_single.get(k)))] += 1
        out_lines.append(new)

    result = '\n'.join(out_lines)
    # normalize ê/è/é sisa di teks (bukan timestamp — tapi timestamp gak punya itu anyway)
    result = '\n'.join(
        norm_out(l) if fl == 'text' else l
        for l, fl in zip(result.split('\n'), flags)
    )
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(result)

    # ---- verifikasi timestamps + jumlah cue identik ----
    def extract_ts(s):
        return [l for l in s.split('\n') if ' --> ' in l]
    ts_in, ts_out = extract_ts(content), extract_ts(result)
    cues_in = len(ts_in)
    ts_ok = ts_in == ts_out
    print(f'✓ Cues: {cues_in} | timestamps identik: {"YES" if ts_ok else "TIDAK — CEK!"}')

    rep_tokens = sum(replaced_counts.values())
    print(f'✓ Token terganti: {rep_tokens}/{total_tokens} = {rep_tokens/total_tokens*100:.1f}% '
          f'({len(replaced_counts)} kata unik) | baris teks berubah: {n_changed_lines}')

    # ---- laporan ----
    rep_path = os.path.splitext(out_path)[0] + '-laporan.md'
    with open(rep_path, 'w', encoding='utf-8') as f:
        f.write(f'# Laporan Konversi Ngoko → Krama\n\n')
        f.write(f'- Input: `{os.path.basename(args.input)}` ({cues_in} cue)\n')
        f.write(f'- Output: `{os.path.basename(out_path)}`\n')
        f.write(f'- Kamus: `{os.path.basename(args.json)}` — SOURCE OF TRUTH, gak ada krama karangan AI\n')
        f.write(f'- Timestamps: {"IDENTIK ✓" if ts_ok else "BEDA ✗"} | Token terganti: '
                f'{rep_tokens}/{total_tokens} ({rep_tokens/total_tokens*100:.1f}%) | '
                f'Kata unik terganti: {len(replaced_counts)}\n')
        f.write(f'- Normalisasi ejaan: ê/è/é → e (standar TTS; input sudah plain e)\n\n')

        f.write('## Mapping dipakai (freq desc)\n\n')
        f.write('| ngoko | krama | freq | sumber |\n|---|---|---|---|\n')
        for (k, rep), c in sorted(replaced_counts.items(), key=lambda x: -x[1]):
            src = 'OVERRIDE (sens-matched)' if k in OVERRIDE else 'kamus first-variant'
            f.write(f'| {k} | {rep} | {c} | {src} |\n')

        f.write('\n## Kata ambigu yang DIGANTI via OVERRIDE (justifikasi + alternatif)\n\n')
        for ng, (rep, just, alts) in sorted(OVERRIDE.items()):
            if ng in replaced_counts or norm_key(ng) in replaced_counts:
                freq = tok_freq.get(ng, 0)
                f.write(f'- **{ng} → {rep}** ({freq}×): {just}. Alternatif: {", ".join(alts) if alts else "-"}\n')

        f.write('\n## Kata dengan pasangan tapi TIDAK diganti (EXCLUDE — konteks beda makna)\n\n')
        for ng, why in sorted(EXCLUDE.items()):
            f.write(f'- **{ng}** ({tok_freq.get(ng,0)}×): {why}\n')

        # kata SRT frekuens tinggi tanpa pasangan (perlu review user)
        no_pair = [(t, c) for t, c in tok_freq.most_common() if t not in pairs_single
                   and t not in pairs_multi and t not in EXCLUDE]
        f.write('\n## Kata TANPA pasangan di kamus (dibiarkan ngoko) — top 40\n\n')
        f.write('Kata-kata ini gak ada pasangan ngoko→krama di jv.wiktionary.json '
                '(bukan karena AI skip). Kalau mau, tambahkan di kamus lalu re-run.\n\n')
        f.write('| kata | freq | | kata | freq |\n|---|---|---|---|---|\n')
        half = (len(no_pair[:40]) + 1) // 2
        for i in range(half):
            l = no_pair[i]
            r = no_pair[i + half] if i + half < len(no_pair) else ('', '')
            f.write(f'| {l[0]} | {l[1]} | | {r[0]} | {r[1]} |\n')

        # multi-word phrase yang kepakai
        mw_used = [(k, v) for k, v in pairs_multi.items() if f' {k} ' in f' {text_join.lower()} ']
        f.write(f'\n## Phrase multi-kata kepakai ({len(mw_used)})\n\n')
        for k, v in sorted(mw_used):
            f.write(f'- {k} → {v}\n')

    print(f'✓ Laporan: {rep_path}')
    print(f'✓ Output : {out_path}')


if __name__ == '__main__':
    main()
