#!/usr/bin/env python3
"""test-omnivoice-clone-matrix.py v1.0 — AB matrix diagnosis 'ref clone BERANTAKAN' (omnivoice v0.7).

Pelajaran v0.4-v0.7: 4 round fix tebak-tebakan TANPA isolate variabel. Script ini
isolasi 1 variabel per config. Jalan di MAC (model cached ~/.cache/huggingface).

Usage (Mac ~/Dubbing/):
  cd ~/Dubbing && source venv/bin/activate
  python3 test-omnivoice-clone-matrix.py /path/ref.wav "/transkrip exact ref"

Output: ./omnivoice-matrix/<CONFIG>/cue-N.wav (5 cue Indonesia per config)
Dengar tiap folder (open -R omnivoice-matrix/<CONFIG>/) → verdict:
  - Voice konsisten antar cue? (tidak gonta-ganti)
  - Audio coherent (bukan noise/gibberish)?
  - Mirip ref?

Config matrix (isolate 1 variabel per step):
  A_ref_default32 : ref user 24k mono + pos_temp=5.0 guid=2.0 step=32  (DOCS DEFAULT)
  B_ref_pos0_32   : ref user 24k mono + pos_temp=0.0 guid=2.0 step=32  (isolate pos_temp)
  C_ref_v07_32    : ref user 24k mono + pos_temp=0.0 guid=3.0 step=32  (v0.7 params, step naik)
  D_ref_v07_16    : ref user 24k mono + pos_temp=0.0 guid=3.0 step=16  (v0.7 EXACT — baseline buruk)
  E_seed_pos0_32  : AUTO seed (model) → clone + pos_temp=0.0 guid=2.0 step=32 (in-distribution ref)
  F_seed_pos5_32  : AUTO seed (model) → clone + pos_temp=5.0 guid=2.0 step=32 (= v0.6.1 config, encode-once)

Diagnosis tree:
  A bagus + B bagus + C/D buruk  → guidance=3.0 penyebab (balik ke 2.0)
  A bagus + B/C/D buruk          → pos_temp=0 penyebab (greedy degenerate)
  D buruk + C bagus              → num_step=16 penyebab (kualitas)
  E/F bagus + A-D buruk          → REF USER yang bermasalah (format/kualitas/OOD) → pakai seed mode
  semua buruk                    → OmniVoice clone ID = fundamental limitasi → close eksperimen
"""
import hashlib
import os
import sys
import time

import numpy as np
import soundfile as sf
import torch

MODEL_ID = 'k2-fsa/OmniVoice'
NATIVE_SR = 24000
OUT_ROOT = os.path.join(os.getcwd(), 'omnivoice-matrix')

# 5 cue test Indonesia (beda panjang, beda konteks — 2-6s)
CUES = [
    'Selamat pagi, semoga hari ini menyenangkan untuk kita semua.',
    'Kami akan berangkat ke Jakarta besok pagi pukul tujuh.',
    'Harga tiket naik lima puluh ribu rupiah mulai minggu ini.',
    'Apakah kamu sudah makan siang bersama keluarga di rumah?',
    'Terima kasih banyak atas bantuan Anda selama ini, sampai jumpa lagi.',
]

# Seed text untuk config E/F (AUTO seed) — ~17 kata (~6-8s, README optimal 3-10s)
SEED_TEXT = ('Ini adalah suara percobaan untuk mengkloning karakter vokal. '
             'Suara ini akan dipakai membacakan seluruh naskah dari awal sampai akhir.')


def md5_file(path):
    h = hashlib.md5()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(8192), b''):
            h.update(chunk)
    return h.hexdigest()[:12]


def prepare_ref_24k(ref_audio, out_dir):
    """Standardize ref → 24kHz mono float32 WAV (sama dgn omnivoice v0.7.1 prepare_ref_audio_24k)."""
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, f'ref24k-{md5_file(ref_audio)}.wav')
    if os.path.isfile(out) and os.path.getsize(out) > 0:
        return out
    data, sr = sf.read(ref_audio, dtype='float32', always_2d=True)
    mono = data.mean(axis=1).astype(np.float32)
    if sr != NATIVE_SR:
        ratio = NATIVE_SR / sr
        idx = np.linspace(0, len(mono) - 1, max(1, int(len(mono) * ratio)))
        lo = idx.astype(np.int32)
        hi = np.minimum(lo + 1, len(mono) - 1)
        frac = (idx - lo).astype(np.float32)
        mono = (mono[lo] * (1 - frac) + mono[hi] * frac).astype(np.float32)
    sf.write(out, mono, NATIVE_SR, subtype='PCM_16')
    return out


def set_seed(seed=42):
    torch.manual_seed(seed)
    if torch.backends.mps.is_available():
        torch.mps.manual_seed(seed)
    np.random.seed(seed)


def generate(model, text, num_step, pos_temp, guidance, clone_prompt=None, language='id', speed=1.0):
    kwargs = dict(
        text=text, speed=speed, num_step=num_step,
        position_temperature=pos_temp, class_temperature=0.0,
        guidance_scale=guidance, language=language,
    )
    if clone_prompt is not None:
        kwargs['voice_clone_prompt'] = clone_prompt
    audio = model.generate(**kwargs)
    arr = audio[0] if isinstance(audio, list) else audio
    return np.asarray(arr, dtype=np.float32)


def run_config(model, label, num_step, pos_temp, guidance, clone_prompt, seed_audio_done):
    cfg_dir = os.path.join(OUT_ROOT, label)
    os.makedirs(cfg_dir, exist_ok=True)
    print(f'\n━━ {label}  (step={num_step}, pos_temp={pos_temp}, guid={guidance}, '
          f'ref={"AUTO-seed" if seed_audio_done else "user 24k"}) ━━')
    t0 = time.time()
    for i, text in enumerate(CUES, 1):
        out = os.path.join(cfg_dir, f'cue-{i}.wav')
        if os.path.isfile(out) and os.path.getsize(out) > 0:
            print(f'  [cue {i}/5] cached, skip')
            continue
        set_seed(42)
        try:
            arr = generate(model, text, num_step, pos_temp, guidance, clone_prompt)
            sf.write(out, arr, NATIVE_SR, subtype='PCM_16')
            print(f'  [cue {i}/5] {len(arr)/NATIVE_SR:.1f}s  ✓')
        except Exception as e:
            print(f'  [cue {i}/5] FAIL: {e}')
    print(f'  → {cfg_dir}  ({time.time()-t0:.0f}s)')


def main():
    ref_audio = None
    ref_text = None
    args = sys.argv[1:]
    if args:
        ref_audio = args[0]
        ref_text = args[1] if len(args) > 1 else ''
    else:
        # fallback: scan cwd + input dir untuk audio kandidat
        import glob
        cands = []
        for pat in ('*.wav', '*.mp3', '*.flac', '*.m4a'):
            cands += glob.glob(pat)
        for base in (os.path.expanduser('~/Dubbing'), '/Volumes/HDD/Dubbing/input',
                     '/Volumes/HDD/Dubbing/refs'):
            for pat in ('*.wav', '*.mp3', '*.flac', '*.m4a'):
                cands += glob.glob(os.path.join(base, pat))
        if cands:
            print('Kandidat ref audio:')
            for i, c in enumerate(cands[:15], 1):
                try:
                    info = sf.info(c)
                    print(f'  [{i}] {c}  ({info.frames/info.samplerate:.1f}s)')
                except Exception:
                    print(f'  [{i}] {c}  (?)')
            pick = input('Pilih nomor (enter=1): ').strip() or '1'
            ref_audio = cands[int(pick) - 1]
        if not ref_audio:
            print('Usage: python3 test-omnivoice-clone-matrix.py /path/ref.wav "transkrip exact"')
            sys.exit(1)
    if not ref_text:
        # v1.1: auto-load sibling .txt (mirror TUI select_voice pattern:
        # reff_laki_id.wav + reff_laki_id.txt → auto-load, no ketik manual)
        stem = os.path.splitext(ref_audio)[0]
        for ext in ('.txt', '.transcript', '.text'):
            sib = stem + ext
            if os.path.isfile(sib):
                with open(sib, 'r', encoding='utf-8-sig') as f:
                    ref_text = f.read().strip()
                print(f'✓ Auto-load ref_text dari: {sib}')
                break
    if not ref_text:
        ref_text = input(f'Transkrip exact ref "{os.path.basename(ref_audio)}" '
                         f'(ketik PERSIS apa yang diucapkan di ref): ').strip()
        if not ref_text:
            print('❌ ref_text wajib (OmniVoice butuh ini untuk alignment).')
            sys.exit(1)

    os.makedirs(OUT_ROOT, exist_ok=True)
    print(f'Output: {OUT_ROOT}')
    print(f'Ref    : {ref_audio}')
    print(f'RefTxt: "{ref_text[:60]}"')

    t0 = time.time()
    print(f'\nLoad OmniVoice (MPS/CPU auto)...')
    from omnivoice import OmniVoice
    device = 'mps' if torch.backends.mps.is_available() else 'cpu'
    model = OmniVoice.from_pretrained(MODEL_ID, device_map=device, dtype=torch.float32)
    print(f'  ✓ loaded ({time.time()-t0:.0f}s, device={device})')

    # Ref user → 24kHz mono
    ref24k = prepare_ref_24k(ref_audio, OUT_ROOT)
    print(f'Ref24k : {ref24k}')
    prompt_user = model.create_voice_clone_prompt(ref_audio=ref24k, ref_text=ref_text)
    print('✓ user voice prompt encoded')

    # AUTO seed (config E/F): generate seed dgn Auto Voice (in-distribution audio!)
    seed_wav = os.path.join(OUT_ROOT, 'auto-seed.wav')
    if not (os.path.isfile(seed_wav) and os.path.getsize(seed_wav) > 0):
        print('\nGenerate AUTO seed (Auto Voice Indonesian, in-distribution)...')
        set_seed(42)
        arr = generate(model, SEED_TEXT, 32, 5.0, 2.0, clone_prompt=None)
        sf.write(seed_wav, arr, NATIVE_SR, subtype='PCM_16')
        print(f'  ✓ {seed_wav} ({len(arr)/NATIVE_SR:.1f}s)')
    prompt_seed = model.create_voice_clone_prompt(ref_audio=seed_wav, ref_text=SEED_TEXT)
    print('✓ seed voice prompt encoded')

    # Matrix (urut: user-ref dulu, lalu seed)
    run_config(model, 'A_ref_default32', 32, 5.0, 2.0, prompt_user, seed_audio_done=False)
    run_config(model, 'B_ref_pos0_32', 32, 0.0, 2.0, prompt_user, seed_audio_done=False)
    run_config(model, 'C_ref_v07_32', 32, 0.0, 3.0, prompt_user, seed_audio_done=False)
    run_config(model, 'D_ref_v07_16', 16, 0.0, 3.0, prompt_user, seed_audio_done=False)
    run_config(model, 'E_seed_pos0_32', 32, 0.0, 2.0, prompt_seed, seed_audio_done=True)
    run_config(model, 'F_seed_pos5_32', 32, 5.0, 2.0, prompt_seed, seed_audio_done=True)

    print()
    print('═' * 70)
    print('✅ MATRIX SELESAI. Dengarkan per folder (Finder):')
    print(f'   open -R {OUT_ROOT}')
    print('═' * 70)
    print('Verdict per config (kirim ke AI):')
    print('  A_ref_default32 : voice konsisten? coherent? mirip ref?')
    print('  B_ref_pos0_32   : sama A? lebih stabil? atau rusak?')
    print('  C_ref_v07_32    : sama B?')
    print('  D_ref_v07_16    : (= v0.7 baseline, known bad) masih buruk?')
    print('  E_seed_pos0_32  : seed mode lebih baik dari ref user?')
    print('  F_seed_pos5_32  : (= v0.6.1 config) drift per cue?')
    print()
    print('Diagnosis tree ada di header script ini.')


if __name__ == '__main__':
    main()
