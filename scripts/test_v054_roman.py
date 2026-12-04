#!/usr/bin/env python3
"""Test v0.5.4: Roman numeral normalization — Bab I → Bab satu, II. → dua.
Run: python3 /home/z/my-project/scripts/test_v054_roman.py
"""
import sys
import importlib.util

sys.path.insert(0, '/home/z/my-project/scripts')
spec = importlib.util.spec_from_file_location('mix_audiobook', '/home/z/my-project/scripts/mix-audiobook-tui.py')
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

normalize_numbers_id = mod.normalize_numbers_id
_roman_to_int = mod._roman_to_int
_int_to_roman = mod._int_to_roman

print('=' * 70)
print('TEST 1: _roman_to_int — canonical valid Roman')
print('=' * 70)
valid = {
    'I': 1, 'II': 2, 'III': 3, 'IV': 4, 'V': 5, 'VI': 6, 'VII': 7, 'VIII': 8, 'IX': 9,
    'X': 10, 'XIV': 14, 'XIX': 19, 'XX': 20, 'XL': 40, 'L': 50, 'XC': 90, 'C': 100,
    'CD': 400, 'D': 500, 'CM': 900, 'M': 1000, 'MMXXVI': 2026, 'MMMD': 3500, 'MMMCMXCIX': 3999,
}
allok = True
for roman, expect in valid.items():
    got = _roman_to_int(roman)
    ok = got == expect
    allok = allok and ok
    print(f'  {roman:12s} → {got} (expect {expect}) {"✓" if ok else "✗"}')
# lowercase should also work (case-insensitive input)
for roman in ['i', 'ii', 'iii', 'iv', 'mmxxvi']:
    got = _roman_to_int(roman)
    print(f'  {roman:12s} (lower) → {got} {"✓" if got else "✗"}')
    allok = allok and bool(got)
print(f'  → {"ALL OK" if allok else "FAIL"}')

print()
print('=' * 70)
print('TEST 2: _roman_to_int — REJECT non-standard + invalid')
print('=' * 70)
invalid = ['ID', 'IC', 'VX', 'LC', 'DM', 'IIII', 'VV', 'XXXX', 'MMMM', 'AB', 'XYZ', '', '123']
for s in invalid:
    got = _roman_to_int(s)
    print(f'  {s!r:12s} → {got} {"✓ rejected" if got is None else "✗ SHOULD BE None"}')

print()
print('=' * 70)
print('TEST 3: normalize_numbers_id — keyword+Roman (Pattern 0a)')
print('=' * 70)
cases_a = [
    ('Bab I dimulai', 'Bab satu dimulai'),
    ('Bab II berikutnya', 'Bab dua berikutnya'),
    ('Bab III terakhir', 'Bab tiga terakhir'),
    ('Bab IV dari novel', 'Bab empat dari novel'),
    ('Chapter I begins', 'Chapter satu begins'),
    ('Volume II of the series', 'Volume dua of the series'),
    ('Pasal V undang-undang', 'Pasal lima undang-undang'),
    ('Bab X selesai', 'Bab sepuluh selesai'),
    ('bagian ii bab kedua', 'bagian ii bab kedua'),  # lowercase Roman NOT converted (by design — hindari false positive "di"=501, "mix"=1009)
    ('BAB III JUDUL', 'BAB tiga JUDUL'),  # uppercase keyword
    ('Musim I episode 1', 'Musim satu episode satu'),  # Roman + Arabic both
]
for inp, expect in cases_a:
    got = normalize_numbers_id(inp)
    ok = got == expect
    print(f'  {inp!r:42s} → {got!r}')
    print(f'  {"":42s}   expect {expect!r} {"✓" if ok else "✗ MISMATCH"}')

print()
print('=' * 70)
print('TEST 4: normalize_numbers_id — heading marker (Pattern 0b)')
print('=' * 70)
heading_input = "I. Pendahuluan\nII. Metode\nIII. Hasil\nIV. Kesimpulan"
got = normalize_numbers_id(heading_input)
print(f'  INPUT:\n{heading_input}')
print(f'  OUTPUT:\n{got}')
expected_lines = ['satu. Pendahuluan', 'dua. Metode', 'tiga. Hasil', 'empat. Kesimpulan']
for el in expected_lines:
    if el in got:
        print(f'  ✓ {el!r} present')
    else:
        print(f'  ✗ {el!r} MISSING')

print()
print('=' * 70)
print('TEST 5: normalize_numbers_id — false positive guard (jangan convert)')
print('=' * 70)
# Romawi tanpa keyword context → jangan convert (bisa nama/abbrev)
guard_cases = [
    'novel ini menarik',  # "i" di "ini" bukan Roman (word boundary)
    'dia pergi III kali',  # III standalone di prose — TIDAK dinormalisasi (ambigu)
    'Tolong MIX bahan',  # "MIX" tanpa keyword chapter — uppercase tapi no keyword
    'Richard III king',  # "III" tanpa keyword — TIDAK convert (bisa nama)
]
for inp in guard_cases:
    got = normalize_numbers_id(inp)
    print(f'  {inp!r:38s} → {got!r}')

print()
print('=' * 70)
print('TEST 6: normalize_numbers_id — mixed dengan angka Arab (regression check)')
print('=' * 70)
# Pastikan pattern Roman gak ganggu pattern lama
mixed = 'Bab I tahun 1945 harga Rp 50.000 ke-5'
got = normalize_numbers_id(mixed)
print(f'  INPUT : {mixed!r}')
print(f'  OUTPUT: {got!r}')
# Cek komponen: Bab I→Bab satu, 1945→words, Rp 50.000→words, ke-5→kelima
checks = ['Bab satu', 'rupiah', 'kelima']
for c in checks:
    print(f'  {"✓" if c in got else "✗"} {c!r} present')

print()
print('=' * 70)
print('ALL TESTS DONE')
print('=' * 70)
