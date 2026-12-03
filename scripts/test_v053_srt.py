#!/usr/bin/env python3
"""Test v0.5.3: split_srt_cues — split cue panjang → pendek per strategy.
Run: python3 /home/z/my-project/scripts/test_v053_srt.py
"""
import sys
import os
import importlib.util
import tempfile

sys.path.insert(0, '/home/z/my-project/scripts')
spec = importlib.util.spec_from_file_location('mix_audiobook', '/home/z/my-project/scripts/mix-audiobook-tui.py')
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
split_srt_cues = mod.split_srt_cues
_parse_srt_full = mod._parse_srt_full
_split_text_to_groups = mod._split_text_to_groups

# Sample SRT dengan cue panjang (simulasi whisper default output)
SAMPLE_SRT = """1
00:00:00,000 --> 00:00:08,500
Pada tahun seribu sembilan ratus empat puluh lima bangsa Indonesia merdeka setelah bertahun-tahun dijajah.

2
00:00:08,500 --> 00:00:15,200
Banyak orang datang ke lapangan untuk mendengarkan pembacaan teks proklamasi.

3
00:00:15,200 --> 00:00:18,000
Hari itu bersejarah.

"""

print('=' * 70)
print('TEST 1: _split_text_to_groups — 4 strategy')
print('=' * 70)
text = 'Pada tahun seribu sembilan ratus empat puluh lima bangsa Indonesia merdeka'
for strat in ('word_1', 'word_3', 'word_4', 'sentence'):
    groups = _split_text_to_groups(text, strat)
    print(f'  {strat:10s} ({len(groups)} groups): {groups}')

print()
print('=' * 70)
print('TEST 2: split_srt_cues — word_3 (default recommended)')
print('=' * 70)

tmpdir = tempfile.mkdtemp()
srt_in = os.path.join(tmpdir, 'test.srt')
with open(srt_in, 'w') as f:
    f.write(SAMPLE_SRT)

orig_cues = _parse_srt_full(srt_in)
print(f'  Original: {len(orig_cues)} cues')
for c in orig_cues:
    print(f'    [{c["start"]:.1f}-{c["end"]:.1f}] ({c["end"]-c["start"]:.1f}s) {c["text"][:50]}...')

out = os.path.join(tmpdir, 'test.word_3.srt')
ok = split_srt_cues(srt_in, 'word_3', out)
print(f'\n  split_srt_cues(word_3) → ok={ok}')
new_cues = _parse_srt_full(out)
print(f'  Split: {len(new_cues)} cues')
for c in new_cues:
    print(f'    [{c["start"]:.2f}-{c["end"]:.2f}] ({c["end"]-c["start"]:.2f}s) "{c["text"]}"')

# Verify contiguous (no gap/overlap)
print(f'\n  Contiguity check:')
gaps = 0
for i in range(1, len(new_cues)):
    gap = new_cues[i]['start'] - new_cues[i-1]['end']
    if abs(gap) > 0.001:
        print(f'    ⚠ gap/overlap at cue {i+1}: {gap:+.3f}s')
        gaps += 1
if gaps == 0:
    print(f'    ✓ All contiguous (no gap/overlap)')
# Verify last cue end == original last cue end
print(f'  Last cue end: {new_cues[-1]["end"]:.3f} (orig {orig_cues[-1]["end"]:.3f}) — {"✓ match" if abs(new_cues[-1]["end"] - orig_cues[-1]["end"]) < 0.001 else "✗ mismatch"}')

print()
print('=' * 70)
print('TEST 3: split_srt_cues — word_1 (karaoke-style)')
print('=' * 70)
out1 = os.path.join(tmpdir, 'test.word_1.srt')
split_srt_cues(srt_in, 'word_1', out1)
c1 = _parse_srt_full(out1)
print(f'  word_1: {len(c1)} cues (first 5):')
for c in c1[:5]:
    print(f'    [{c["start"]:.2f}-{c["end"]:.2f}] "{c["text"]}"')

print()
print('=' * 70)
print('TEST 4: split_srt_cues — sentence')
print('=' * 70)
outs = os.path.join(tmpdir, 'test.sentence.srt')
split_srt_cues(srt_in, 'sentence', outs)
cs = _parse_srt_full(outs)
print(f'  sentence: {len(cs)} cues:')
for c in cs:
    print(f'    [{c["start"]:.2f}-{c["end"]:.2f}] "{c["text"]}"')

print()
print('=' * 70)
print('TEST 5: split_srt_cues — default (no split, copy)')
print('=' * 70)
outd = os.path.join(tmpdir, 'test.default.srt')
split_srt_cues(srt_in, 'default', outd)
cd = _parse_srt_full(outd)
print(f'  default: {len(cd)} cues (should == original {len(orig_cues)})')

print()
print('=' * 70)
print('TEST 6: cue pendek tidak di-split (1 kata cue tetap 1 cue)')
print('=' * 70)
# Cue 3 di sample = "Hari itu bersejarah." (3 kata, pendek) → word_3 = 1 group, no split
short_cues = [c for c in new_cues if 'bersejarah' in c['text'].lower()]
print(f'  Cue "Hari itu bersejarah" word_3 → {len(short_cues)} cue (expected 1, no split)')
if short_cues:
    print(f'    ✓ {short_cues[0]["text"]}')

print()
print('=' * 70)
print('ALL TESTS DONE')
print('=' * 70)
