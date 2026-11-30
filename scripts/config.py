#!/usr/bin/env python3
"""
config.py — Config base path untuk semua TUI.

User workflow: terminal di SSD ~/Dubbing/, data di /Volumes/HDD/Dubbing/

Struktur:
  SSD ~/Dubbing/             → scripts + venv (cepat)
  HDD /Volumes/HDD/Dubbing/  → data (input, demucs, tts, mix, kamus, .env)

Kalau HDD gak ter-colok, semua TUI tampilkan pesan "Colok HDD dulu".
"""

import os
from pathlib import Path

# Base paths
SSD_HOME = Path.home() / 'Dubbing'           # SSD (scripts + venv)
HDD_BASE = Path('/Volumes/HDD/Dubbing')      # HDD (data)

# Subfolder HDD
INPUT_DIR = HDD_BASE / 'input'               # yt-dlp output (video, audio, srt)
DEMUCS_DIR = HDD_BASE / 'demucs'             # demucs output (no_vocals.wav)
TTS_DIR = HDD_BASE / 'tts'                   # edge-tts output (dub.wav, subs.srt, cache)
MIX_DIR = HDD_BASE / 'mix'                   # mix-tui output (final.mp4)
SHORTS_DIR = HDD_BASE / 'shorts'             # shorts-tui output (subfolder per film)
PARTS_DIR = HDD_BASE / 'parts'               # shorts-tui Part mode output (subfolder per film, 4-5 min per part)
MERGED_DIR = HDD_BASE / 'merged'             # merge-tui output (gabungan multi-video, 1 file panjang)
REVIEW_DIR = HDD_BASE / 'review'             # review-mix-tui output (review film)
KONTEN_DIR = HDD_BASE / 'konten'             # konten-tui output (konten sejarah, images→video)
MANIM_SHORTS_DIR = HDD_BASE / 'manim-shorts' # manim-shorts-tui output (infografis Shorts, WAV+SRT→video)
AUDIOBOOK_DIR = HDD_BASE / 'audiobook'       # mix-audiobook-tui output (audiobook MP4 per bab, TUI #21)
AUDIOBOOK_INPUT_DIR = INPUT_DIR / 'audiobook' # mix-audiobook-tui input (HDD/input/audiobook/{judul}/season-N/)

# SSD temp (untuk edge-tts v7.6+): cache per-cue + lock + WAV generate di SSD (cepat IO ribuan MP3)
# HDD tetap arsip final (TTS_DIR) — WAV di-move ke HDD di akhir setelah user konfirmasi.
# Cache persistent di SSD untuk resume (kalau user belum klik hapus = cache tetap untuk cue yg sudah generate).
TTS_WORK_DIR = SSD_HOME / '.tts-work'        # edge-tts temp: cache + lock + WAV generate (SSD cepat)

# Kamus + config
KAMUS_JSON = SSD_HOME / 'jv.wiktionary.json' # Kamus di SSD (kecil, cepat load)
ENV_FILE = HDD_BASE / '.env'                 # Supabase credentials di HDD

# Scripts
SCRIPTS_DIR = SSD_HOME                       # scripts di SSD


def ensure_hdd():
    """Cek apakah HDD ter-colok. Kalau gak, tampilkan pesan."""
    if not HDD_BASE.exists():
        print('\n❌ HDD eksternal tidak ter-colok!')
        print(f'   Folder tidak ditemukan: {HDD_BASE}')
        print('   Colok HDD eksternal, lalu jalankan ulang.')
        return False
    
    # Buat subfolder kalau belum ada
    for d in [INPUT_DIR, DEMUCS_DIR, TTS_DIR, MIX_DIR, SHORTS_DIR, PARTS_DIR, MERGED_DIR, REVIEW_DIR, KONTEN_DIR, MANIM_SHORTS_DIR, AUDIOBOOK_DIR]:
        d.mkdir(parents=True, exist_ok=True)
    return True


def ensure_kamus():
    """Cek apakah kamus JSON ada. Kalau gak, tampilkan download command."""
    if not KAMUS_JSON.exists():
        print(f'\n❌ Kamus tidak ditemukan: {KAMUS_JSON}')
        print('   Download:')
        print(f'   curl -L -o {KAMUS_JSON} \\')
        print(f'     "https://raw.githubusercontent.com/emailnyamahmud-afk/srt-splitter/main/public/jv.wiktionary.json"')
        return False
    return True


def load_env():
    """Load .env dari HDD (kalau ada)."""
    if not ENV_FILE.exists():
        return False
    with open(ENV_FILE, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, _, val = line.partition('=')
                os.environ[key.strip()] = val.strip()
    return True
