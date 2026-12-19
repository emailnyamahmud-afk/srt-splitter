# AGENTS.md

> Dibaca AI di awal setiap session. Update: 19 Nov 2026.

## Anti-Amnesia Protocol

1. Baca duluan: AGENTS.md, README.md, PROJECT_RULES.md, scripts/README.md, scripts/config.py
2. Jangan ngandalkan memory context — context panjang = amnesia
3. Setiap sesi WAJIB update docs + commit + push
4. **Jangan tebak struktur folder — baca config.py LENGKAP (17 path constants, semua dipakai TUI berbeda)**
5. **Paham 3 LOKASI berbeda** (jangan campur aduk):
   - **Repo srt-splitter** (folder git, untuk DEV): sandbox AI `/home/z/my-project/`, Mac user `~/srt-splitter/` (kalau clone). Edit code + docs + push GitHub.
   - **User working dir** (tempat TUI jalan): Mac user `~/Dubbing/` (SSD, scripts + venv) + `/Volumes/HDD/Dubbing/` (HDD, data). Scripts didownload dari repo `scripts/*.py` via curl.
   - **Web app Vercel**: https://srt-splitter.vercel.app/ (deploy dari `src/` repo, terpisah dari TUI pipeline Dubbing).
6. Cek git log untuk state terakhir
7. **TUI baru WAJIB update tabel "N TUI" di 4 docs: AGENTS.md, PROJECT_RULES.md, scripts/README.md, README.md root**
8. **Cek file yang sudah ada di repo (`git ls-tree origin/main scripts/`) sebelum pilih nomor TUI baru** — jangan pakai nomor yang sudah dipakai
9. **Workflow: AI sandbox → push GitHub → user pull (kalau repo clone) / curl (kalau working dir) → test → kalau error → AI fix → push GitHub**
10. **AI kerja di repo** (`/home/z/my-project/` sandbox): edit `scripts/*.py` (TUI Python), edit docs, edit `src/` (web app Next.js), commit + push. **JANGAN** bikin file di `~/Dubbing/` (itu USER working dir, AI tidak punya akses langsung).


## Project: SRT Splitter + Dubbing Multi-Bahasa

Pipeline dubbing bahasa eksternal → Indonesia / Jawa / Sunda.
- ID: jalan end-to-end (12 TUI production + supertonic #20 production candidate + 6 untested: review-mix #13, konten #14, gemini-tts #15, talkinghead #16, manim-shorts #17, piper #18; voicestudio #19 SLOW, omnivoice DEPRECATED)
- Jawa: pipeline dub (gemini-tts-tui v1.1 SRT mode) + narasi (gemini-tts-tui v1.1 Narration mode) jalan
- Sunda: nunggu kamus Supabase

## 22 TUI

| # | TUI | Status |
|---|-----|--------|
| 1 | yt-dlp-tui v6.6.1 (MP4+MP3+multi-SRT ID+EN, default 1080p, SABR bypass + n-challenge fix + tv+cookies reload fix) | ✅ |
| 2 | demucs-tui | ✅ |
| 3 | kamus-tui v16 | ✅ (audit) |
| 4 | Web app | ⚠ Prototype |
| 5 | SRT editor (web) | ⏳ Pending |
| 6 | edge-tts-tui v7.6 (SRT + Narasi mode, ID only, paralel-safe, SSD work + HDD arsip split 29 Nov 2026) | ✅ Production default |
| 7 | mix-tui v3.11.7 (force 1080p + audio 48000Hz stereo + 1:1 square mode + fix ffmpeg-full keg-only path detection + stderr capture) | ✅ (1:1 VLC confirmed 14 Nov 2026; v3.11.7 fix ffmpeg 9.x Mac 21 Nov 2026) |
| 8 | whisper-tui v2.2 (Metal GPU, fix search model path 29 Nov 2026) | ✅ |
| 9 | srt-editor-tui v1.0.0 | ✅ |
| 10 | shorts-tui v1.1 (Shorts + Part) | ✅ |
| 11 | shorts-csv-tui v1.0 | ✅ |
| 12 | merge-tui v1.9 (full format detect, stream copy / standardize) | ✅ VLC confirmed |
| 13 | review-mix-tui v1.0 (review film: potong + narasi + overlay) | ⚠ UNTESTED (code di GitHub, belum diuji di Mac) |
| 14 | konten-tui v1.0 (konten sejarah: images → video + narasi + Ken Burns) | ⚠ UNTESTED (code di GitHub, belum diuji di Mac) |
| 15 | **gemini-tts-tui v1.1** (SRT + Narasi, ID + JV, OPSI TAMBAHAN) | ⚠ UNTESTED (code di GitHub, belum diuji di Mac) |
| 16 | **talkinghead-tui v1.0** (SadTalker via Replicate, green screen preserved) | ⚠ UNTESTED (code di GitHub, belum diuji di Mac) |
| 17 | **manim-shorts-tui v0.1** (WAV + SRT → infografis Shorts video, manim animation) | ⚠ UNTESTED (sandbox OK 19 Nov 2026 + fix 21 Nov 2026, belum diuji di Mac) |
| 18 | **piper-tts-tui v0.2** (TTS LOKAL offline via Piper TTS VITS ONNX, GPU Metal CoreML EP, SRT + Narasi mode, Python API) | ⚠ UNTESTED (sandbox fungsi core OK 22 Nov 2026, generate test pending HF rate-limit sandbox, belum diuji di Mac) |
| 19 | **voicestudio-tts-tui v1.0** (TTS via VoiceStudio local API localhost:3900, 4 voice profile anton/sari ID+JV, GPU Metal CoreML) | ⚠ SLOW (user test 23 Nov 2026: suara bagus sesuai reff, tapi 16s SRT = 8 menit. VoiceStudio API per-cue HTTP overhead) |
| 20 | **supertonic-tts-tui v0.5** (TTS LOKAL Supertone Supertonic 3 ONNX, 10 voice builtin M1-M5/F1-F5, deterministic no drift, RTF ~0.012 = ~100x OmniVoice. v0.2: SRT Pro mode multi-voice auto-gender via inaSpeechSegmenter. v0.3: Smart Fit adopt edge-tts v7.6 pattern + hapus TRUNCATE. v0.4: fix cue terpotong di akhir — TRIM_TAIL -20 + cap 2.0x + TRUNCATE re-introduce. v0.5: SRT mode = speed=cap untuk SEMUA cue, DILARANG natural — user explicit "USER MAU PAKE 1.5 TITIK, natural hanya mode non-srt") | ✅ Production candidate (user VLC test 23 Nov 2026: sangat bagus, jauh lebih bagus dari edge-tts, ID laki+perempuan OK. 1jam SRT ~30menit. v0.5 fix AI salah hormati pilihan user 30 Nov 2026 pending retest. v0.2 Pro mode pending Mac test) |
| 21 | **mix-audiobook-tui v0.5.4** (Audiobook MP4 generator: text/WAV + thumbnail → MP4 static image + burn subtitle + optional backsound + optional logo. 3 mode auto-detect: A text→supertonic/edge-tts→whisper→render / B wav→whisper→render / C ready→render. v0.3 hardware encoder h264_videotoolbox. v0.4 backsound SRT-driven ducking. v0.4.1 hapus Ken Burns. v0.4.2 cosine S-curve fade. v0.4.3 logo overlay. v0.4.4 backsound constant mode. v0.4.5 pilih range bab. v0.4.6 live transcript. v0.4.8 audit fix. v0.5.0 edge-tts engine. v0.5.1 supertonic voice picker 10 voice. v0.5.2 supertonic: sentence split + number normalize num2words, crossfade 150ms. v0.5.3 SRT cue split (word_3 default, fix subtitle memenuhi layar). v0.5.4 Roman numeral normalize — fix "Bab I dibaca i": pre-convert Roman→int→words sebelum num2words (num2words tidak handle Roman, AttributeError. Pattern 0a keyword+Roman Bab/Chapter/Volume/Pasal dll, 0b heading I./II). Uppercase Roman only, canonical validate) | ✅ Production (VLC verified 03 Dec 2026 v0.5.2+v0.5.3: pipeline 9m39s, MP4 158.7MB, suara lumayan natural + SRT nyaman dibaca. v0.5.4 sandbox test 6/6 passed, pending user retest Roman fix) |
| 22 | **krama-tui v1.0** (konversi SRT Jawa ngoko→krama via jv.wiktionary.json + tambah kosakata manual, timestamps preserve, OVERRIDE+EXCLUDE anti-salah-makna, top 100 kata tanpa pasangan = panduan lengkapi bertahap, backup prune max 5) | ✅ Production (user Mac test 19 Dec 2026: OK, SRT krama terbangun di Mac; sandbox test 29/29) |

**Eksperimen TTS (TIDAK bernomor, DEPRECATED):**
- `omnivoice-tts-tui.py v0.7` — ❌ DEPRECATED (user VLC test 23 Nov 2026: ref clone BERANTAKAN, v0.7 fix 3 lapis encode-once+pos_temp=0+guidance=3 TIDAK solve drift. Pakai supertonic-tts-tui #20 sebagai pengganti). Script tetap di repo untuk referensi.

## TUI #13: review-mix-tui v1.0 — Review film (UNTESTED, code di GitHub belum diuji di Mac)

Input: MP4 + timestamps.json (dari Z.ai skill) + narasi.wav (dari edge-tui v7.5 / gemini-tui v1.1 Narration)
Output: `HDD/review/review-final.mp4` (video terpotong + audio narasi + text overlay per adegan)

4 fase: potong MP4 per segment → concat → generate overlay SRT → mix video + narasi + burn overlay.

## TUI #14: konten-tui v1.0 — Konten sejarah (production)

Input: narasi.wav + timestamps.json (dari Z.ai skill) + folder images (dari Google Flow) + (opsional) backsound.mp3
Output: `HDD/konten/konten-final.mp4` (1920x1080, Ken Burns effect, text overlay, audio narasi + backsound)

5 fase: load images → Ken Burns per image → overlay SRT → concat → mix video + narasi + backsound + burn overlay.

## TUI #15: gemini-tts-tui v1.1 — OPSI TAMBAHAN Gemini 3.8 Flash TTS

**BUKAN pengganti edge-tts-tui v7.5.** edge-tts-tui v7.5 tetap production default (Indonesia only).
gemini-tts-tui untuk skenario yang Edge kurang bagus / tidak support:
- Bahasa Jawa (krama/ngoko) — user sudah test Cruz + jawa-halus-mc, hasil bagus
- Karakter suara spesifik (MC/adat, narator dokuser, dialog dramatis)
- Bahasa eksotis (Italia, Jepang, dll) yang tidak ada di Edge TTS

**2 Mode (mirror edge-tts-tui v7.5 pattern)**:
- **SRT mode** (7 step TUI): SRT → output → bahasa → voice → instruction → Smart Fit → prefix
  → Output: `HDD/tts/{prefix}-audio-id-dub.wav` (24kHz mono 16-bit, mix-tui compatible)
- **Narration mode** (6 step TUI): naskah.txt → output → bahasa → voice → instruction → rate
  → Output: `HDD/tts/{stem}-narasi.wav` (48kHz stereo 16-bit, review-mix-tui / konten-tui compatible)

**Bahasa**: Indonesia (id) + Jawa (jv). Instruction template filter per bahasa pilihan.

**Pipeline integrasi**:
- SRT mode → feed `mix-tui` (sama dengan edge-tts SRT output)
- Narration mode → feed `review-mix-tui` (review film) atau `konten-tui` (konten sejarah) atau `talkinghead-tui` (talking head video)
- Edge Narasi (ID) → review-mix-tui (review film ID) atau konten-tui (konten ID)
- Gemini Narasi (JV) → review-mix-tui (review film JV) atau konten-tui (konten JV) atau talkinghead-tui (talking head JV)

**Setup**: `echo "GEMINI_API_KEY=AIza..." >> /Volumes/HDD/Dubbing/.env`
**Pakai**: `python3 gemini-tts-tui.py`
**Detail**: lihat `scripts/GEMINI_TTS.md`

## TUI #16: talkinghead-tui v1.0 — SadTalker via Replicate (green screen preserved)

**BUKAN pipeline dubbing** — untuk workflow KONTEN (bukan film).
talkinghead-tui untuk bikin talking head video dari:
- Foto green screen half-body (mis. Amat dengan blangkon + batik)
- Audio narasi Jawa (dari gemini-tts-tui v1.1 Narration mode JV)

Output: MP4 talking head dengan **green screen DIPERTAHANKAN** (preprocess=full).
User edit manual: chroma key → composite background → final-konten.mp4 (siap YouTube).

**Backend**: Replicate.com `cjwbw/sadtalker` (A100 80GB, ~17 detik per run, ~$0.05-0.20 per video).
Kenapa cloud (BUKAN M1 lokal)? SadTalker di M1: Python 3.8 strict, hardcode CUDA, MPS support partial (Issue #526 open), community bilang "very slow". Effort install + patch tidak worth it.

**Preprocess mode `full`**: animasi wajah → paste back ke ORIGINAL background → green screen dipertahankan.
Alternatif mode `crop` = face only (gak cocok green screen).

**Setup**: `echo "REPLICATE_API_TOKEN=r8_xxx" >> /Volumes/HDD/Dubbing/.env`
**Pakai**: `python3 talkinghead-tui.py` (6 step TUI: foto → audio → output → preprocess → still → enhancer)
**Detail**: lihat `scripts/TALKINGHEAD.md`

## TUI #17: manim-shorts-tui v0.1 — Shorts infografis (WAV + SRT → manim video)

**Konten original (BUKAN dubbing).** Generate video Shorts vertical 9:16 dari WAV narasi + SRT, dengan animasi manim (premium look, gratis, tanpa model AI video mahal).

Input:
- WAV (dari edge-tts-tui Narration / gemini-tts-tui Narration / manual ElevenLabs)
- SRT (dari whisper-tui #8, atau TTS-generated SRT)

Output: `HDD/manim-shorts/{stem}-shorts.mp4` (1080x1920 vertical, 30fps, h264, manim animation + WAV audio muxed)

Cara kerja:
1. Parse SRT → segments [{start, end, text, duration}]
2. Generate manim script temp dengan Scene per segment (charcoal bg `#1C1C2E`, FadeIn whole text 0.3s + word-by-word highlight via t2c+Transform + FadeOut 0.2s, wrap_text ke multiple lines + adaptive font size 56/48/40)
3. Render manim → video-only MP4 (no audio)
4. Mux video + WAV → final MP4 (ffmpeg, video stream copy + audio aac)
5. Cleanup temp

Render time: ~0.9x realtime (30s video ≈ 26s render, sandbox Linux CPU-only tested 21 Nov 2026 fix clipping+highlight, commit 1623907). Di Mac M1 expected sama atau lebih cepat.

**Install**: `pip3 install manim questionary` + `brew install cairo pango ffmpeg` (Mac system deps). Nggak butuh LaTeX (pakai Text class Pango, bukan Tex/MathTex). Opsional: `brew install font-noto-sans` untuk font default TUI ini.
**Pakai**: `python3 manim-shorts-tui.py` (4 step TUI: WAV → SRT → output → konfirmasi)
**Sandbox tested**: 19 Nov 2026 (v0.1 initial) + 21 Nov 2026 (fix clipping+highlight, commit 1623907), dummy WAV 30s + 8 SRT segments → MP4 1.5MB, 30.0s perfect sync, h264 1080x1920 30fps + aac 48kHz stereo. Fix 21 Nov: edgeClip 0% (text fit width via wrap_text), highlight yellow berpindah per kata via t2c+Transform (manim CE Text set_color di slice NGGAK jalan, harus pakai t2c). Belum diuji di Mac user.

## TUI #18: piper-tts-tui v0.2 — TTS LOKAL offline (Piper VITS ONNX, GPU Metal)

**BUKAN pengganti edge-tts-tui v7.5.** edge-tts-tui v7.5 tetap production default (Azure neural superior, voice Ardi+Gadis). piper-tts-tui untuk skenario **OFFLINE murni** (tanpa internet sama sekali — mode pesawat, laut, hemat bandwidth).

**Adopsi dari 2 TUI existing (pattern hybrid):**
- whisper-tui v2.1 → pattern LOCAL MODEL: `find_piper()` binary CLI + `find_voice_models()` scan folder lokal untuk `.onnx` + `.onnx.json` pair (mirror `find_whisper_cli` + `find_model`).
- edge-tts-tui v7.5 → algoritma TTS: `parse_srt`, `smart_fit_cue` (per-cue generate + stretch/compress fit durasi), `trim_silence_asymmetric`/`peak_normalize`/`fade`, `mix_into_buffer`, cache key + lock file, 2 mode (SRT + Narasi).

**Backend**: Piper TTS (`pip install piper-tts`, v1.8.0) — VITS neural TTS, model ONNX dari HuggingFace `rhasspy/piper-voices`. 100% offline setelah model download sekali.

**v0.2 GPU Metal (CoreML EP)**: Switch dari CLI subprocess (v0.1) → Python API (`PiperVoice`) supaya bisa pilih onnxruntime ExecutionProvider. `PiperVoice.load()` cuma support `use_cuda` (CUDA) — untuk CoreML/Metal di M1, **bypass `load()`**: baca config JSON sendiri + bangun `onnxruntime.InferenceSession(providers=['CoreMLExecutionProvider', 'CPUExecutionProvider'])` + construct `PiperVoice(session=..., config=...)` langsung. CoreML EP = Metal GPU di Apple Silicon (M1/M2/M3), Mac gak panas, lebih cepat (mirip mix-tui GPU path). Fallback CPU otomatis kalau operator tertentu gak support CoreML. Bonus: model load SEKALI per session (v0.1 CLI reload model per cue = lambat) — speedup besar untuk SRT ribuan cue. Output audio langsung float32 array (no temp WAV + ffmpeg decode roundtrip). GPU check: `python3 -c "import onnxruntime;print(onnxruntime.get_available_providers())"` → harus ada `CoreMLExecutionProvider` di Mac M1.

**Validasi approach**: subtitlekit.com (web SRT-to-audio yang user temukan) pakai approach SAMA PERSIS — screenshot konfirmasi: "93 MB AI voice model downloads once, then stays cached, works with no internet connection" + "each cue's narration is stretched or compressed to fit the original cue duration". subtitlekit kemungkinan = Piper compiled ke WASM. TUI lokal kita pakai model yang sama persis, via binary Python (lebih cepat dari WASM browser, akses Metal GPU M1).

**2 Mode (mirror edge-tts-tui v7.5)**:
- **SRT mode** (7 step TUI): SRT → output → voice → rate (length-scale) → Smart Fit → prefix
  → Output: `HDD/tts/{prefix}-audio-id-dub.wav` (24kHz mono 16-bit, mix-tui compatible)
- **Narration mode** (6 step TUI): naskah.txt → output → voice → rate → filename
  → Output: `HDD/tts/{stem}-narasi.wav` (48kHz stereo 16-bit, review-mix/konten/talkinghead/manim-shorts compatible)

**Voice ID awal** (dari HuggingFace rhasspy/piper-voices):
- `id_ID-gadis-medium` (perempuan, ~63MB) ✅
- `id_ID-ml-medium` (MMS multilingual, netral, ~63MB) ✅
- (voice lain kalau di-download user ke ~/Dubbing/piper-voices/, auto-detect via find_voice_models)

**Jawa**: edge-tts-tui v7.5 sudah support JV (`jv-ID-DimasNeural` laki + `jv-ID-SitiNeural` perempuan). Piper TTS belum punya model JV (low-resource). piper-tts-tui fokus ID saja; JV tetap pakai edge-tts-tui.

**Trade-off vs edge-tts-tui v7.5**: + 100% offline (no internet/key/429), + latensi ~0.3-0.5s/cue (lokal vs ~1-2s network), - voice ID terbatas (gadis+MMS vs Ardi+Gadis neural), - kualitas VITS bagus tapi sedikit di bawah Azure, - tidak support pitch (piper cuma length-scale).

**Setup user** (Mac ~/Dubbing/):
```
pip3 install piper-tts questionary numpy     # piper-tts = Python package, provides `piper` CLI
mkdir -p ~/Dubbing/piper-voices && cd ~/Dubbing/piper-voices
curl -LO https://huggingface.co/rhasspy/piper-voices/resolve/main/id/id_ID/gadis/medium/id_ID-gadis-medium.onnx
curl -LO https://huggingface.co/rhasspy/piper-voices/resolve/main/id/id_ID/gadis/medium/id_ID-gadis-medium.onnx.json
```
**Pakai**: `cd ~/Dubbing && source venv/bin/activate && python3 piper-tts-tui.py`

**Sandbox tested**: 22 Nov 2026 — compile OK, fungsi core semua verified (parse_srt, normalize, cache_key, format_length_scale, find_voice_models scan, label_for_voice, piper CLI binary detect). End-to-end generate test BLOCKED karena HuggingFace rate-limit sandbox IP (429, sandbox tidak bisa download model 63MB). Generate test pending di Mac user (no rate limit di Mac).


## TUI #19: voicestudio-tts-tui v1.0 — TTS via VoiceStudio local API (SLOW)

**BUKAN production default.** VoiceStudio desktop app jalan di localhost:3900, TUI panggil via HTTP. 100% lokal, GPU Metal (CoreML) di Mac M1, no API key, no rate limit. Voice source: VoiceStudio `/profiles` (user sudah buat 4 voice: anton_id, sari_id, anton_jw, sari_jw).

**2 Mode (mirror edge-tts-tui v7.5)**:
- **SRT mode** (6 step): SRT → output → voice → smart fit cap → prefix → generate → Output: `HDD/tts/{prefix}-audio-id-dub.wav` (24kHz mono 16-bit, mix-tui compat)
- **Narration mode** (5 step): naskah.txt → output → voice → speed → filename → Output: `HDD/tts/{stem}-narasi.wav` (48kHz stereo 16-bit)

**User verdict 23 Nov 2026**: suara bagus sesuai reff di profil (VoiceStudio voice cloning works), TAPI **LAMBAT** — 16s SRT (10 cue) = 8 menit generate. Per-cue HTTP overhead ke VoiceStudio API. Edge-tts-tui v7.5 generate 2jam SRT = 3-5jam (TUI hidup), VoiceStudio sama lambatnya.

**Status**: ⚠ SLOW — tidak production. Voice cloning quality bagus tapi speed tidak viable untuk dubbing film panjang. Superseded oleh supertonic-tts-tui #20 (cepat + deterministic).

**Setup**: install VoiceStudio desktop app, buat voice profiles (anton_id, sari_id, anton_jw, sari_jw) via app GUI. App jalan di localhost:3900.
**Pakai**: `cd ~/Dubbing && source venv/bin/activate && python3 voicestudio-tts-tui.py`


## TUI #20: supertonic-tts-tui v0.2 — TTS LOKAL Supertone Supertonic 3 (PRODUCTION CANDIDATE)

**Model sama persis yg dipakai subtitlekit.com untuk Bahasa Indonesia** (`tts-supertonic`). Supertone Supertonic 3 — flow-matching latent TTS, ONNX, ~99M params, 10 voice builtin (M1-M5 male + F1-F5 female), deterministic (NO drift by design — fixed voice prototypes), 31 bahasa incl `id` (WER 1.34).

**User verdict 23 Nov 2026 (VLC confirmed)**:
- ✅ "Sangat bagus, jauh lebih bagus dari edge-tts"
- ✅ Audio ID bagus, baik laki (M1/M5) maupun perempuan (F1-F5)
- ✅ Cepat: 16s SRT (10 cue) = 9.6s generate (model cached). Skala 1jam SRT ~30menit = sekompetitif subtitlekit web (30menit), tanpa upload.
- ✅ Deterministic: cue 1 vs 5 vs 10 suara SAMA (no drift — fix masalah utama OmniVoice berantakan)
- ⏳ Pending: long-cue duration test (cue padat >5s)

**Backend**: `pip install supertonic` 1.3.x. Model ~400MB download sekali ke `~/.cache/supertonic3/` (auto_download=True). 100% offline setelah itu. API: `tts.synthesize(text, voice_style=style, total_steps=8, speed=1.0, lang='id')` → (wav, duration). Native 44100Hz, resample ke 24000Hz (SRT) / 48000Hz (narasi).

**2 Mode (mirror edge-tts-tui v7.5)**:
- **SRT mode** (6 step): SRT → output → voice (M1-M5/F1-F5) → smart fit → prefix → generate → Output: `HDD/tts/{prefix}-audio-id-dub.wav` (24kHz mono 16-bit, mix-tui compat)
- **Narration mode** (6 step): naskah.txt → output → voice → speed → filename → generate → Output: `HDD/tts/{stem}-narasi.wav` (48kHz stereo 16-bit, review-mix/konten/talkinghead/manim-shorts compat)

**Smart Fit v0.5** (SRT mode = speed=cap untuk SEMUA cue, DILARANG natural 30 Nov 2026 malam): User complaint v0.3/v0.4: "AI TIDAK MENGHORMATI PILIHAN USER, USER MAU PAKE 1.5 TITIK, DILARANG KERAS NATURAL. di supertonic mode srt = tidak ada natural, natural hanya mode non-srt." AI salah: v0.3/v0.4 adopt edge-tts pattern (Pass 1 natural speed=1.0, kalau need>1.0 regenerate speed=min(need, cap)) → cap = speed MAKSIMAL. User pilih cap=1.5 = speed WAJIB untuk semua cue, BUKAN maksimal. Code pakai natural (speed=1.0) untuk cue need<=1.0 = MELANGGAR pilihan user. v0.5 fix: smart_fit_cue generate LANGSUNG dengan speed=cap (user choice, default 1.5) untuk SEMUA cue SRT. Hapus Pass 1 natural + need check. Cap default revert 2.0x → 1.5x (user explicit mau 1.5). Update label: "Smart Fit speed (SRT mode — speed WAJIB untuk semua cue, no natural)" bukan "cap (max speed)". Natural (speed=1.0) HANYA di Narasi mode (main_narration). Loop mix inline tetap TRUNCATE overflow ke crossfade window (v0.4 pattern) untuk cue need>1.0 (speed=1.5 masih overflow). Trade-off: cue need<1.0 jadi gap (audio kelar lebih awal, sunyi di akhir cue) — user explicit terima, lebih baik gap daripada terpotong/natural. Cache v0.5 = 1 key per cue (speed=cap), v0.4 cache (natural+smart) TIDAK kompatibel — clear cache atau auto-generate baru.

**Trade-off vs edge-tts-tui v7.5**: + ~100x faster (RTF 0.012-0.018 vs edge 3-5jam/2jam SRT), + deterministic (no drift), + ringan (99M params + 400MB vs edge online), + ID native (WER 1.34), - NO voice cloning (10 builtin voices, bukan ref WAV user), - 44100Hz native (resample ke 24kHz/48kHz).

**Trade-off vs omnivoice-tts-tui v0.7 (DEPRECATED)**: + deterministic (fix berantakan), + ~100x faster (RTF 0.012 vs OmniVoice 7.9 MPS), + ringan (400MB vs 3.27GB), - NO cloning (OmniVoice purports cloning tapi broken).

**Pipeline integrasi**:
- SRT mode → feed `mix-tui` (sama dengan edge/piper/omnivoice SRT output, 24kHz mono compat)
- Narration mode → feed `review-mix-tui` / `konten-tui` / `talkinghead-tui` / `manim-shorts-tui` (48kHz stereo compat)

**Setup user** (Mac ~/Dubbing/):
```
pip3 install supertonic questionary numpy soundfile
# First run: download ~400MB model (cached ~/.cache/supertonic3/, sekali saja)
```
**Pakai**: `cd ~/Dubbing && source venv/bin/activate && python3 supertonic-tts-tui.py`
**Env**: `SUPERTONIC_STEPS=12` (kualitas, 5=fast), `SUPERTONIC_SMART_FIT_DEBUG=1` (log fit)

**Sandbox tested 23 Nov 2026**: supertonic 1.3.1 install OK, API verified (TTS.synthesize signature, 10 voices M1-M5/F1-F5, sample_rate dari config). Mock test ALL 5 PASSED (generate+resample, smart_fit threshold, mix_into_buffer crossfade no numpuk, cache_key determinism, encode_wav 24kHz mono). Fix bug: parse_srt cue number bocor ke text (baca "satu", "dua" tiap cue) — root cause loop append semua non-timestamp line ke text_lines termasuk cue number; fix text_lines = lines[ts_idx+1:]. Commit `cb80ed6`.

**User Mac test 23 Nov 2026**: 2 run, dua-duanya sukses:
- Run 1 (M1, first run): model download 408.8s (6.8 menit, cached sekali), generate 10 cue 16.6s SRT = 12.6s, 0 fail, output 0.8MB 24kHz mono.
- Run 2 (M5, cached): model load 0.5s, generate 10 cue = 9.6s, 0 fail.
- VLC: suara bagus, konsisten antar cue (deterministic confirmed), ID laki+perempuan OK. Bug "satu/dua" fixed di run 2 setelah re-download parse_srt fix.


## Struktur Folder — 3 LOKASI BERBEDA (baca config.py LENGKAP)

### 1. Repo srt-splitter (folder git, untuk DEV — edit code + docs)

```
Sandbox AI:  /home/z/my-project/                      (Z.ai sandbox, clone dari GitHub)
Mac user:    ~/srt-splitter/ (atau lokasi git clone)  (untuk dev web app, kalau user clone)

Repo root:
├── README.md                          # docs root (web app + TUI overview)
├── AGENTS.md                          # docs untuk AI (baca tiap session)
├── PROJECT_RULES.md                   # aturan project
├── worklog.md                         # log semua perubahan
├── .env.example                       # template env (NEXT_PUBLIC_SUPABASE_*)
├── package.json                       # Next.js + deps web app
├── next.config.ts                     # Next.js config (Vercel deploy)
├── vercel.json                        # Vercel config
├── src/                               # Next.js web app (translate SRT Indonesia → Jawa via Supabase)
├── api/                               # Vercel serverless functions (edge-tts proxy dll)
├── public/                            # static assets + kamus JSON (jv.wiktionary.json dll)
├── scripts/                           # Python TUI (22 TUI) — DIDOWNLOAD USER ke ~/Dubbing/
│   ├── config.py                      # base path USER (~/Dubbing/ + /Volumes/HDD/Dubbing/)
│   ├── README.md                      # docs scripts (untuk user working dir ~/Dubbing/)
│   ├── yt-dlp-tui.py  # TUI #1
│   ├── demucs-tui.py  # TUI #2
│   ├── kamus-tui.py   # TUI #3
│   ├── edge-tts-tui.py v7.5  # TUI #6
│   ├── mix-tui.py    # TUI #7
│   ├── whisper-tui.py # TUI #8
│   ├── srt-editor-tui.py # TUI #9
│   ├── shorts-tui.py # TUI #10
│   ├── shorts-csv-tui.py # TUI #11
│   ├── merge-tui.py  # TUI #12
│   ├── review-mix-tui.py # TUI #13
│   ├── konten-tui.py # TUI #14
│   ├── gemini-tts-tui.py v1.1 # TUI #15 (BARU)
│   ├── gemini_tts_backend.py          # TUI #15 backend modul
│   ├── GEMINI_TTS.md                  # TUI #15 docs
│   ├── talkinghead-tui.py v1.0 # TUI #16 (BARU)
│   ├── talkinghead_backend.py         # TUI #16 backend modul (Replicate SadTalker)
│   ├── TALKINGHEAD.md                 # TUI #16 docs
│   ├── manim-shorts-tui.py v0.1 # TUI #17 (WAV+SRT → manim Shorts)
│   ├── piper-tts-tui.py v0.2 # TUI #18 (TTS LOKAL offline, Piper VITS ONNX, GPU Metal)
│   └── ... (script kamus + tools lain)
├── srt-splitter-clone/                # git submodule (repo clone untuk eksperimen)
├── srt-splitter-work/                 # git submodule (repo working)
├── clean-srt/                         # project Python clean SRT (terpisah)
├── tool-results/                      # output dari tool AI (log)
└── upload/                            # upload user (SRT, audio, dll)
```

**AI kerja di repo path** (sandbox `/home/z/my-project/` atau Mac user `~/srt-splitter/`):
- Edit code TUI Python di `scripts/*.py`
- Edit docs (AGENTS.md, README.md, PROJECT_RULES.md, scripts/README.md, worklog.md)
- Edit web app Next.js di `src/` + `api/`
- Commit + push ke GitHub (`git push origin main`)

### 2. User working dir (tempat TUI JALAN di Mac — BUKAN repo)

```
SSD ~/Dubbing/                          → scripts (.py) + venv + jv.wiktionary.json (cepat)
  ├── yt-dlp-tui.py                     # didownload dari scripts/ repo via curl
  ├── demucs-tui.py                     # didownload dari scripts/ repo via curl
  ├── kamus-tui.py                      # didownload dari scripts/ repo via curl
  ├── edge-tts-tui.py                   # didownload dari scripts/ repo via curl
  ├── mix-tui.py                        # didownload dari scripts/ repo via curl
  ├── whisper-tui.py                    # didownload dari scripts/ repo via curl
  ├── srt-editor-tui.py                 # didownload dari scripts/ repo via curl
  ├── shorts-tui.py                     # didownload dari scripts/ repo via curl
  ├── shorts-csv-tui.py                 # didownload dari scripts/ repo via curl
  ├── merge-tui.py                      # didownload dari scripts/ repo via curl
  ├── review-mix-tui.py                 # didownload dari scripts/ repo via curl
  ├── konten-tui.py                     # didownload dari scripts/ repo via curl
  ├── gemini-tts-tui.py                 # didownload dari scripts/ repo via curl
  ├── gemini_tts_backend.py             # didownload dari scripts/ repo via curl
  ├── talkinghead-tui.py                # didownload dari scripts/ repo via curl (TUI #16)
  ├── talkinghead_backend.py            # didownload dari scripts/ repo via curl (Replicate SadTalker)
  ├── manim-shorts-tui.py               # didownload dari scripts/ repo via curl (TUI #17)
  ├── piper-tts-tui.py                  # didownload dari scripts/ repo via curl (TUI #18, TTS lokal offline)
  ├── piper-voices/                     # model Piper ONNX (id_ID-gadis-medium.onnx + .json, download dari HF)
  ├── config.py                         # didownload dari scripts/ repo via curl (BASE PATH USER)
  ├── jv.wiktionary.json                # kamus (download dari public/ repo)
  └── venv/                             # Python virtual env (pip3 install)

HDD /Volumes/HDD/Dubbing/              → data (besar, dari config.py)
  ├── input/                            # yt-dlp output (MP4, MP3, SRT) — config.INPUT_DIR
  ├── demucs/                           # demucs output (no_vocals) — config.DEMUCS_DIR
  ├── tts/                              # edge-tts + gemini-tts output (dub.wav, narasi.wav, cache) — config.TTS_DIR
  ├── mix/                              # mix-tui output (final MP4) — config.MIX_DIR
  ├── shorts/                           # shorts-tui Shorts mode — config.SHORTS_DIR
  ├── parts/                            # shorts-tui Part mode — config.PARTS_DIR
  ├── merged/                           # merge-tui output (1 file panjang) — config.MERGED_DIR
  ├── review/                           # review-mix-tui output (review-final.mp4) — config.REVIEW_DIR
  ├── konten/                           # konten-tui output (konten-final.mp4) — config.KONTEN_DIR
  ├── manim-shorts/                     # manim-shorts-tui output (infografis Shorts) — config.MANIM_SHORTS_DIR
  └── .env                              # Supabase + GEMINI_API_KEY — config.ENV_FILE
```

**User pakai working dir** (Mac `~/Dubbing/` + HDD `/Volumes/HDD/Dubbing/`):
- `cd ~/Dubbing && source venv/bin/activate && python3 <tui>.py`
- TUI baca `config.py` → tahu path HDD → baca/tulis data di HDD subfolder
- Scripts di sini DIDOWNLOAD dari GitHub raw (`scripts/*.py`) via curl

### 3. Web app Vercel (deploy dari repo)

- URL: https://srt-splitter.vercel.app/
- Source: `src/` + `api/` di repo
- Fungsi: translate SRT Indonesia → Jawa via Supabase kamus (web app, BUKAN TUI)
- TIDAK ada hubungan langsung dengan TUI Dubbing — terpisah
- AI next session JANGAN pikir web app = TUI pipeline Dubbing

### config.py 18 path constants (semua untuk USER working dir, v7.6: + TTS_WORK_DIR SSD work)

```python
# config.py base path (dipakai TUI di ~/Dubbing/ USER, BUKAN di repo)
SSD_HOME = Path.home() / 'Dubbing'           # SSD scripts + venv + kamus
HDD_BASE = Path('/Volumes/HDD/Dubbing')      # HDD data besar (arsip final)
INPUT_DIR = HDD_BASE / 'input'               # TUI #1 yt-dlp output
DEMUCS_DIR = HDD_BASE / 'demucs'             # TUI #2 demucs output
TTS_DIR = HDD_BASE / 'tts'                   # TUI #6 edge-tts ARSIP FINAL + #15 gemini + #19 voicestudio + #20 supertonic output
MIX_DIR = HDD_BASE / 'mix'                   # TUI #7 mix-tui output
SHORTS_DIR = HDD_BASE / 'shorts'             # TUI #10 shorts-tui Shorts mode
PARTS_DIR = HDD_BASE / 'parts'               # TUI #10 shorts-tui Part mode
MERGED_DIR = HDD_BASE / 'merged'             # TUI #12 merge-tui output
REVIEW_DIR = HDD_BASE / 'review'             # TUI #13 review-mix-tui output
KONTEN_DIR = HDD_BASE / 'konten'             # TUI #14 konten-tui output
MANIM_SHORTS_DIR = HDD_BASE / 'manim-shorts' # TUI #17 manim-shorts-tui output
AUDIOBOOK_DIR = HDD_BASE / 'audiobook'       # TUI #21 mix-audiobook output (audiobook MP4 per bab)
AUDIOBOOK_INPUT_DIR = INPUT_DIR / 'audiobook' # TUI #21 mix-audiobook input (HDD/input/audiobook/{judul}/season-N/)
TTS_WORK_DIR = SSD_HOME / '.tts-work'        # TUI #6 edge-tts v7.6 SSD WORK DIR: cache + lock + WAV generate (cepat IO ribuan MP3)
KAMUS_JSON = SSD_HOME / 'jv.wiktionary.json' # kamus SOURCE OF TRUTH (di SSD, cepat load)
ENV_FILE = HDD_BASE / '.env'                 # Supabase + GEMINI_API_KEY (di HDD)
SCRIPTS_DIR = SSD_HOME                       # scripts di SSD
```

**v7.6 edge-tts SSD work vs HDD arsip split**:
- `TTS_WORK_DIR` (SSD `~/Dubbing/.tts-work/`) = temp kerja edge-tts v7.6: per-cue cache MP3 + lock file + WAV generate. Cepat IO random untuk ribuan file kecil cache. Persistent untuk resume (kalau user belum klik hapus = cache tetap untuk cue yg sudah generate).
- `TTS_DIR` (HDD `/Volumes/HDD/Dubbing/tts/`) = arsip final. WAV di-move ke sini di akhir setelah user konfirmasi prompt "Move WAV ke HDD arsip final?".
- SSD space peak ~250-450 MB per chapter (cache + WAV temp), sequential (1 selesai = free). SSD free 90GB user = OK.
- Backward compatible: mix-tui tetap cari dub di TTS_DIR root (glob non-recursive) — krn WAV di-move ke TTS_DIR di akhir v7.6.

- `ensure_hdd()` — cek HDD colok, bikin subfolder kalau belum ada
- `ensure_kamus()` — cek kamus JSON ada, tampilkan download command kalau gak ada
- `load_env()` — load `.env` dari HDD ke os.environ (Supabase + GEMINI_API_KEY)
- Workflow user: `cd ~/Dubbing && source venv/bin/activate && python3 <tui>.py`
- Kalau HDD tidak colok → TUI fallback ke cwd atau exit dengan pesan "Colok HDD"

### Tabel INPUT + OUTPUT per TUI (alur data lengkap)

| # | TUI | INPUT (dari mana) | OUTPUT (ke mana) |
|---|-----|------------------|------------------|
| 1 | yt-dlp-tui | URL YouTube/FB/TikTok/IG | `INPUT_DIR` (*.mp4, *.mp3, *.id.srt, *.en.srt) |
| 2 | demucs-tui | `INPUT_DIR` (*.mp3 dari yt-dlp) | `DEMUCS_DIR`/htdemucs/{prefix}-audio/no_vocals.mp3 |
| 3 | kamus-tui | `KAMUS_JSON` (jv.wiktionary.json di SSD) | Edit in-place + upload Supabase |
| 6 | edge-tts-tui SRT | `INPUT_DIR` (*.final.srt) | `TTS_DIR`/{prefix}-audio-id-dub.wav + cache + lock |
| 6 | edge-tts-tui Narasi | naskah.txt (cwd atau `REVIEW_DIR`) | `TTS_DIR`/{stem}-narasi.wav |
| 7 | mix-tui | `INPUT_DIR` (*.mp4, *.mp3) + `DEMUCS_DIR` (no_vocals) + `TTS_DIR` (*.wav dub) + `INPUT_DIR`/*.srt | `MIX_DIR`/{prefix}-id-*.mp4 |
| 8 | whisper-tui | `INPUT_DIR` (*.mp3 dari yt-dlp) | `INPUT_DIR`/{base}.zh.srt + {base}.en.srt |
| 9 | srt-editor-tui | `INPUT_DIR` (*.id.srt) | `INPUT_DIR`/{prefix}.final.srt + .srt.bak + .working.json |
| 10 | shorts-tui Shorts | `MIX_DIR` (*.mp4) + `SHORTS_DIR`/`MIX_DIR` (*.json dari Dola) | `SHORTS_DIR`/{film}/short-001.mp4 s/d short-N.mp4 |
| 10 | shorts-tui Part | `MIX_DIR` (*.mp4) + `INPUT_DIR`/`MIX_DIR` (*.srt) | `PARTS_DIR`/{film}/part-001.mp4 s/d part-N.mp4 |
| 11 | shorts-csv-tui | `SHORTS_DIR` (*.json dari Dola) + folder MP4 (shorts-tui output) | `SHORTS_DIR`/{film}.metadata.csv + {film}.manifest.txt |
| 12 | merge-tui | `MIX_DIR` (*.mp4 — multi-file) | `MERGED_DIR`/{first-name}-merged.mp4 |
| 13 | review-mix-tui | `INPUT_DIR`/`REVIEW_DIR` (*.mp4) + `INPUT_DIR`/`REVIEW_DIR` (*.json dari Z.ai) + `TTS_DIR`/`REVIEW_DIR` (*.wav narasi) | `REVIEW_DIR`/{mp4-stem}-review.mp4 |
| 14 | konten-tui | `TTS_DIR`/`KONTEN_DIR` (*.wav narasi) + `INPUT_DIR`/`KONTEN_DIR` (*.json) + `INPUT_DIR`/`KONTEN_DIR` (folder images) + `INPUT_DIR`/`KONTEN_DIR` (*.mp3 backsound, opsional) | `KONTEN_DIR`/konten-final.mp4 |
| 15 | gemini-tts-tui SRT | `INPUT_DIR` (*.srt) | `TTS_DIR`/{prefix}-audio-id-dub.wav + cache + lock |
| 15 | gemini-tts-tui Narasi | naskah.txt (`TTS_DIR`/`REVIEW_DIR`/cwd) | `TTS_DIR`/{stem}-narasi.wav |
| 16 | talkinghead-tui | `KONTEN_DIR`/`INPUT_DIR`/cwd (*.jpg/*.png foto green screen) + `TTS_DIR`/cwd (*.wav narasi JV) | `KONTEN_DIR`/{audio-stem}-talking-green.mp4 |
| 17 | manim-shorts-tui | `TTS_DIR`/`INPUT_DIR`/cwd (*.wav narasi) + `INPUT_DIR`/`TTS_DIR`/cwd (*.srt dari whisper-tui) | `MANIM_SHORTS_DIR`/{stem}-shorts.mp4 |
| 18 | piper-tts-tui SRT | `INPUT_DIR` (*.srt) | `TTS_DIR`/{prefix}-audio-id-dub.wav + cache + lock |
| 18 | piper-tts-tui Narasi | naskah.txt (`TTS_DIR`/cwd) | `TTS_DIR`/{stem}-narasi.wav |

### Pipeline alur data (visual flow)

```
yt-dlp-tui (#1)
    ↓ output ke INPUT_DIR
    ├── *.mp4, *.mp3, *.id.srt
    │
    ├──→ whisper-tui (#8) → INPUT_DIR/{base}.zh.srt + .en.srt
    ├──→ srt-editor-tui (#9) → INPUT_DIR/{prefix}.final.srt
    ├──→ demucs-tui (#2) → DEMUCS_DIR/.../no_vocals.mp3
    │
    ├──→ edge-tts-tui #6 SRT  ──┐
    ├──→ gemini-tts-tui #15 SRT ┤
    ├──→ supertonic-tts-tui #20 SRT ┤ (PRODUCTION candidate — user VLC confirmed 23 Nov 2026, ~100x edge speed)
    │   (input: INPUT_DIR/*.final.srt)
    │   (output: TTS_DIR/{prefix}-audio-id-dub.wav)
    │                              ↓
    │                              ↓ input mix-tui
    │                              ↓
    └──→ mix-tui (#7)
        (input: INPUT_DIR/*.mp4 + DEMUCS_DIR/no_vocals.mp3 + TTS_DIR/*.wav + INPUT_DIR/*.srt)
        ↓ output ke MIX_DIR/{prefix}-id-*.mp4
        │
        ├──→ merge-tui (#12) → MERGED_DIR/{first-name}-merged.mp4
        ├──→ shorts-tui #10 Shorts → SHORTS_DIR/{film}/short-*.mp4
        ├──→ shorts-tui #10 Part → PARTS_DIR/{film}/part-*.mp4
        └──→ shorts-csv-tui #11 → SHORTS_DIR/{film}.metadata.csv + .manifest.txt

edge-tts #6 Narasi ──┐
gemini-tts #15 Narasi ┤
    (input: naskah.txt)
    (output: TTS_DIR/{stem}-narasi.wav)
    ↓
    ├──→ review-mix-tui #13 (input juga: INPUT_DIR/*.mp4 + INPUT_DIR/*.json dari Z.ai)
    │   → REVIEW_DIR/{mp4-stem}-review.mp4
    │
    ├──→ konten-tui #14 (input juga: INPUT_DIR/*.json + folder images + optional backsound.mp3)
    │   → KONTEN_DIR/konten-final.mp4
    │
    └──→ talkinghead-tui #16 (input juga: KONTEN_DIR/INPUT_DIR/*.jpg foto green screen)
        → KONTEN_DIR/{audio-stem}-talking-green.mp4
        ↓
        User edit manual: chroma key → composite background → final-konten.mp4 (siap YouTube)
```

### Catatan path penting

- `INPUT_DIR` = sumber utama multifungsi: output yt-dlp + tempat user taruh file manual (foto green screen, JSON dari Dola/Z.ai, backsound.mp3, logo.png)
- `TTS_DIR` = output TUI TTS + input TUI downstream (mix-tui pakai dub, review/konten/talkinghead pakai narasi)
- `KONTEN_DIR` = output 2 TUI berbeda: konten-tui #14 (Ken Burns, video panjang) + talkinghead-tui #16 (talking head green screen)
- `REVIEW_DIR` = output review-mix-tui + tempat search input (user bisa pindah file ke sini)
- Fallback: kalau HDD tidak colok → TUI pakai cwd (current working directory)

### Inventaris Model Mac User (VERIFIED 29 Nov 2026) — JANGAN nyuruh download sebelum cek tabel ini

**Pelajaran tolol 29 Nov 2026**: AI sesi sebelumnya nyuruh user download model (whisper, supertonic, dll) padahal user SUDAH PUNYA di `~/.cache/`. User scold "AI TOLOL NYURUH USER DOWNLOAD PADAHAL MODEL SUDAH ADA". Prosedur WAJIB sebelum rekomendasi download model apapun: scan dulu tabel ini, kalau model belum ada di tabel = minta user jalankan command scan (lihat bawah), update tabel, BARU rekomendasi download.

**Lokasi scan WAJIB** (jalankan di Mac user, paste output ke AI sebelum diskusi model):
```bash
ls -lh ~/.cache/                          # subfolder top-level
find ~/.cache -maxdepth 4 -type f \( -name "*.bin" -o -name "*.onnx" -o -name "*.pt" -o -name "*.safetensors" \) -exec ls -lh {} \;
ls -lh ~/Dubbing/whisper-models/ 2>/dev/null
ls -lh /Volumes/HDD/Dubbing/whisper-models/ 2>/dev/null
ls -lh /Volumes/HDD/Dubbing/input/ggml-*.bin 2>/dev/null
```

**Tabel model ready di Mac user (29 Nov 2026)**:

| # | Model | Lokasi aktual | Format | Engine | Fungsi | TUI yg pakai | Status |
|---|---|---|---|---|---|---|---|
| 1 | **ggml-medium.bin** (1.5 GB) | `~/Dubbing/whisper-models/` | ggml | whisper.cpp (C++) | ASR multilingual ~85% | whisper-tui #8 (v2.2 FIXED search path), mix-audiobook #21 | ✅ Ready |
| 2 | faster-whisper-medium | `~/.cache/huggingface/hub/models--Systran--faster-whisper-medium/` | HF (CTranslate2) | faster-whisper Python | ASR multilingual ~85% (4x cepat whisper.cpp) | — (TUI gak pakai, opportunity) | Opportunity: patch TUI support engine ini |
| 3 | sherpa-onnx-whisper-tiny | `~/.cache/huggingface/hub/models--csukuangfj--sherpa-onnx-whisper-tiny/` | ONNX | sherpa-onnx | ASR cepat, akurasi rendah | — | Tidak dipakai TUI |
| 4 | wav2vec2-large-xlsr-53-chinese-zh-cn | `~/.cache/huggingface/hub/models--jonatasgrosman--wav2vec2-large-xlsr-53-chinese-zh-cn/` | HF | transformers | ASR Mandarin khusus | — | Tidak dipakai TUI (Mandarin only) |
| 5 | OmniVoice (k2-fsa) | `~/.cache/huggingface/hub/models--k2-fsa--OmniVoice/` | HF | OmniVoice Python | TTS multilingual (cloning) | omnivoice-tts-tui (DEPRECATED) | ❌ DEPRECATED — drift broken, pakai supertonic #20 |
| 6 | HTDemucs | `~/.cache/huggingface/hub/models--adefossez--HTDemucs/` | HF | demucs Python | Vocal separation | demucs-tui #2 | ✅ Ready |
| 7 | pyannote-segmentation-3.0 | `~/.cache/huggingface/hub/models--pyannote--segmentation-3.0/` | HF | pyannote Python | Speaker diarization | — | Opportunity: fitur baru diarization untuk whisper-tui multi-speaker |
| 8 | pyannote-speaker-diarization-3.1 | `~/.cache/huggingface/hub/models--pyannote--speaker-diarization-3.1/` | HF | pyannote Python | Speaker diarization full | — | Opportunity: fitur baru |
| 9 | wespeaker-voxceleb-resnet34-LM | `~/.cache/huggingface/hub/models--pyannote--wespeaker-voxceleb-resnet34-LM/` | HF | wespeaker Python | Speaker embedding | — | Opportunity: fitur baru |
| 10 | piper-voices (rhasspy) | `~/.cache/huggingface/hub/models--rhasspy--piper-voices/` | ONNX | piper-tts Python | TTS lokal offline | piper-tts-tui #18 | ✅ Ready |
| 11 | supertonic3 (Supertone Supertonic 3) | `~/.cache/supertonic3/onnx/` + `~/.cache/supertonic3/voice_styles/` | ONNX | supertonic Python | TTS Indonesia (10 voice M1-M5/F1-F5 deterministic) | supertonic-tts-tui #20, mix-audiobook #21 | ✅ Ready (model 400MB cached 23 Nov 2026) |
| 12 | torch/hub | `~/.cache/torch/hub/` | (ada isinya, belum di-list detail) | PyTorch | torch models | talkinghead? | Cek detail kalau perlu |

**Folder `~/.cache/whisper-cpp/` = KOSONG** (29 Nov 2026) — model ggml whisper.cpp TIDAK di sini, ada di `~/Dubbing/whisper-models/`. Sebelum v2.2, TUI whisper-tui search_dirs TIDAK include folder itu (bug), sekarang FIXED v2.2 (29 Nov 2026): `~/Dubbing/whisper-models/` ada di search_dirs posisi prioritas #1.

### Engine Whisper: faster-whisper (Python) vs whisper.cpp (C++) — Decision Matrix

**Inti**: kedua engine pakai **weight model OpenAI Whisper yang sama** (medium, large-v3, dll). Bedanya cuma backend inferensi + format file model. Akurasi SAMA (weight sama), bedanya di **speed + gampang di-Mac-M1 + format integration Python**.

| Aspek | faster-whisper (Python) | whisper.cpp (C++) |
|---|---|---|
| **Backend** | CTranslate2 (C++ lib + Python binding) | ggml (pure C/C++) |
| **Format model** | HuggingFace folder (`pytorch_model.bin`, `config.json`, `tokenizer.json`, ...) | 1 file `ggml-*.bin` (biner khusus, perlu konversi/manual download) |
| **Model di Mac user** | `~/.cache/huggingface/hub/models--Systran--faster-whisper-medium/` ✅ | `~/Dubbing/whisper-models/ggml-medium.bin` ✅ |
| **Install** | `pip install faster-whisper` | `brew install whisper-cpp` atau compile dari source |
| **Mac M1 Metal GPU** | ❌ Belum support penuh (CPU INT8 otomatis) | ✅ Native Metal (`--metal` flag) → GPU acceleration |
| **Speed M1** | Cepat (CPU + INT8 quantization, ~1.65x realtime) | **Paling cepat** (Metal GPU, ~3-5x realtime, ~5.3x confirmed user) |
| **Python integration** | Native, `from faster_whisper import WhisperModel` | Subprocess `whisper-cli` atau binding `whispercpp` (pip) |
| **Batch processing** | Bagus, native Python, async-friendly | Lebih ribet (lewat CLI/subprocess) |
| **Auto-download model** | Ya (sebut nama → tarik dari HF Hub) | Tidak (harus `curl` manual) |
| **Quantization** | INT8 otomatis di CPU | Pilih manual: Q5, Q8, F16 |
| **RAM usage** | Hemat (INT8) | Hemat (ggml quantized) |
| **Portability** | Heavy deps (CTranslate2, onnx) | 1 binary, ringan, portable |

**Decision matrix (Mac M1 user, punya keduanya)**:

| Use case | Engine rekomendasi | Alasan |
|---|---|---|
| **whisper-tui #8** (film dubbing, butuh cepat) | **whisper.cpp** | Metal GPU 5.3x realtime, single binary, model medium 1.5GB ready di `~/Dubbing/whisper-models/` |
| **mix-audiobook #21** (audiobook panjang, butuh native Python) | **whisper.cpp** (current) atau faster-whisper (opportunity) | Current pakai whisper.cpp via subprocess, jalan. Kalau mau native Python + async → patch faster-whisper (model HF ready, no download) |
| **ASR Mandarin film** | **whisper.cpp** (current, ggml-medium) | Metal GPU optimal. Alternatif: wav2vec2-large-xlsr-53-chinese-zh-cn (model #4 di tabel, HF format, Mandarin only) |
| **Multi-speaker diarization (opportunity)** | **pyannote + faster-whisper** | pyannote native Python (model #7-8-9 ready), lebih gampang combine dengan faster-whisper (Python) daripada whisper.cpp (subprocess) |
| **Offline murni** (no internet sama sekali) | **whisper.cpp** | 1 binary + 1 file model, gak butuh HF cache infrastructure |

**Gak perlu konversi HF → ggml** — user sudah punya model untuk kedua engine (medium ada di kedua format). Cuma pilih engine sesuai use case.

**Pelajaran**: jangan bilang "faster-whisper lebih akurat" atau "whisper.cpp lebih akurat" — akurasi sama, weight model asalnya sama. Yang beda cuma speed + gampang integrasi + format file. Sesi berikutnya AI gak halu soal ini.

**Bug TUI whisper-tui.py search_dirs** (FIXED v2.2 29 Nov 2026): sebelumnya scan `/Volumes/HDD/Dubbing/input`, `~/Dubbing`, `~/.cache/whisper` (typo, harus `whisper-cpp` hyphen) — TIDAK scan `~/Dubbing/whisper-models/` (lokasi model aktual user). Fix v2.2: tambah `~/Dubbing/whisper-models/` + `~/.cache/whisper-cpp/` ke search_dirs (6 lokasi) + size_rank preference (large>medium>small>base>tiny, mirror mix-audiobook).

**Bug TUI whisper-tui.py find_model preference** (FIXED v2.2 29 Nov 2026): sebelumnya return first alphabetical match, NO size preference — kalau ada ggml-base + ggml-large di folder sama, base menang (SALAH). Fix v2.2: copy size_rank dari mix-audiobook line 135-141.

**Folder subfolder `~/.cache/` lengkap (29 Nov 2026)**: `audioseal`, `gdown`, `huggingface`, `prisma`, `supertonic3`, `torch`, `uv`, `whisper-cpp` (kosong), `yt-dlp`.

## Aturan

1. jv.wiktionary.json = SOURCE OF TRUTH (kamus)
2. Supabase = kamus terverifikasi (user upload manual)
3. AI DILARANG parsing tolol / buang data / halu
4. Register (ngoko/krama) = tugas user, AI gak bisa
5. Data di HDD, scripts di SSD
6. Sebutan hormat Tiongkok (Nona/Tuan/Dokter/Paman) = PRESERVE, bukan mistranslate
7. GT input: SRT English (dari whisper-tui) → GT English→ID lebih akurat
8. **Standarisasi res+audio = kerjaan mix-tui v3.11** (mode 1:1 square baru = center crop untuk source vertical → IG feed), bukan yt-dlp atau merge-tui
9. **merge-tui v1.9** = full format detect (6 properties) + stream copy (super cepat) / standardize (re-encode). VLC confirmed: sync 100%.
10. **fix-merge-audio.py = DEPRECATED (masih ada di repo scripts/fix-merge-audio.py v1.4, tapi jangan pakai — gunakan merge-tui v1.9 audio stream copy)** (audio drift, failed experiment)
11. **edge-tts-tui v7.6 = production default** (SRT + Narasi, ID only, paralel-safe, no API key, SSD work + HDD arsip split: cache+lock+WAV generate di SSD TTS_WORK_DIR, WAV di-move ke HDD TTS_DIR di akhir setelah user konfirmasi)
12. **review-mix-tui v1.0 = production** (TUI #13) — input narasi dari edge-tts / gemini-tts Narration
13. **konten-tui v1.0 = production** (TUI #14) — input narasi dari edge-tts / gemini-tts Narration
14. **gemini-tts-tui v1.1 = OPSI TAMBAHAN** (TUI #15, SRT + Narasi, ID + JV, butuh GEMINI_API_KEY)
    - Output SRT mode: `HDD/tts/{prefix}-audio-id-dub.wav` (mix-tui compatible)
    - Output Narration mode: `HDD/tts/{stem}-narasi.wav` (review-mix-tui / konten-tui compatible)
    - Jangan hapus / ganti edge-tts-tui v7.5
    - Status UNTESTED (code di GitHub, belum diuji di Mac) sampai user VLC feedback OK
15. **Repo srt-splitter ≠ User working dir Dubbing** (jangan campur aduk):
    - Repo: `~/srt-splitter/` (atau sandbox `/home/z/my-project/`) = tempat dev code + docs + commit + push
    - Working dir: `~/Dubbing/` (SSD scripts + venv) + `/Volumes/HDD/Dubbing/` (HDD data) = tempat user jalanin TUI
    - Scripts di repo `scripts/*.py` → user download ke `~/Dubbing/` via `curl -L -o ... https://raw.githubusercontent.com/.../main/scripts/...`
    - config.py di repo: base path USER (`~/Dubbing/` + `/Volumes/HDD/Dubbing/`), BUKAN path repo
    - AI TIDAK punya akses langsung ke `~/Dubbing/` user — AI kerja di repo path
16. **talkinghead-tui v1.0 = UNTESTED** (TUI #16, code di GitHub belum diuji di Mac)
    - Workflow KONTEN (bukan dubbing): foto green screen + narasi JV → talking head MP4
    - Backend: Replicate.com `cjwbw/sadtalker` (cloud, butuh `REPLICATE_API_TOKEN` di HDD .env)
    - Output: `HDD/konten/{name}-talking-green.mp4` (green screen preserved, preprocess=full)
    - User edit manual: chroma key → composite background → final-konten.mp4 (siap YouTube)
    - JANGAN auto-declare "Production" — tunggu user test di Mac + VLC feedback OK
17. **DILARANG nyuruh user download model AI sebelum scan inventaris** (pelajaran tolol 29 Nov 2026):
    - Sebelum rekomendasi download model apapun (whisper, piper, supertonic, omnivoice, sadtalker, dll) → WAJIB cek tabel "Inventaris Model Mac User" di section Struktur Folder atas
    - Kalau model belum ada di tabel → minta user jalankan command scan (lihat section itu) + paste output → update tabel → BARU rekomendasi download
    - User SUDAH PUNYA 12 model AI di Mac (29 Nov 2026): ggml-medium (whisper.cpp), faster-whisper-medium (HF), sherpa-onnx-whisper-tiny, wav2vec2-chinese, OmniVoice, HTDemucs, pyannote-segmentation, pyannote-diarization, wespeaker, piper-voices, supertonic3, torch/hub
    - Nyuruh download model yg sudah ada = TOLOL, buang waktu + bandwidth user
    - Khusus whisper-tui #8 + mix-audiobook #21: model `ggml-medium.bin` (1.5 GB) ADA di `~/Dubbing/whisper-models/`, JANGAN nyuruh download lagi

## Pipeline Final (confirmed end-to-end)

### Pipeline Indonesia (production):
```
yt-dlp v6.6.1 → srt-editor v1.0.1 → edge-tts v7.5 SRT → mix-tui v3.11 → merge-tui v1.9
yt-dlp v6.6.1 → srt-editor v1.0.1 → supertonic-tts v0.2 SRT → mix-tui v3.11 → merge-tui v1.9  (PRODUCTION candidate — ~100x edge speed, deterministic)
                                                                                      ↘ shorts-tui → shorts-csv-tui → YouTube
edge-tts v7.5 Narasi (ID) → review-mix-tui v1.0 (review film ID)
edge-tts v7.5 Narasi (ID) → konten-tui v1.0 (konten sejarah ID)
supertonic-tts v0.2 Narasi (ID) → review-mix-tui v1.0 (review film ID — fast alternative)
supertonic-tts v0.2 Narasi (ID) → konten-tui v1.0 (konten sejarah ID — fast alternative)
```

### Pipeline Jawa (experimental, opsional via Gemini):
```
yt-dlp v6.6.1 → krama-tui #22 (SRT jw ngoko→krama) → gemini-tts-tui v1.1 SRT mode (JV) → mix-tui v3.11
yt-dlp v6.6.1 → srt-editor v1.0.1 → gemini-tts-tui v1.1 SRT mode (JV) → mix-tui v3.11  (tanpa krama, langsung ngoko)
naskah.txt → gemini-tts-tui v1.1 Narration mode (JV) → review-mix-tui v1.0 (review film JV)
naskah.txt → gemini-tts-tui v1.1 Narration mode (JV) → konten-tui v1.0 (konten sejarah JV)
naskah.txt → gemini-tts-tui v1.1 Narration mode (JV) → talkinghead-tui v1.0 (talking head JV, green screen) → editor chroma key → final-konten.mp4
```

## Status (3 Nov 2026, update 22 Nov 2026)

- merge-tui v1.9: ✅ VLC confirmed (10 file × 24h, sync 100%, stream copy ~2 menit)
- mix-tui v3.11.7: ✅ production (force 1080p + audio 48000Hz stereo + 1:1 square mode VLC confirmed 14 Nov 2026 — 2 test: (1) Mode F source 202x360 → 1080x1080 upscale 5.3x, 3j1m, 2789 MB, 19m2s, subs sharp; (2) Mode F source 1440x2560 4K → 1080x1080 downscale 1.33x, 2j30m, 2361 MB, 15m45s, speed 9.5x, background crisp + subs sharp. Resolusi rendah = sumber, bukan bug — high-res retest confirmed sharp. v3.11.7 fix 21 Nov 2026: ROOT CAUSE SEBENARNYA = ffmpeg build user TIDAK punya libass (config line tidak ada `--enable-libass`, formula `ffmpeg` regular minimal). BUKAN quoting/escaping (6x fix v3.11.0-v3.11.6 salah diagnosis — semua patch valid, tapi ffmpeg bahkan tidak kenal `subtitles` filter → "Unknown filter 'subtitles'" → error "No option name" cuma misleading parse error). User install `ffmpeg-full` (keg-only, binary ke `/opt/homebrew/opt/ffmpeg-full/bin/`, bukan symlink ke PATH). `shutil.which('ffmpeg')` gagal kalau script jalan dari GUI/IDE/cron (PATH tidak load). Fix: `find_ffmpeg()`/`find_ffprobe()` cek path explicit ffmpeg-full duluan sebelum `which()` + fallback. Bonus fix: `run_ffmpeg_with_progress` return tuple `(returncode, stderr_text)` — failure path pakai stderr asli dari run yang gagal (sebelumnya buggy: re-run cmd + timeout=30 → pasti timeout video panjang → "Tidak bisa capture stderr")).
- yt-dlp v6.6.1: ✅ multi-SRT ID+EN, default 1080p preferred, SABR bypass + n-challenge fix + tv+cookies reload fix (v6.6 27 Nov 2026: --extractor-args youtube:player-client=tv,ios. v6.6.1 27 Nov 2026 sore: broad client list tv,ios,web_creator,default — tv+ios cookieless SABR bypass, web_creator cookie fallback, default catch-all. User WAJIB pip install -U "yt-dlp[default]" + deno upgrade 2.3+)
- edge-tts-tui v7.6: ✅ production default (SRT + Narasi, ID only, paralel-safe, SSD work + HDD arsip split 29 Nov 2026: cache+lock+WAV generate di SSD TTS_WORK_DIR, WAV di-move ke HDD TTS_DIR di akhir setelah user konfirmasi prompt. Cache persistent di SSD untuk resume kalau user belum klik hapus. Mode Narasi: input .txt drag dari Finder manapun (path bebas). Alasan: edge-tts work di HDD = kadang lambat, HDD = untuk arsip final saja. **User test in progress 30 Nov 2026**: S6 Insinyur mesin (5741 cue, durasi 2j 49m 28s, 931 MB buffer), voice Ardi -10Hz pitch, cap=1.5x smart fit, output SSD `~/Dubbing/.tts-work/`. ETA real-time ~3-4 jam (vs HDD 8 jam = ~2x faster confirmed). Status: TEST IN PROGRESS, user nanti kabari hasil final.)
- review-mix-tui v1.0: ⚠ UNTESTED (TUI #13, code di GitHub belum diuji di Mac)
- konten-tui v1.0: ⚠ UNTESTED (TUI #14, code di GitHub belum diuji di Mac)
- gemini-tts-tui v1.1: ⚠ UNTESTED (TUI #15, code di GitHub belum diuji di Mac, SRT + Narasi, ID + JV, butuh GEMINI_API_KEY)
- talkinghead-tui v1.0: ⚠ UNTESTED (TUI #16, code di GitHub belum diuji di Mac, SadTalker via Replicate, butuh REPLICATE_API_TOKEN)
- manim-shorts-tui v0.1: ⚠ UNTESTED (TUI #17, sandbox pipeline OK 19 Nov 2026 + fix 21 Nov 2026 commit 1623907 — 30s dummy render 26s/0.9x realtime, 30.0s perfect sync, edgeClip 0% (text fit width), highlight yellow per kata via t2c+Transform, MP4 1.5MB valid. Belum diuji di Mac. Butuh manim CE + cairo + pango, NGGAK butuh LaTeX)
- piper-tts-tui v0.2: ⚠ UNTESTED (TUI #18, sandbox fungsi core OK 22 Nov 2026 — compile OK, parse_srt/normalize/cache_key/format_length_scale/find_voice_models/label_for_voice/resample_audio/peak_normalize semua verified. v0.2 GPU Metal: Python API (PiperVoice) + onnxruntime CoreMLExecutionProvider (bypass PiperVoice.load cuma support use_cuda) → Metal GPU di M1, fallback CPU. Model load sekali (vs v0.1 CLI reload per cue). _HAS_COREML False di sandbox Linux (expected, no CoreML EP) → True di Mac M1. End-to-end generate test BLOCKED: HuggingFace rate-limit sandbox IP (429, sandbox tidak bisa download model 63MB). Generate test pending di Mac user. Backend Piper TTS VITS ONNX via `pip install piper-tts` v1.8.0, model `id_ID-gadis-medium` dari HF rhasspy/piper-voices. Adopsi edge-tts-tui algoritma (smart_fit per cue, mix_into_buffer, cache .npy, lock, 2 mode) + whisper-tui local model pattern (find_voice_models scan .onnx). 100% offline. BUKAN pengganti edge-tts-tui v7.5 — opsi tambahan untuk skenario offline murni)
- voicestudio-tts-tui v1.0: ⚠ SLOW (TUI #19, user test 23 Nov 2026: suara bagus sesuai reff, tapi 16s SRT = 8 menit. VoiceStudio local API localhost:3900 per-cue HTTP overhead. Voice cloning works tapi speed tidak viable untuk film panjang. Superseded oleh supertonic #20)
- omnivoice-tts-tui v0.7.1: ❌ STILL DEPRECATED (eksperimen TTS offline, TIDAK bernomor. User VLC test 23 Nov 2026: ref clone BERANTAKAN, v0.7 fix 3 lapis encode-once+pos_temp=0+guidance=3+seed TIDAK solve drift. Pakai supertonic-tts-tui #20 untuk production). v0.7.1 (17 Dec 2026) = DIAGNOSIS ROUND — root cause analysis + 3 bug fix + matrix test tool: (1) compute_cache_key FIX: clone mode sekarang hash CLONE_POSITION_TEMPERATURE/CLONE_GUIDANCE_SCALE (params aktual generate), sebelumnya hash global 5.0/2.0 → ganti env OMNIVOICE_CLONE_* tidak bypass cache (stale NPY) → eksperimen decode params mustahil. (2) prepare_ref_audio_24k() NEW: ref audio di-pre-process → 24kHz mono 16-bit SEBELUM create_voice_clone_prompt (v0.7 encode file mentah 44.1/48kHz stereo → voice tokenizer OOD → embedding korup = hipotesis utama 'ref WAV gak fungsi'). Cache tag bump v071_ref24k. (3) Duration warning 3-25s → 3-10s (README resmi: 'Use a 3–10 seconds reference audio clip. Longer audio slows down inference and may degrade cloning quality'). (4) scripts/test-omnivoice-clone-matrix.py NEW: AB test 6 config × 5 cue Indonesia di Mac (A default-decode / B pos_temp=0 / C v0.7+step32 / D v0.7-EXACT+step16 / E seed-clone pos0 / F seed-clone pos5) → isolate variabel SEBELUM coding fix baru (pelajaran v0.4-v0.7: 4 round tebak-tebakan). Key insight docs resmi: 'voice cloning is the most stable mode' + pos_temp=0+class_temp=0 = FULL deterministic → kalau masih berantakan dgn prompt valid = voice embedding korup (ref OOD), bukan sampling. Dif v0.6.1 (seed.wav model-generated → coherent tapi drift) vs v0.7 (user ref → berantakan total) = ref source kandidat root cause #1. Sandbox test INFEASIBLE (disk penuh, torch+CUDA 5GB + model 3.27GB). **v0.7.2 (17 Dec 2026): MATRIX DONE — ROOT CAUSE CONFIRMED = num_step=16.** Verdict user (ref reff_laki_id.wav 11s + txt auto-load, M1 MPS): A(pos_temp5,guid2,step32)='bagus, tapi kadang lambat' / B(pos0,guid2,step32)='bagus, mirip reff' / C(pos0,guid3,step32)='bagus, mirip reff, intonasi bagus' / **D(=C tapi step16)='intonasi kacau, lebay'** / E(seed,pos0)='perempuan, cepat' / F(seed,pos5)='perempuan, jauh lebih cepat'. C vs D identik kecuali step → ROOT CAUSE = num_step=16, BUKAN guidance/pos_temp/ref/language. pos_temp=5 = prosodi acak (A 'kadang lambat', F 'jauh lebih cepat') → tetap 0. guidance=3 di step32 bagus → tetap 3. E/F female = auto-seed kebetulan female (control group prosodi, bukan kegagalan clone). FIX v0.7.2: NUM_STEP default 16→32 (env override tetap; catatan sejarah: user request 22 Nov 'pake 16 saja' DIBATALKAN dgn bukti audio matrix). Estimasi waktu diperbaiki: per_generate 5s→40s (data matrix C=245s/5cue) + pass2_ratio 0.8→0 (outdated v0.4, smart_fit pakai time_stretch). Cache auto-bypass (key include num_step). STATUS: experimental PENDING user test 1 SRT pendek + VLC; production tetap supertonic #20)
- supertonic-tts-tui v0.5: ✅ Production candidate (TUI #20, user VLC test 23 Nov 2026: sangat bagus, jauh lebih bagus dari edge-tts, ID laki+perempuan OK. 1jam SRT ~30menit. Model sama persis subtitlekit.com untuk Indonesia. 10 voice builtin M1-M5/F1-F5 deterministic no drift. RTF ~0.012-0.018 M4 CPU = ~100x OmniVoice. Sandbox API verified + mock test 5 PASSED + fix parse_srt cue number bocor commit cb80ed6. User Mac 2 run sukses: M1 first run 12.6s/10cue (download 408.8s cached), M5 cached 9.6s/10cue. v0.2: SRT Pro mode multi-voice auto-gender via inaSpeechSegmenter, pending Mac test. v0.3 (30 Nov 2026): Smart Fit adopt edge-tts v7.6 pattern — hapus threshold "fits_in_crossfade" (omnivoice v0.7) + hapus TRUNCATE brutal. User test v0.3 (tes-jinfeng 92 cue M1 cap=1.5): "lebih baik dari sebelumnya, tapi masih banyak cue terpotong, kebanyakan potong di akhir". v0.4 (30 Nov 2026 malam): fix cue terpotong di akhir — TRIM_TAIL -20 + cap 2.0x default + TRUNCATE re-introduce dengan smart_fit regenerate. **v0.5 (30 Nov 2026 malam banget): AI SALAH HORMATI PILIHAN USER — v0.3/v0.4 adopt edge-tts pattern (Pass 1 natural speed=1.0, need<=1.0 → natural) MELANGGAR user explicit "USER MAU PAKE 1.5 TITIK, DILARANG KERAS NATURAL, natural hanya mode non-srt". User pilih cap=1.5 = speed WAJIB untuk semua cue SRT, BUKAN speed maksimal. v0.5 fix: smart_fit_cue generate LANGSUNG speed=cap (default 1.5) untuk SEMUA cue SRT, hapus Pass 1 natural + need check. Cap default revert 2.0x → 1.5x. Update label "Smart Fit speed (SRT mode — speed WAJIB untuk semua cue, no natural)". Natural HANYA Narasi mode. Loop tetap TRUNCATE overflow ke crossfade window (v0.4). Trade-off: cue need<1.0 jadi gap — user explicit terima. Cache v0.5 = 1 key/cue (speed=cap), v0.4 cache TIDAK kompatibel. Pending user retest VLC quality.**)
- mix-audiobook-tui v0.5.4: ✅ Production (TUI #21, VLC verified user Mac 03 Dec 2026 v0.5.2+v0.5.3: bab v3-b065-suasana-gembira voice M5 word_3, pipeline end-to-end 9m39s, MP4 158.7MB 13m2s render 4m3s 3.2x h264_videotoolbox. v0.5.2 supertonic suara "lumayan natural" — sentence split per kalimat work (47 chunk), num2words angka Indonesian OK. v0.5.3 SRT "nyaman dibaca" — whisper + word_3 split 135→556 cues confirmed fix subtitle memenuhi layar, default word_3 strategy pas. v0.5.4 (04 Dec 2026): FIX Roman numeral normalize — user report "angka I dibaca i (seharusnya satu), angka II dibaca ii". Root cause: num2words TIDAK handle Roman input (AttributeError 'str_to_number', verified — num2words cuma convert angka Arab int/float, Roman I/II = huruf → supertonic baca huruf "i"/"ii"). Fix: pre-convert Roman→int→words di normalize_numbers_id sebelum num2words (BUKAN update library, memang bukan fiturnya). Pattern 0a: keyword+Roman (Bab I/Chapter II/Volume III/Pasal IV → Bab satu/Chapter dua, keyword: bab/chapter/bagian/section/pasal/volume/jilid/season/musim/episode/seri/buku/book/novel/cerita/kisah/part). Pattern 0b: heading marker (I./II) → satu./dua). _roman_to_int canonical validate (parse subtractive + re-convert int→Roman compare, reject non-standard ID/IC/VX + range 1-3999). Uppercase Roman only (hindari false positive kata umum "di"=501, "mix"=1009). Sandbox test 6/6 passed (60 ✓): _roman_to_int valid I-3999 + reject non-standard, normalize keyword+Roman + heading, false positive guard (novel ini/Richard III/MIX standalone NOT converted), mixed regression OK. Pending user retest Roman fix di Mac. v0.5.2: supertonic sentence split per kalimat + number normalize num2words lang=id. v0.5.3: SRT cue split post-process (whisper command UNCHANGED proven v0.4.5), 5 strategy default/word_1/word_3/word_4/sentence, default word_3 ★.)
- Pipeline produksi Indonesia: 6 film tested, all TUI production-ready
- Pipeline Jawa: krama-tui #22 ✅ Production (user Mac test 19 Dec 2026: OK, SRT krama terbangun di Mac; kamus dilengkapi bertahap oleh user via top 100 list) — TTS JV masih nunggu gemini-tts-tui #15 diuji di Mac (UNTESTED) sebelum pipeline Jawa full end-to-end jalan

## Anti-amnesia untuk AI next session (Pelajaran 3 Nov 2026, update 19 Nov 2026)

### LOKASI (jangan campur aduk — kesalahan parah saya sebelumnya):

- **Repo srt-splitter** (folder git, untuk DEV): sandbox AI = `/home/z/my-project/`, Mac user (kalau clone) = `~/srt-splitter/` atau lokasi git clone lain. Berisi: `src/` (Next.js), `api/`, `scripts/` (TUI Python), `public/`, docs (.md), `package.json`. AI kerja di sini: edit code + docs + commit + push.
- **User working dir** (tempat TUI jalan di Mac): `~/Dubbing/` (SSD, scripts + venv + kamus) + `/Volumes/HDD/Dubbing/` (HDD, data). Scripts di sini DIDOWNLOAD dari repo `scripts/*.py` via curl. User jalanin: `cd ~/Dubbing && source venv/bin/activate && python3 <tui>.py`. **AI TIDAK punya akses langsung ke sini — kerja di repo path saja**.
- **Web app Vercel**: https://srt-splitter.vercel.app/, deploy dari `src/` repo, terpisah dari TUI pipeline Dubbing.

### config.py (di repo `scripts/config.py`, base path untuk USER working dir):

```python
SSD_HOME = Path.home() / 'Dubbing'           # SSD scripts + venv + kamus
HDD_BASE = Path('/Volumes/HDD/Dubbing')      # HDD data besar
INPUT_DIR, DEMUCS_DIR, TTS_DIR, MIX_DIR,     # 11 subfolder HDD
SHORTS_DIR, PARTS_DIR, MERGED_DIR,
REVIEW_DIR, KONTEN_DIR, MANIM_SHORTS_DIR,
AUDIOBOOK_DIR, AUDIOBOOK_INPUT_DIR
KAMUS_JSON = SSD_HOME / 'jv.wiktionary.json' # kamus di SSD (cepat load)
ENV_FILE = HDD_BASE / '.env'                 # Supabase + GEMINI_API_KEY
SCRIPTS_DIR = SSD_HOME                       # scripts di SSD
```
- 17 path constants, semua untuk USER working dir, BUKAN repo path
- `ensure_hdd()` + `ensure_kamus()` + `load_env()` = helper functions

### TUI (ada 20, BUKAN 12/13/15/16/17/18):

- Jangan amnesia: ada **22 TUI** (#1-#22). Baca `git ls-tree origin/main scripts/` untuk verifikasi sebelum pilih nomor TUI baru
- TUI #22 = krama-tui v1.0 ✅ Production (user Mac test 19 Dec 2026: OK, SRT krama terbangun di Mac; sandbox test 29/29). Konversi via pasangan jv.wiktionary.json; NO krama karangan AI; core di-embed dari convert-srt-ngoko-krama.py; output {base}-krama.srt + laporan .md
- krama-tui #22 anti-amnesia (pelajaran session 19 Dec 2026):
  - krama-tui MEMBACA SEMUA pasangan ngoko-krama di json (bukti demo live 8/8: scripts/demo-krama-tui-reads-json.py — ambil pasangan dari json → SRT mini → convert_srt → hasil persis json). User pernah salah paham angka-angka = "gak semua dibaca"; JANGAN ulangi kesalahpahaman ini
  - Rekonsiliasi angka (angka beda = kriteria hitung beda, BUKAN data hilang): 2396 entry raw dgn pasangan → 2165 pasangan+terjemahan_indo (claim user "2164" = ini minus 1 no-op adus→adus) → 1844 unik lowercase → 1841 unik ternormalisasi ê/è/é→e → 1828 DIPAKAI (1720 tunggal + 108 multi) setelah 13 EXCLUDE. 501 kata multi-entry (contoh apa = punapa/menapa/punapi) → first-variant/OVERRIDE pilih 1 krama per kata
  - EXCLUDE 13 kata = berbasis DATA KAMUS (field krama utk makna lain dari pemakaian di SRT; bukan AI sok tau — bukti entry asli: scripts/show-exclude-entries.py, contoh malam→lilin = bahan batik, jaran→kapal/titihan = kendaraan). 2 keputusan = judgment audio (enom→enèm homofon angka enem; cathetan→pémutan kata langka) — bisa dibalik kalau user minta
  - Fitur: menu konversi / tambah kosakata (langsung ke json + backup .bak otomatis PRUNE max 5) / cek coverage / info kamus (tampilkan SEMUA lapisan angka) / top 100 kata tanpa pasangan (tabel compact 5 kolom; muncul di konversi setelah convert + mode cek + laporan .md) = panduan USER LENGKAPI JSON BERTAHAP sambil jalan
  - User menambah kosakata di Mac → ~/Dubbing/jv.wiktionary.json akan BERBEDA dari repo public/jv.wiktionary.json (repo = baseline 44585 entry). Angka pasangan di Mac bisa > 2396 — NORMAL, jangan kira korup. Kalau user upload JSON Mac ke repo, baseline naik
  - Tools pendukung: count-pairs.py (rekonsiliasi angka), coverage-impact.py (proyeksi lengkapi bertahap: top 30 kata = 38.6%→55.0% di SRT tes S12), show-exclude-entries.py, demo-krama-tui-reads-json.py, test-krama-tui.py (29/29 PASSED)
- TUI #13 = review-mix-tui (UNTESTED), TUI #14 = konten-tui (UNTESTED), TUI #15 = gemini-tts-tui (UNTESTED), TUI #16 = talkinghead-tui (UNTESTED), TUI #17 = manim-shorts-tui (UNTESTED sandbox OK), TUI #18 = piper-tts-tui (UNTESTED sandbox OK), TUI #19 = voicestudio-tts-tui (SLOW — user test 23 Nov 2026, suara bagus tapi 16s SRT = 8 menit), TUI #20 = supertonic-tts-tui (✅ Production candidate — user VLC test 23 Nov 2026 sangat bagus + cepat 1jam=30menit + deterministic no drift)
- `omnivoice-tts-tui.py v0.7` = EKSPERIMEN TIDAK bernomor, DEPRECATED (ref clone berantakan per user test 23 Nov 2026, v0.7 fix 3 lapis tidak solve drift). Header lama salah claim "TUI #19" (collision dgn voicestudio) — sudah diperbaiki. JANGAN pakai production, pakai supertonic #20.
- `REVIEW_DIR` di config.py untuk review-mix-tui (#13), `KONTEN_DIR` untuk konten-tui (#14) + talkinghead-tui (#16 output ke KONTEN_DIR), `MANIM_SHORTS_DIR` untuk manim-shorts-tui (#17)
- edge-tts-tui v7.5 Narration mode → feed review-mix-tui / konten-tui / manim-shorts-tui (BUKAN langsung ke user)
- gemini-tts-tui v1.1 Narration mode (JV) → alternatif feed untuk review-mix-tui / konten-tui / talkinghead-tui / manim-shorts-tui (bahasa Jawa)
- talkinghead-tui v1.0 (#16) = workflow KONTEN (BUKAN dubbing): foto green screen + narasi JV → SadTalker via Replicate → MP4 green screen preserved → user edit chroma key → final-konten.mp4
- TUI #16 backend = Replicate.com `cjwbw/sadtalker` (cloud), butuh `REPLICATE_API_TOKEN` di HDD .env (BUKAN M1 lokal — sadtalker lambat + MPS partial)
- manim-shorts-tui v0.1 (#17) = workflow KONTEN (BUKAN dubbing): WAV narasi + SRT → manim animation video Shorts vertical 9:16. Render ~0.9x realtime (post-fix 21 Nov 2026). Animasi: FadeIn whole text + word-by-word highlight (t2c+Transform, text full tetap visible). Butuh manim CE + cairo + pango (NGGAK butuh LaTeX). Input WAV dari edge-tts/gemini-tts Narration atau manual, SRT dari whisper-tui #8

### Workflow (kesalahan saya sebelumnya: tidak push):

- AI sandbox: kerja di repo → commit + push GitHub
- User: kalau repo clone → `git pull` (untuk dev web app) / kalau working dir → `curl -L -o ... https://raw.githubusercontent.com/.../main/scripts/<file>.py` (untuk pakai TUI)
- User test → kalau error → paste ke AI → AI fix di sandbox → push GitHub → user download lagi
- TIAP selesai task: WAJIB commit + push GitHub (jangan nunggu ditanya ulang)
- **CEK SYNC DI AWAL SESSION (pelajaran 19 Nov 2026)**: sandbox lokal bisa tertinggal dari GitHub origin/main karena environment di-recycle antar session. **SELALU** jalankan `git fetch origin && git log origin/main..main --oneline && git log main..origin/main --oneline` di awal session sebelum diagnose masalah sync. Kalau local tertinggal: `git reset --hard origin/main` (asalkan tidak ada working change penting). JANGAN asumsi "GitHub stale" hanya dari baca working copy lokal — GitHub selalu paling up-to-date karena setiap session WAJIB push. Kasus 19 Nov 2026: saya salah diagnose "GitHub v3.9" padahal GitHub sudah v3.11 (commit `bf3ab24`), hanya sandbox lokal yang belum fetch. User koreksi. Pelajaran: fetch dulu, baru bicara.

### mix-tui v3.11 mode 1:1 square (VLC confirmed 14 Nov 2026):

- **Mode 1:1 = PRODUCTION** (VLC confirmed). Bukan experimental lagi.
- Opsi `1:1 square (1080x1080)` muncul di Step 4.10 HANYA kalau source vertical (h > w).
- Filter: `crop=min(iw\,ih):min(iw\,ih):center, scale=1080:1080, setsar=1` → atas+bawah dipotong, **full width dipertahankan** (1080px). Untuk IG feed.
- Hanya jalur Burn SRT (Mode B/D/F, re-encode). Stream copy (A/C/E) tidak bisa (no filter).
- Source horizontal → opsi 1:1 tidak muncul, pakai force 1080p horizontal (1920x1080).
- **Return tuple 3-elemen**: `pick_force_resolution()` return `(w, h, is_square)`, BUKAN 2-tuple lama. Indexing `[0]/[1]` tetap jalan, tapi unpacking `tw, th = ...` harus jadi `tw, th, is_square = ...`.
- Escape koma ffmpeg: `min(iw\,ih)` di f-string Python = `min(iw\\,ih)` (backslash dobel). Tanpa escape, ffmpeg salah parse (koma = pemisah filter).
- **v3.11.7 fix (21 Nov 2026, commit `756caa4`): ffmpeg-full keg-only path detection + stderr capture — the REAL fix untuk ffmpeg 9.x Mac**. **ROOT CAUSE SEBENARNYA (BUKAN quoting/escaping)**: formula `ffmpeg` regular homebrew (9.0.2_1, 290 files, 53.9MB) TIDAK compile libass (config line: 11 `--enable-lib*` flags, TIDAK ADA `--enable-libass`). Tanpa libass → `subtitles` filter TIDAK ter-register → `ffmpeg -h filter=subtitles` = "Unknown filter 'subtitles'" → filtergraph error "No option name near '...'" (misleading, terlihat kayak quoting bug). **v3.11.0-v3.11.6 = 6x SALAH DIAGNOSIS** — semua patch quoting/escape/symlink/satu-quote/no-quote VALID secara syntax, tapi ffmpeg bahkan tidak sampai ke parsing option karena filter-nya tidak ada. Error identik walau quoting beda = bukan quoting issue. User install `ffmpeg-full` (keg-only, 47 deps include libass ✔) → binary ke `/opt/homebrew/opt/ffmpeg-full/bin/`, BUKAN symlink ke `/opt/homebrew/bin/` (Homebrew tidak symlink biar tidak bentrok formula `ffmpeg` biasa). `shutil.which('ffmpeg')` cuma nemu ffmpeg-full KALAU user export PATH manual + script jalan dari shell yang source `.zshrc`. Dari GUI/IDE/cron → `which()` gagal → fallback pakai ffmpeg regular (tanpa libass) → error lagi. **Fix v3.11.7**: (1) `find_ffmpeg()`/`find_ffprobe()` cek path explicit ffmpeg-full duluan (`/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg` Apple Silicon + `/usr/local/opt/ffmpeg-full/bin/ffmpeg` Intel) sebelum `which()` + fallback list. Auto-detect tanpa edit `.zshrc`. (2) `run_ffmpeg_with_progress` return tuple `(returncode, stderr_text)` — caller failure path pakai stderr asli dari run yang gagal (sebelumnya buggy: re-run `cmd` + timeout=30 → pasti timeout video panjang → print "Tidak bisa capture stderr" → user tidak pernah lihat error asli). **PELAJARAN PENTING UNTUK AI NEXT SESSION**: (a) Kalau error IDENTIK walau fix berbeda (6x quoting patch hasil error sama persis) = BUKAN code issue, CEK ENVIRONMENT dulu (`ffmpeg -filters`, `ffmpeg -h filter=X`, config line `--enable-lib*`). (b) "No option name near 'X'" di ffmpeg = bisa berarti filter TIDAK ADA (Unknown filter), bukan cuma quoting bug. (c) `subtitles`/`ass` filter REQUIRES `--enable-libass` di config. Formula homebrew `ffmpeg` regular (minimal) TIDAK punya — user butuh `ffmpeg-full` (keg-only, path detection). (d) Jangan over-engineer tebak escape/quote 6x tanpa cek apakah filter-nya ada. (e) v3.11.0-v3.11.6 patch quoting TETAP ADA di git history (DEPRECATED tapi valid syntax) — patch v3.11.6 (one quote pair, canonical form) tetap benar untuk ffmpeg yang punya libass, tidak perlu revert. (f) Sebelum diagnose "sync problem" atau "quoting bug", SELALU cek `ffmpeg -filters | grep subtitles` + config line `--enable-libass` — 30 detik, hemat 6 round-trip user.
- **Resolusi output = fungsi sumber, BUKAN bug.** Source 202x360 → crop 202x202 → upscale 5.3x ke 1080x1080 = background soft (subtitle tetap sharp). Source 1440x2560 → crop 1440x1440 → downscale 1.33x ke 1080x1080 = background crisp + subtitle sharp. **VLC confirmed kedua kasus 14 Nov 2026.**
- Hasil test 14 Nov 2026 (2 run, dua-duanya VLC OK):
  - Run 1 (low-res): Mode F, source 202x360, 4182 cues, 3j1m32s video → 1080x1080, 2789 MB, encode 19m2s (speed 9.5x), subs sharp, ducking + hardsub + logo OK.
  - Run 2 (high-res 4K): Mode F, source 1440x2560, 5100 cues, 2j30m4s video → 1080x1080, 2361 MB, encode 15m45s (speed 9.5x), background crisp + subs sharp, ducking + hardsub + logo OK.
  - Bonus: 1:1 (1080x1080, 1.17MP) encode ~1.7x lebih cepat dari vertical 1080x1920 (2.07MP) — test salah-pilih 1080x1920 speed 6.1x vs 1:1 speed 10.5x.

