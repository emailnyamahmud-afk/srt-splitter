#!/usr/bin/env python3
"""Test v0.5.2: normalize_numbers_id + split_sentences_id + chunk_sentences.
Run: python3 -I /home/z/my-project/scripts/test_v052_text.py
"""
import sys
import importlib.util

# Add scripts dir to sys.path so config.py can be imported by the module
sys.path.insert(0, '/home/z/my-project/scripts')

# Load module dari file (nama file ada hyphen, gak bisa import biasa)
spec = importlib.util.spec_from_file_location('mix_audiobook', '/home/z/my-project/scripts/mix-audiobook-tui.py')
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
normalize_numbers_id = mod.normalize_numbers_id
split_sentences_id = mod.split_sentences_id
chunk_sentences = mod.chunk_sentences

print('=' * 70)
print('TEST 1: normalize_numbers_id — 9 pattern angka Indonesian')
print('=' * 70)

cases = [
    ('Uang Rp',           'Harga Rp 50.000 per buku.',         'Harga lima puluh ribu rupiah per buku.'),
    ('Uang Rp (no space)','Rp100.000 dibayar.',                'seratus ribu rupiah dibayar.'),  # 100.000 = 100000
    ('Uang $',            'It costs $100 today.',              'It costs seratus dolar today.'),
    ('Persen',            'Diskon 50% hari ini.',              'Diskon lima puluh persen hari ini.'),
    ('Persen desimal',    'Naik 50,5% tahun ini.',             'Naik lima puluh koma lima persen tahun ini.'),
    ('Ordinal ke-N',      'Di ke-5 lantai, ke-20 kursi.',      'Di kelima lantai, kedua puluh kursi.'),
    ('Tahun+an',          'Era 1990an dan 2000-an.',           'Era seribu sembilan ratus sembilan puluh an dan dua ribu an.'),
    ('Desimal comma',     'Nilai 3,14 adalah pi.',             'Nilai tiga koma satu empat adalah pi.'),
    ('Ribuan dot',        'Ada 50.000 orang dan 1.500.000 mobil.', 'Ada lima puluh ribu orang dan satu juta lima ratus ribu mobil.'),
    ('Desimal dot',       'Versi 1.5 sudah release.',          'Versi satu koma lima sudah release.'),
    ('Integer murni',     'Tahun 2026 dan 50 orang.',          'Tahun dua ribu dua puluh enam dan lima puluh orang.'),
    ('Abad',              'Pada abad ke-19 dan abad 20.',      'Pada abad kesembilan belas dan abad dua puluh.'),
]

ok = 0
fail = 0
for label, inp, expected in cases:
    result = normalize_numbers_id(inp)
    match = '✓' if result == expected else '✗'
    if result == expected:
        ok += 1
    else:
        fail += 1
    print(f'  {match} {label}')
    print(f'      IN : {inp}')
    print(f'      OUT: {result}')
    if result != expected:
        print(f'      EXP: {expected}')

print(f'\n  Summary: {ok}/{len(cases)} OK, {fail} fail')

print()
print('=' * 70)
print('TEST 2: split_sentences_id — abbreviation protection + edge case')
print('=' * 70)

test_texts = [
    ('Basic 2 kalimat',       'Saya pergi ke pasar. Dia beli buku.'),
    ('Abbreviasi dll.',       'Saya beli buku, pensil, dll. Dia pulang.'),
    ('Abbreviasi No.',        'Rumah No. 5 di Jl. Sudirman.'),
    ('Angka titik (ribuan)',  'Ada 50.000 orang. Mereka semua datang.'),
    ('Angka koma (desimal)',  'Nilai 3,14 adalah pi. Itu konstanta.'),
    ('Ellipsis',              'Dia berkata... dan pergi.'),
    ('Inisial',               'Buku oleh J.K. Rowling bagus. Saya suka.'),
    ('Multi kalimat',         'Satu. Dua. Tiga. Empat. Lima.'),
]

for label, text in test_texts:
    sentences = split_sentences_id(text)
    print(f'  {label}: {len(sentences)} kalimat')
    print(f'    IN : {text}')
    for i, s in enumerate(sentences):
        print(f'    [{i+1}] {s}')

print()
print('=' * 70)
print('TEST 3: chunk_sentences — merge kalimat pendek sampai ~300 char')
print('=' * 70)

long_text = ('Pada tahun 1945, bangsa Indonesia merdeka. Terjadi peristiwa besar '
             'di Jakarta. Banyak orang datang ke lapangan. Mereka berkumpul '
             'dengan penuh semangat. Kemudian dibacakan teks proklamasi oleh '
             'Sukarno. Hari itu menjadi sejarah penting bagi seluruh rakyat.')
chunks = chunk_sentences(long_text, max_chars=300)
print(f'  Input: {len(long_text)} char, {len(split_sentences_id(long_text))} kalimat')
print(f'  Output: {len(chunks)} chunk (max 300 char)')
for i, c in enumerate(chunks):
    print(f'    [{i+1}] ({len(c)} char) {c[:80]}{"..." if len(c)>80 else ""}')

print()
print('=' * 70)
print('TEST 4: normalize + split combined (simulasi audiobook text)')
print('=' * 70)

audiobook = ('''Pada abad ke-19, terjadi perang besar. Sekitar 50.000 orang
tewas dalam pertempuran itu. Kerugian diestimasi Rp 1.500.000.000
pada tahun 1890an. Persentase korban mencapai 75,5% dari total pasukan.
Jenderal Soedirman, pada usia ke-31, memimpin perang gerilya.''')

print('  INPUT:')
print(f'    {audiobook.replace(chr(10), " / ")}')
print()
normalized = normalize_numbers_id(audiobook)
print('  NORMALIZED (angka → words):')
print(f'    {normalized.replace(chr(10), " / ")}')
print()
sentences = split_sentences_id(normalized)
print(f'  SPLIT: {len(sentences)} kalimat')
for i, s in enumerate(sentences):
    print(f'    [{i+1}] {s}')

print()
print('=' * 70)
print(f'ALL TESTS DONE')
print('=' * 70)
