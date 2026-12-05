#!/usr/bin/env python3
"""mix-audiobook-tui.py v0.5.5 — Audiobook MP4 generator (TUI #21)

Text/WAV + thumbnail → MP4 dengan static image + burn subtitle + optional backsound + optional logo.

v0.5.5 (04 Dec 2026) — FIX: Roman numeral normalization MASIH bocor di supertonic path.
  - User feedback: "normalisasi romawi untuk num2word, di supertonic kenapa gak berhasil ya?
    padahal untuk angka arab = berhasil = tts supertonic dapat baca dengan benar."
  - Root cause v0.5.4 (3 bug, semua di normalize_numbers_id, BUKAN di num2words library):
    1. Pattern 0a case-sensitive pada bagian Roman ([IVXLCDM] uppercase only). Input user
       real-world banyak lowercase/campuran ("bab ii", "Bab II" OK tapi "Bab ii" bocor).
       Supertonic terima "ii" → baca nama huruf "ii" (bukan "dua").
    2. Pattern 0b heading hanya match punctuation `.` dan `)`. Heading dengan `:`, `-`,
       `—`, `–` (umum di outline markdown) bocor semua.
    3. Pattern 0a+0b TIDAK cover Roman STANDALONE di tengah prose tanpa keyword bab:
       "Paus Yohanes Paulus II wafat 2005." / "Perang Dunia II berakhir 1945." → "II"
       bocor → supertonic baca "i i".
  - Fix v0.5.5 (semua di normalize_numbers_id, num2words TETAP dipakai sebagai int→words):
    * 0a: Roman jadi case-INSENSITIVE. Guard false-positive dipindah ke _roman_to_int
      (validasi canonical: parse + re-convert + bandingkan). "mix"/"lid"/"div" tetap
      reject karena bukan canonical roman (M-I-X → total 1009 → re-convert "MIX" ≠ "mix"
      uppercase "MIX" → "MXIX" mismatch → reject). Test verified.
    * 0b: punctuation heading diperluas → `[.)|colon|hyphen|en/em-dash]` (dot, close-paren, colon, hyphen,
      en-dash, em-dash). Cocok untuk "II. ", "II) ", "II: ", "II - ", "II — ". Whitespace antara
      Roman dan punctuation dipreserve (sebelumnya whitespace-star menelan space → "IV - " jadi "empat-").
    * 0c (NEW): Roman standalone di tengah kalimat. HANYA uppercase Roman 2+ karakter.
      Pattern: word-boundary + canonical Roman (2+ char uppercase) + word-boundary.
      Guard ketat:
        - Lowercase/mixed-case ("mix", "Div", "lid") DITOLAK di level regex (uppercase-only).
          Walau valid canonical Roman (MIX=1009, DIV=504), kemungkinan besar kata biasa.
        - Single char ("I","V","X","L","C","D","M") DITOLAK (ambigu: I=pronoun, V=versus,
          X=Twitter, dll). "Bab I" tetap jalan via pattern 0a.
      Trade-off: lowercase standalone tanpa keyword ("abad ii masehi") tidak dinormalisasi
      (tapi "abad II" uppercase jalan). Acceptable — input formal pakai uppercase Roman.
    * 0d (NEW): Ordinal Romawi ke-IV / ke-XII / ke-ii. num2words(int, to='ordinal') sudah
      include prefix "ke" (4→"keempat"). URUTAN: 0d HARUS sebelum 0c, kalau tidak "IV" di
      "ke-IV" jadi "empat" duluan → 0d tidak match → output "ke-empat" (double prefix bug).
  - Test verified (35 unit + 7 e2e real-world markdown, all PASS):
    * "Bab I" → "Bab satu"        (0a, case-insensitive ✓)
    * "bab ii" → "bab dua"        (0a, lowercase ✓ — sebelumnya BOCOR di v0.5.4)
    * "Bab ii." → "Bab dua."      (0a lowercase + punct ✓ — sebelumnya BOCOR)
    * "II: Metode" → "dua: Metode" (0b expanded ✓ — sebelumnya BOCOR)
    * "IV - Hasil" → "empat - Hasil" (0b expanded + whitespace preserve ✓ — sebelumnya BOCOR)
    * "Perang Dunia II berakhir ..." → "... dua berakhir ..." (0c ✓ — sebelumnya BOCOR)
    * "Paus Yohanes Paulus II wafat 2005." → "... dua wafat dua ribu lima." (0c ✓)
    * "Dinasti ke-IV" → "Dinasti keempat" (0d ✓ — sebelumnya BOCOR / double-prefix)
    * "Saya mix lagu ini." → "Saya mix lagu ini." (false-positive guard ✓, "mix" reject)
    * "I am here." → "I am here." (single-char guard ✓, "I" standalone tidak diubah)
    * Arab numeral "Tahun 2026 ada 50.000 orang." → tetap jalan (control ✓)
    * Full pipeline strip_markdown → normalize → chunk_sentences: no roman leak, no
      double-prefix bug (test_full_pipeline.py).

v0.5.4 (04 Dec 2026) — FIX: Roman numeral normalization (angka Romawi dibaca huruf).
  - User feedback: "pembacaan angka romawi masih aneh, angka I dibaca i (seharusnya satu),
    angka II dibaca ii (seharusnya dua). apa yg salah? apa num2word bisa kita update?"
  - Root cause: num2words TIDAK handle Roman input (AttributeError 'str_to_number' —
    verified: num2words("I", lang='id') raises error). num2words cuma convert angka Arab
    (int/float). Angka Romawi (I, II, III) adalah huruf → num2words lewati → supertonic
    terima "I"/"II" sebagai huruf → dibaca "i"/"ii" (nama huruf).
  - Fix: tambah Roman→int→words conversion di normalize_numbers_id (pre-process sebelum
    num2words). BUKAN update num2words library (memang bukan fiturnya).
  - 2 pattern Roman (v0.5.4):
    * 0a. keyword+Roman: "Bab I" / "Chapter II" / "Volume III" / "Pasal IV" → "Bab satu" /
      "Chapter dua" / "Volume tiga". Keyword: bab/chapter/bagian/section/pasal/volume/
      jilid/season/musim/episode/seri/buku/book/novel/cerita/kisah/part (case-insensitive).
      Roman UPPERCASE only (hindari false positive "mix", "lid", "div").
    * 0b. heading marker: "I. " / "II) " di awal baris → "satu. " / "dua) " (outline format).
  - Validasi canonical: _roman_to_int parse left-to-right (subtractive), re-convert int→Roman,
    bandingkan dengan input. Reject non-standard ("ID", "IC", "VX") + range 1-3999.
  - Pattern yg TIDAK dinormalisasi: Romawi tanpa keyword context (mis. "III" standalone di
    prose — ambigu, bisa nama/abbrev). Hanya Romawi setelah keyword ATAU heading marker.

v0.5.3 (03 Dec 2026) — NEW: SRT cue split — fix subtitle memenuhi layar saat cue panjang.
  - User feedback: "untuk generate subtitle (setelah wav ada) = sering cue panjang, sehingga
    ketika render img jadi burn srt dan jadi mp4 = subtitle memenuhi layar karena cue panjang.
    bisakah whisper bikin cue pendek saat baca wav? ... cue pendek saja, misalnya 1 kata atau
    mungkin maksimal 3-4 kata atau maksimal 1 kalimat."
  - Riset whisper.cpp: ada flag -ml (max segment length) TAPI experimental + char-based (cut
    mid-phrase). v0.4.8 lesson keras: JANGAN tambah flag spekulatif ke whisper command proven
    v0.4.5 (risiko regresi: build gak kenal → error → SRT gagal).
  - Fix: Post-process SRT setelah whisper generate. Split cue panjang → cue pendek per strategy.
    Timing proportional (durasi cue dibagi proporsional per kata). Whisper command UNCHANGED.
  - 5 strategy (user pick di Step 4, default word_3):
    * default  = whisper segment (bisa panjang, no split)
    * word_1   = 1 kata per cue (karaoke-style, flash cepat)
    * word_3   = max 3 kata per cue (REKOMENDASI — balance pendek + readable) ★
    * word_4   = max 4 kata per cue (sedikit lebih long)
    * sentence = max 1 kalimat per cue (natural reading, reuse split_sentences_id v0.5.2)
  - Applied ke mode A/B/C (SRT generated atau ready). Split SRT dipakai render + ducking.
  - Output: {stem}.{strategy}.srt (split) + original whisper SRT tetap dipertahankan.
  - CLI: --srt-cue-strategy {default,word_1,word_3,word_4,sentence}
  - Trade-off: timing proportional (±0.2s lag vs actual speech) — acceptable untuk subtitle
    display (read-along, bukan karaoke-exact). Kalau user mau exact word sync → v0.5.4 tambah
    -ml 1 (dengan fallback ke post-process kalau build gak support).

v0.5.2 (03 Dec 2026) — NEW: Sentence split + number normalize (supertonic path only):
  - User feedback: "pada mode model supertonic di v0.5.1 = di mac user sudah jalan, tapi
    'agak' kurang natural. Bisakah parsing text dari awal dipisah/split per kalimat?
    mungkin dibikin banyak cue, setidaknya mengikuti tanda baca, dalam pembacaan angka
    juga kurang aurat, apakah bisa di normalisasi?"
  - Riset supertonic (PyPI): engine SUDAH normalisasi angka internal TAPI pakai KONVENSI
    ENGLISH (','=thousand, '.'=decimal). Indonesian BERBALIK ('.'=thousand, ','=decimal).
    Akibatnya '50.000' (ID=lima puluh ribu) dibaca supertonic "fifty point zero zero zero"
    → "kurang aurat". Splitting internal supertonic = char-based 300 char (BUKAN sentence
    boundary) → kalimat terpotong mid-way → prosody flat.
  - Fix 2 fitur (HANYA supertonic path, edge-tts sudah OK baca angka Indonesian native):
    1. normalize_numbers_id(text) — pre-convert SEMUA angka → words Indonesian via
       num2words(lang='id'). 9 pattern: uang Rp/$, persen, ordinal ke-N, tahun+an,
       desimal comma (ID), ribuan dot (ID), desimal dot (English), integer murni.
       Verified: 50000→"lima puluh ribu", 3.14→"tiga koma satu empat", "kelima".
       Bypass supertonic English convention → angka dibaca Indonesian native.
    2. split_sentences_id(text) + chunk_sentences(text, max_chars=300) — split per
       kalimat (protect abbreviasi dll./No./Th. + angka + URL + inisial), merge kalimat
       pendek sampai ~300 char. Vs v0.5.1 chunk_paragraphs 1500 char → supertonic fokus
       1-3 kalimat per call → prosody lebih natural.
    3. Crossfade antar chunk 50ms → 150ms (SENTENCE_CROSSFADE_MS) = natural pause antar
       kalimat (vs 50ms antar paragraph).
  - Dependency baru: num2words (pip install num2words, pure Python 50KB, no heavy deps).
    Kalau belum install → normalize_numbers_id return text as-is (graceful fallback,
    supertonic baca angka English convention seperti v0.5.1).
  - Edge-tts path TIDAK diubah (user confirm: "untuk edge sudah ok dalam baca angka").
  - Pattern TIDAK dinormalisasi (biarkan supertonic handle): tanggal 17/8/1945 (ambigu),
    romawi III/IV (konteks-dependent), range 1945-2026 (bisa tahun/count).

v0.5.1 (03 Dec 2026) — NEW: Supertonic voice picker (10 voice, mirror edge-tts UX):
  - User request: "pada tts supertonic = buat ada pilihan voice = F1, F2, F3, F4, F5,
    M1, M2, M3, M4, M5 sebagaimana tts edge ada pilihan ardi, gadis dll. saat ini
    supertonic di mac user sudah jalan, cuma pilihan suara default hanya M5, padahal
    aslinya untuk bahasa indonesia ada 5 perempuan dan 5 laki-laki."
  - Riset mendalam supertonic-1.3.1 (PyPI source, diverifikasi langsung dari package):
    * pipeline.py:140  get_voice_style() docstring — "10 built-in voices: M1..M5, F1..F5"
    * loader.py:441    load_voice_style_from_name() baca JSON
                       ~/.cache/supertonic3/voice_styles/{M1..M5,F1..F5}.json
    * __init__.py:26   contoh Korean pakai SAME style dari get_voice_style("M1")
    * README:50-52     "Multilingual — just swap `lang` and the input text"
  - KESIMPULAN KRITIS: voice style = style vector LANGUAGE-AGNOSTIC. Parameter `lang`
    di synthesize() HANYA affect text tokenization (phoneme/grapheme), BUKAN voice.
    Jadi M1-M5/F1-F5 SEMUANYA jalan untuk Indonesia (id) — bukan cuma M5. Bug v0.5.0
    BUKAN di engine supertonic (engine sudah benar, tts.get_voice_style(voice) sudah
    dipanggil dgn voice apapun), tapi di TUI: tidak ada prompt voice interaktif
    (cuma --voice CLI flag default M5). v0.5.1 fix = tambah prompt interaktif.
  - Fix (3 perubahan minimal, drop-in):
    1. Constant SUPERTONIC_VOICES = 10 tuple (code, label) — F1-F5 perempuan, M1-M5
       laki-laki. Label = code + gender + index SAJA (supertonic-1.3.1 tidak publish
       deskripsi per-voice, jadi TIDAK invent karakterisasi nada cerah/dalam/dll).
    2. prompt_supertonic_voice() — mirror prompt_edge_voice(): questionary.select
       10 voice, default highlight M5 (DEFAULT_VOICE). Return code ('F1'..'M5').
    3. main() Step 4: kalau --voice=M5 (default) → TUI prompt voice; kalau user pass
       --voice F3 eksplisit → pakai F3 skip prompt. Identik dgn pola args.edge_voice.
  - Display: print voice + gender (perempuan/laki-laki) di Step 4, ringkasan, dan
    process_bab — supaya user yakin voice yg dipilih benar sebelum render jalan.
  - Backward compatible: --voice=M5 (default) sekarang TRIGGER prompt (user tekan
    Enter = M5, sama seperti v0.5.0). Non-interaktif mode: pass --voice F3 eksplisit
    untuk skip prompt (cocok untuk batch script / cron).

v0.5.0 (30 Nov 2026) — NEW: Edge TTS engine option (adopt dari edge-tts-tui v7.6):
  - User request: "mix-audiobook nambah fitur edge tts, adopsi dari edge-tts tui".
  - Mode A (text → WAV): user pilih engine — supertonic (existing) atau edge-tts (NEW).
  - Edge TTS: Microsoft Edge TTS Python, 4 voice ID/Jawa (Ardi/Gadis/Dimas/Siti), free, online.
  - Rate adjustable (+0%/-10%/+10%), Pitch adjustable (+0Hz/-10Hz/-15Hz/+10Hz/+15Hz).
  - Adopt helpers dari edge-tts-tui v7.6:
    * generate_cue_tts() — Edge TTS call + 429 retry backoff (30/60/120s auto-recover).
    * normalize_tts_text() — strip aksen Jawa (é/è/ê → e) + hapus tag italic/bold/u.
    * decode_mp3_to_pcm() — MP3 → PCM via ffmpeg (s16le mono).
    * trim_silence_asymmetric() — trim silence head/tail (-30dB, 30ms padding).
    * peak_normalize() — normalize ke -2 dBFS, skip kalau di bawah -50dB noise floor.
    * format_edge_rate() — ratio → '+50%' string.
  - Cache per paragraph (MD5 hash text+voice+pitch) di .cache subdir → resume support
    kalau Ctrl+C mid-process (chunk yg sudah generate skip di run berikutnya).
  - Output match supertonic: WAV 48kHz stereo 16-bit
    (Edge TTS native 24kHz mono → resample 24kHz→48kHz + upmix mono→stereo).
  - Backward compatible: default engine = supertonic (v0.4.8 behavior preserved).
  - Tidak diadopsi (out of scope): lock file paralel (mix-audiobook render sequential),
    SRT-driven Smart Fit (SRT di-generate AFTER WAV via whisper, gak ada timing constraint),
    move WAV ke HDD arsip (WAV tetap di AUDIOBOOK_INPUT_DIR).

v0.4.8 (29 Nov 2026) — AUDIT FIX: hapus 3 bug v0.4.7 yang bisa memutus SRT gen:
  - User: "AI sudah 3 kali fix, semua gagal, sebelum saya download. ai audit code,
    baca pelan-pelan, pastikan tak ada kesalahan."
  - BUG #1 KRITIS: flag `-pp` spekulatif. -pp = print-progress (bukan transcript).
    Lebih bahaya: command v0.4.5 (tanpa -pp) PROVEN working → tambah -pp = risiko error exit
    → SRT gen GAGAL → regresi. FIX: revert command ke v0.4.5 (TANPA -pp). Heartbeat cukup.
  - BUG #2: expect_text_next shared state antara stdout+stderr reader → race condition.
    FIX: make_parser() factory → parser + state PER-STREAM terpisah.
  - BUG #3: print() dari 3 thread tanpa lock → interleave. FIX: print_lock + safe_print().
  - Heartbeat logic verified benar — fire di t=10s kalau no cue, pause saat cue mengalir.
  - Strategi final (minimal-risk): command v0.4.5 proven + heartbeat (gak sentuh command)
    + parser best-effort + note "build gak stream transcript" kalau 0 cues tapi SRT ada.

v0.4.7 (29 Nov 2026) — FIX: Heartbeat fallback + dual-format parser (iterasi 3, ada bug):
  - User feedback (iterasi 3): "masih sepi" + "0 cues" padahal SRT file berhasil dibuat.
  - Diagnosis pasti: build whisper-cli user TIDAK stream transcript ke stdout/stderr saat
    transcribe (kemungkinan -of suppress print_realtime, atau build tanpa realtime callback).
    Stdout kosong total → parser gak nemu cue → sepi. Tapi SRT file tetap ditulis di akhir.
  - Fix tiga lapis:
    1. Parser diperluas: tangkap DUA format — (a) realtime satu-baris "[ts --> ts]  text"
       dan (b) SRT block multi-baris "index\\nts-->ts\\ntext". Parse stdout DAN stderr.
    2. HEARTBEAT fallback: thread cetak "⏳ transcribing... Xs elapsed" tiap 10s selama gak
       ada cue baru → terminal TIDAK PERNAH sepi, minimal ada elapsed time indicator.
    3. Verbose flag: tambah `-pp` (print progress) ke cmd untuk memaksa whisper.cpp emit
       progress kalau build-nya support.
    4. Hasil: kalau 0 cues tapi SRT file ada → print note "build tidak stream realtime,
       SRT ditulis di akhir". User tahu ini normal, bukan hang.
  - Contract preserved: timeout 3600s (kill), return True/False, stderr tail on failure.

v0.4.6 (29 Nov 2026) — NEW: Live transcript display saat whisper generate SRT (iterasi 1-2):
  - User feedback: "saat srt bekerja = sepi, bisakah dibuat ada proses yg terlihat = misal
    menampilkan text yg muncul?"
  - Diagnosis: whisper-cli -osrt -of tulis SRT ke FILE di akhir (output_write setelah
    whisper_full selesai) → tailing file gak real-time. whisper.cpp print segments ke STDOUT
    baris-demi-baris saat transcribe (via whisper_print_segment_callback) → ini sumber live.
  - Fix: Popen stdout=PIPE (live transcript) + stderr=PIPE (error tail), dua thread reader.
    Parser ambil teks cue (line setelah "-->"), tampilkan `[<n>] <text>` baris-demi-baris.
    Skip index/timestamp/blank/noise.
  - Preserve contract: timeout 3600s (kill process), return True/False, stderr tail on failure.
  - Bonus: tampilkan cue count di akhir (`✓ SRT selesai: N cues`).

v0.4.5 (29 Nov 2026) — NEW: Pilih range bab (mis. 1-5, 6-10) untuk render bertahap:
  - User request: "user bisa pilih mau batch berapa, misal bab 1 sampai 5, lalu setelah selesai
    pilih bab 6 sampai 10." Workflow render bertahap tanpa pilih satu-satu atau render semua.
  - Step 3 scope sekarang 3 opsi: Batch semua / Pilih range bab / Pilih bab tunggal.
  - prompt_bab_range(babs): input "START-END" 1-based inclusive. Accept hyphen/en-dash/em-dash,
    spaces around separator. Re-prompt on invalid (empty, non-numeric, start>end, out-of-range,
    wrong format, three-part).
  - Index hint (bab 1 + bab N) sebelum prompt supaya user tahu numbering.
  - Confirmation: list selected babs dengan index (full ≤5, truncated >5).

v0.4.4 (25 Nov 2026) — NEW: Backsound mode constant (default) vs ducking (opt-in):
  - User feedback: TTS audiobook = narration padat (cue coverage 106%), ducking bikin telinga
    "kaget" walaupun cosine S-curve. Constant mode = music stabil sepanjang video.
  - Constant (default): volume=factor (stabil), no envelope, no amultiply. ~15-20% lebih cepat.
  - Ducking (opt-in): SRT-driven envelope × amultiply (untuk jeda panjang antar paragraf).
  - Param: `backsound_mode` ('constant'/'ducking'), `constant_level_db` (18/20/22/24).
  - Step 4: prompt mode + level. Constant skip duck level/fade. Ducking pakai prompt lama.

v0.4.3 (25 Nov 2026) — NEW: Logo overlay (burn PNG ke video corner, backport mix-tui.py v3.8.2):
  - User request: "di mix tui ada burn logo, ai bisa adopsi burn logo juga?"
  - Auto-detect logo PNG via find_logo_file() di 3 lokasi prioritas:
    1. HDD/input/audiobook/logo.png (kalau HDD ter-colok)
    2. ~/Dubbing/logo.png (SSD, default Dubbing workspace)
    3. Script dir/logo.png (portable)
  - User pick position (4 corner: top-right/top-left/bottom-right/bottom-left).
  - User pick opacity (100% full / 50% subtle / 30% very subtle watermark).
  - Filter chain: [logo_idx:v]format=rgba,scale=SIZE:SIZE,colorchannelmixer=aa=OPACITY[logo_input];
    [vsub][logo_input]overlay=X:Y[vout]
  - colorchannelmixer=aa=opacity: alpha channel multiply (preserve RGB, hanya reduce transparency).
    Mix-tui v3.8.2 tidak ada opacity — enhancement baru v0.4.3.
  - Input index management:
    - No backsound + logo: 3 input (thumb=0, wav=1, logo=2)
    - Backsound no ducking + logo: 4 input (thumb=0, wav=1, backsound=2, logo=3)
    - Backsound with ducking + logo: 5 input (thumb=0, wav=1, backsound=2, envelope=3, logo=4)
  - No-backsound + logo: switch dari -vf/-af ke -filter_complex (perlu chain video filter).
  - Kalau no logo: behavior sama seperti v0.4.2 (existing -vf/-af atau -filter_complex path).

v0.4.2 (25 Nov 2026) — FIX "kaget di telinga" saat cue boundary (music naik-turun mendadak):
  - Root cause: linear fade shape punya derivative discontinuity (kink) di 4 titik
    (start/end ramp-in, start/end ramp-out) → audible swoosh/click di cue boundary.
  - FIX: linear → cosine S-curve (0.5 - 0.5·cos(π·t)) di generate_duck_envelope_wav.
    Cosine punya zero slope (derivative=0) di kedua ujung → transisi mulus tanpa kink.
  - Default fade_ms naik 200 → 400ms (industry standard ducking music = 400-800ms smooth pumping).
  - Tambah param `duck_fade_ms` (user pick 200/400/600/800ms di Step 4, default 400).
  - Handle segmen pendek (< 2×fade): ramp-in & ramp-out overlap → peak triangle (no flat hold),
    peak amplitude scales down supaya micro-segments tidak pumping audible (relevant untuk
    audiobook padat — 89.7% cue coverage = gap antar cue sering < 800ms).
  - Manfaat: cue boundary jadi "breathing" mulus, music terasa natural naik-turun.

v0.4.1 (25 Nov 2026) — REMOVE Ken Burns (image static, biar render tidak berat):
  - User request: "efek hapus saja, image still saja, biar tidak berat".
  - Hapus zoompan filter chain dari render_mp4 — thumbnail sekarang static (scale + crop only).
  - Hapus KEN_BURNS_ZOOM_END constant.
  - Hapus --no-ken-burns argparse flag (tidak relevan lagi — selalu static).
  - Hapus ken_burns param dari render_mp4() dan process_bab() signature.
  - Hapus "Ken Burns" display dari Step 4 options + ringkasan.
  - Manfaat: render jauh lebih ringan (no per-frame zoompan computation), ffmpeg ~30-50% lebih cepat.
    Static image juga cocok untuk audiobook (thumbnail sebagai "album cover", bukan motion video).

v0.4 (25 Nov 2026) — NEW: Optional backsound music dengan SRT-driven ducking (amultiply + envelope WAV):
  - Backport dari mix-tui.py v3.7.6 ducking approach: generate envelope WAV mono (1.0 = normal,
    duck_value saat cue) → amultiply music × envelope → duck music saat narration cue.
  - Duck level: -18 dB default (music volume ~12.5% saat cue, music masih audible sebagai whisper
    background, narration dominan). User pick -6 / -12 / -18 / -24 dB di Step 4.
  - Music base volume: 1.0 (normal, tidak di-attenuate — sesuai user request "volume music normal saja").
    Volume actual saat cue = base × duck_factor = 1.0 × 0.125 = 0.125 (-18 dB).
  - Fade 200ms di cue boundary (smooth transition, no "kaget" cut — user confirmed 200ms).
  - Intro fade-in 2s + outro fade-out 2s (user request "intro dikit") via afade filter.
  - List backsound files di ~/Dubbing/ atau script dir (extensions .m4a/.mp3/.wav/.aac/.flac),
    user pilih salah satu atau "[No backsound]". Future-proof untuk music lain (user request #5).
  - Kalau no SRT available + backsound ON: warning + skip ducking (constant music volume = base).
  - Kalau no backsound: v0.3 behavior exactly (existing -vf + -af path, no filter_complex overhead).

v0.3 — FIX Ken Burns "statis" + hardware encoder + ETA progress:
  - FIX Ken Burns invisible: zoom range 1.0→1.08 (8% over 17 min = 0.08 px/s, matematis
    invisible mata manusia) → 1.0→1.20 (20% over 17 min = ~1.2%/menit, baru kelihatan).
    [v0.4.1: Ken Burns dihapus entirely — image static, biar render tidak berat]
  - Tambah -framerate {RENDER_FPS} di input image (defensive — match input fps dengan output fps).
  - Switch encoder libx264 (CPU, 8 menit) → h264_videotoolbox (Apple Silicon hardware,
    ~1-2 menit, ~5-10x lebih cepat). Bitrate 1.5 Mbps default untuk 1080x1920 vertical.
  - Backport run_ffmpeg_with_progress dari mix-tui.py v3.11.7: progress bar real-time
    dengan percent, time, size, speed, elapsed, ETA. Tidak lagi "loading tanpa feedback".
  - Tambah -movflags +faststart untuk web/YouTube streaming (moov atom di awal file).
  - Output debug stderr 40 baris terakhir kalau gagal (sudah ada di v0.2, dipertahankan).

v0.2 — FIX render MP4 gagal ("Error opening output files: Invalid argument"):
  - Backport mix-tui.py v3.11.6: subtitles filter pakai ONE quote pair (cuma force_style
    yang di-quote), path SRT UNQUOTED via temp symlink dengan nama clean.
  - Backport mix-tui.py v3.11.7: find_ffmpeg()/find_ffprobe() prioritaskan ffmpeg-full.
  - Fix stderr capture: print 40 baris terakhir full (v0.1 potong 500 char, sembunyi error).
  - Cleanup symlink temp file di finally block.

v0.1 — initial release.

3 Mode auto-detect per bab:
- Mode A (text→full): .txt/.md ada, .wav absent → supertonic TTS → WAV → whisper SRT → render
- Mode B (WAV→render): .wav ada, .srt absent → whisper SRT → render
- Mode C (ready): .wav + .srt ada → langsung render

v0.4 backsound flow:
- Step 4: list backsound files (.m4a/.mp3/.wav/.aac/.flac di ~/Dubbing/ atau script dir),
  user pilih atau "[No backsound]". Juga prompt duck level (default -18 dB).
- process_bab: parse SRT → duck segments (lead/tail 100ms). Pass ke render_mp4.
- render_mp4 (with backsound): build -filter_complex dengan 4 input:
    [0:v] = thumbnail (looped, static scale+crop + subtitle)
    [1:a] = narration WAV (loudnorm -16 LUFS)
    [2:a] = backsound m4a (looped via -stream_loop -1, volume base, intro fade)
    [3:a] = envelope WAV (1.0 normal, duck_factor saat cue, fade 200ms boundary)
  [2:a] × [3:a] amultiply → [bg_ducked]; [narr][bg_ducked] amix → [aout]
- Cleanup envelope WAV temp file di finally block.

Input:  HDD/input/audiobook/{judul}/season-N/S1_B001.{txt,md,wav,jpg,srt}
Output: HDD/audiobook/{judul}/season-N/S1_B001.mp4

Backend:
- supertonic (TTS lokal, deterministic, 10 voice F1-F5/M1-M5, default M5, prompt v0.5.1) — pip install supertonic
- edge-tts (TTS Microsoft Edge, 4 voice ID/Jawa, free, online) — pip install edge-tts
- whisper-cli (SRT gen, whisper.cpp Metal GPU) — brew install whisper.cpp
- ffmpeg (render: static image + subtitles burn + loudnorm -16 LUFS + optional backsound)

Resolution: auto-detect thumbnail aspect → vertical 1080x1920 / horizontal 1920x1080 / square 1080x1080
(default vertical, HP-friendly untuk YouTube)

Estimasi per bab 15 menit (engine-dependent):
- supertonic: ~11s TTS + whisper ~3min + ffmpeg ~3-4min ≈ 6-8 menit (v0.4.1: ffmpeg lebih cepat)
- edge-tts  : ~30-60s TTS (online, tergantung jaringan + retry 429) + whisper ~3min + ffmpeg ~3-4min ≈ 7-9 menit
(+0.5-1min backsound untuk kedua engine)
"""

import os
import sys
import re
import io
import math
import wave
import struct
import subprocess
import shutil
import argparse
import time
import glob
import tempfile
import uuid
import hashlib
from pathlib import Path

try:
    import questionary
except ImportError:
    print('❌ questionary tidak terinstall. Install: pip install questionary')
    sys.exit(1)

try:
    from config import ensure_hdd, AUDIOBOOK_INPUT_DIR, AUDIOBOOK_DIR
except ImportError:
    print('❌ config.py tidak ditemukan. Pastikan config.py di folder yg sama.')
    sys.exit(1)


# ============================================================
# Constants
# ============================================================

NARR_SAMPLE_RATE = 48000      # supertonic narration output (stereo, project standard)
NARR_CHANNELS = 2
SUPERTONIC_NATIVE_SR = 44100  # supertonic native (resample ke 48kHz)
DEFAULT_VOICE = 'M5'          # laki netral (user pick Q4)
DEFAULT_STEPS = 8
DEFAULT_SPEED = 1.05
LUFS_TARGET = -16             # YouTube loudness target (user pick Q5)
RENDER_FPS = 30
MAX_CHUNK_CHARS = 1500        # supertonic per-call text limit safety (edge-tts path, legacy)
CROSSFADE_MS = 50             # antar chunk WAV (edge-tts path + mode B/C)
# v0.5.2: Sentence split + number normalize (supertonic path only)
MAX_SENTENCE_CHARS = 300      # supertonic: merge kalimat pendek sampai ~300 char (match internal max_chunk_length)
SENTENCE_CROSSFADE_MS = 150   # supertonic: crossfade antar kalimat (natural pause, vs 50ms antar paragraph)
# v0.5.3: SRT cue split strategy (fix subtitle memenuhi layar saat cue panjang)
SRT_SPLIT_DEFAULT = 'word_3'  # recommended: max 3 kata per cue (balance pendek + readable)
SRT_SPLIT_STRATEGIES = ('default', 'word_1', 'word_3', 'word_4', 'sentence')
SRT_SPLIT_LABELS = {
    'default': 'default (whisper segment — bisa panjang)',
    'word_1': '1 kata per cue (karaoke-style, flash cepat)',
    'word_3': 'max 3 kata per cue (REKOMENDASI — balance pendek + readable)',
    'word_4': 'max 4 kata per cue (sedikit lebih long)',
    'sentence': 'max 1 kalimat per cue (natural reading)',
}

# v0.3: Encoder config (backport mix-tui.py style)
VIDEO_BITRATE = '1.5M'        # h264_videotoolbox target bitrate (1080x1920 vertical)
VIDEO_ENCODER = 'h264_videotoolbox'  # Apple Silicon hardware encoder (~5-10x vs libx264)

# v0.4: Backsound music dengan SRT-driven ducking
DEFAULT_DUCK_LEVEL_DB = 18        # -18 dB saat cue (music ~12.5% volume, masih audible bg)
BACKSOUND_BASE_VOLUME = 1.0       # music overall volume (user request "normal saja", no attenuate)
# v0.4.2: Cosine S-curve fade (was linear 200ms — kink terdengar "kaget").
# Default naik 200→400ms (industry standard ducking music = 400-800ms, smooth pumping).
DEFAULT_DUCK_FADE_MS = 400           # v0.4.2 default fade in/out di cue boundary
DUCK_LEAD_MS = 100                # lead 100ms sebelum cue (anticipate speech start)
DUCK_TAIL_MS = 100                # tail 100ms setelah cue (let speech tail fade natural)
BACKSOUND_INTRO_FADE_S = 2.0      # intro fade-in 2s (user request "intro dikit")
BACKSOUND_OUTRO_FADE_S = 2.0      # outro fade-out 2s (smooth ending, no abrupt cut)
BACKSOUND_EXT = ('.m4a', '.mp3', '.wav', '.aac', '.flac')  # supported backsound extensions
ENVELOPE_SAMPLE_RATE = 48000      # mono envelope WAV sample rate (match supertonic output 48kHz)

# v0.4.4: Backsound mode — constant (default, TTS audiobook) vs ducking (opt-in, jeda panjang).
# User feedback: TTS narration padat (cue coverage 106%), ducking bikin telinga "kaget".
# Constant = music stabil sepanjang video.
BACKSOUND_MODE_CONSTANT = 'constant'   # music volume stabil (no envelope, no amultiply)
BACKSOUND_MODE_DUCKING = 'ducking'     # SRT-driven ducking (opt-in, untuk jeda panjang)
BACKSOUND_MODES = (BACKSOUND_MODE_CONSTANT, BACKSOUND_MODE_DUCKING)
DEFAULT_BACKSOUND_MODE = BACKSOUND_MODE_CONSTANT
# Constant level: music di-attenuate sekali, stabil sepanjang video.
DEFAULT_CONSTANT_LEVEL_DB = 18         # -18 dB (12.5% volume, whisper bg, tidak ganggu narration -16 LUFS)
CONSTANT_LEVEL_OPTIONS = (18, 20, 22, 24)  # -18 / -20 / -22 / -24 dB (12.5% / 10% / 7.9% / 6.3% volume)

# v0.4.3: Logo overlay (burn PNG logo ke video, backport mix-tui.py v3.8.2 + enhancements)
# Auto-detect logo PNG di ~/Dubbing/logo.png atau HDD/input/audiobook/logo.png.
# User pick position (4 corner) + opacity (full 100% / subtle 50%) + size.
DEFAULT_LOGO_SIZE = 100           # logo ukuran 100x100 px (mix-tui v3.8.2: was 150, user "terlalu besar")
DEFAULT_LOGO_MARGIN = 20          # margin dari pinggir video (px) — 20 supaya tidak nempel edge
DEFAULT_LOGO_OPACITY = 1.0        # 1.0 = full opaque, 0.5 = subtle watermark (mix-tui tidak ada opacity)
LOGO_POSITIONS = ('top-right', 'top-left', 'bottom-right', 'bottom-left')
LOGO_EXT = ('.png',)              # PNG only (perlu alpha channel untuk transparan)

# Resolution map (auto-detect from thumbnail aspect)
RES_VERTICAL = (1080, 1920, 'vertical')
RES_HORIZONTAL = (1920, 1080, 'horizontal')
RES_SQUARE = (1080, 1080, 'square')


# v0.5.0: Edge TTS engine option (adopt dari edge-tts-tui v7.6)
# User request: "mix-audiobook nambah fitur edge tts, adopsi dari edge-tts tui".
TTS_ENGINE_SUPERTONIC = 'supertonic'   # existing, lokal, deterministic
TTS_ENGINE_EDGE = 'edge-tts'           # NEW v0.5, Microsoft Edge, online, free
TTS_ENGINES = (TTS_ENGINE_SUPERTONIC, TTS_ENGINE_EDGE)
DEFAULT_TTS_ENGINE = TTS_ENGINE_SUPERTONIC   # backward compatible (v0.4.8 behavior)

# Edge TTS voices — 4 pilihan (match edge-tts-tui v7.6 EDGE_VOICES).
# Format label: nama + bahasa + gender, urutan: Indonesia dulu (laki-perempuan), lalu Jawa.
EDGE_VOICES = [
    ('id-ID-ArdiNeural',  'Ardi  — Indonesia, laki-laki'),
    ('id-ID-GadisNeural', 'Gadis — Indonesia, perempuan'),
    ('jv-ID-DimasNeural', 'Dimas — Jawa, laki-laki'),
    ('jv-ID-SitiNeural',  'Siti  — Jawa, perempuan'),
]
DEFAULT_EDGE_VOICE = 'id-ID-ArdiNeural'
DEFAULT_EDGE_RATE = '+0%'     # +0% natural, -10% lambat, +10% cepat
DEFAULT_EDGE_PITCH = '+0Hz'   # +0Hz natural, -10Hz/-15Hz lebih bas, +10Hz/+15Hz lebih tinggi

# v0.5.1: Supertonic voices — 10 built-in (match supertonic-3 default voice_styles JSON).
# User request: "pada tts supertonic = buat ada pilihan voice = F1..F5, M1..M5
#   sebagaimana tts edge ada pilihan ardi, gadis dll. saat ini supertonic di mac
#   user sudah jalan, cuma pilihan suara default hanya M5, padahal aslinya untuk
#   bahasa indonesia ada 5 perempuan dan 5 laki-laki."
#
# Riset supertonic-1.3.1 (PyPI source, diverifikasi langsung dari package):
#   - pipeline.py:140  get_voice_style() docstring: "10 built-in voices: M1..M5, F1..F5"
#   - loader.py:441    load_voice_style_from_name() baca JSON
#                       ~/.cache/supertonic3/voice_styles/{M1..M5,F1..F5}.json
#   - __init__.py:26   contoh Korean pakai SAME style dari get_voice_style("M1")
#   - README:50-52     "Multilingual — just swap `lang` and the input text"
#
# KESIMPULAN KRITIS: voice style = style vector LANGUAGE-AGNOSTIC. Parameter `lang`
# di synthesize() HANYA affect text tokenization (phoneme/grapheme), BUKAN voice.
# Jadi M1-M5/F1-F5 SEMUANYA jalan untuk Indonesia (id) — bukan cuma M5. Bug v0.5.0
# bukan di engine, tapi di TUI: tidak ada prompt voice (cuma --voice CLI default M5).
#
# Catatan label: supertonic-1.3.1 tidak publish deskripsi per-voice (M1=M2=...=M5
# cuma code di README/demo page). Label di bawah HANYA code + gender + index —
# TIDAK ada karakterisasi nada (cerah/dalam/dll) supaya tidak invent facts.
# User audition sendiri untuk pilih voice yg cocok per bab.
SUPERTONIC_VOICES = [
    ('F1', 'F1 — perempuan (voice 1/5)'),
    ('F2', 'F2 — perempuan (voice 2/5)'),
    ('F3', 'F3 — perempuan (voice 3/5)'),
    ('F4', 'F4 — perempuan (voice 4/5)'),
    ('F5', 'F5 — perempuan (voice 5/5)'),
    ('M1', 'M1 — laki-laki (voice 1/5)'),
    ('M2', 'M2 — laki-laki (voice 2/5)'),
    ('M3', 'M3 — laki-laki (voice 3/5)'),
    ('M4', 'M4 — laki-laki (voice 4/5)'),
    ('M5', 'M5 — laki-laki (voice 5/5, DEFAULT v0.4.8)'),
]

# Edge TTS native output: 24kHz mono MP3 → resample ke 48kHz stereo (match supertonic WAV).
EDGE_NATIVE_SR = 24000

# v0.5.0: Edge TTS chunk size — LEBIH KECIL dari supertonic (1500 → 600 chars).
# Alasan: Edge TTS Microsoft sering reject request dengan text > ~800 chars
# dengan error "No audio was received. Please verify that your parameters are correct."
# Tanpa limit kecil ini, chunk panjang gagal padahal text valid.
# 600 chars ≈ ~100 kata ≈ ~30-40s audio per chunk (cukup untuk cache resume granular).
EDGE_CHUNK_CHARS = 600

# 429 retry backoff schedule (detik) — adopt dari edge-tts-tui v7.4.
# Total max ~3.5 menit per cue kalau semua retry gagal (rare, hanya kalau Microsoft throttle heavy).
RATE_LIMIT_BACKOFF = [30, 60, 120]

# Audio post-processing constants (adopt dari edge-tts-tui v7.6, match web app src/lib/tts.ts).
TRIM_HEAD_DB = -30.0         # dB, asymmetric trim head (silence di awal)
TRIM_TAIL_DB = -30.0         # dB, asymmetric trim tail (silence di akhir)
TRIM_PADDING_MS = 30         # ms, padding setelah trim (avoid klik di boundary)
NORMALIZE_DBFS = -2.0        # peak normalize target (match web app)
NOISE_FLOOR_DB = -50.0       # skip normalize kalau peak di bawah noise floor


def db_to_amplitude(db):
    """Convert dB → linear amplitude factor. -18 dB → 0.125, -12 dB → 0.25, etc."""
    return 10 ** (db / 20.0)


# ============================================================
# Helpers
# ============================================================

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')


def print_banner():
    print('╔' + '═' * 62 + '╗')
    print('║  📚 Mix Audiobook TUI v0.5.4 — Audiobook MP4 generator        ║')
    print('║  text/WAV + thumbnail → MP4 + static img + sub + bg + logo     ║')
    print('║  TTS: supertonic (10 voice F1-F5/M1-M5) / edge-tts (online)    ║')
    print('╚' + '═' * 62 + '╝')


def format_duration(seconds):
    if seconds < 60:
        return f'{seconds:.1f}s'
    m = int(seconds // 60)
    s = int(seconds % 60)
    if m < 60:
        return f'{m}m{s}s'
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    return f'{h}j{m}m{s}s'


def get_audio_duration(path):
    """ffprobe audio duration in seconds."""
    ffprobe = find_ffprobe()
    if not ffprobe:
        return 0.0
    try:
        result = subprocess.run(
            [ffprobe, '-v', 'error', '-show_entries', 'format=duration',
             '-of', 'default=noprint_wrappers=1:nokey=1', path],
            capture_output=True, text=True, timeout=30)
        return float(result.stdout.strip())
    except Exception:
        return 0.0


def find_whisper_cli():
    """Cari whisper-cli binary (mirror whisper-tui pattern)."""
    path = shutil.which('whisper-cli')
    if path:
        return path
    for loc in ['/opt/homebrew/bin/whisper-cli', '/usr/local/bin/whisper-cli']:
        if os.path.isfile(loc):
            return loc
    return None


def find_whisper_model():
    """Cari ggml model whisper.cpp (prefer large > medium > small > tiny)."""
    search_dirs = [
        os.path.expanduser('~/.cache/whisper'),
        os.path.expanduser('~/.cache/whisper.cpp'),
        '/Volumes/HDD/Dubbing/whisper-models',
        os.path.expanduser('~/Dubbing/whisper-models'),
    ]
    candidates = []
    for d in search_dirs:
        if os.path.isdir(d):
            candidates.extend(glob.glob(os.path.join(d, 'ggml-*.bin')))
            candidates.extend(glob.glob(os.path.join(d, '*.bin')))
    candidates = list(dict.fromkeys(candidates))  # dedup preserve order

    def size_rank(p):
        n = os.path.basename(p).lower()
        for i, s in enumerate(['large', 'medium', 'small', 'base', 'tiny']):
            if s in n:
                return i
        return 99

    candidates.sort(key=size_rank)
    return candidates[0] if candidates else None


# v0.2 backport dari mix-tui.py v3.11.7: prioritize ffmpeg-full (Homebrew keg-only)
# sebelum which(). Auto-detect tanpa perlu user edit .zshrc PATH.
FFMPEG_FULL_CANDIDATES = [
    '/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg',   # Apple Silicon (M1/M2/M3)
    '/usr/local/opt/ffmpeg-full/bin/ffmpeg',      # Intel Mac
]
FFPROBE_FULL_CANDIDATES = [
    '/opt/homebrew/opt/ffmpeg-full/bin/ffprobe',  # Apple Silicon
    '/usr/local/opt/ffmpeg-full/bin/ffprobe',     # Intel Mac
]


def find_ffmpeg():
    """Cari binary ffmpeg — prioritaskan ffmpeg-full (keg-only) sebelum which()."""
    for loc in FFMPEG_FULL_CANDIDATES:
        if os.path.isfile(loc):
            return loc
    path = shutil.which('ffmpeg')
    if path:
        return path
    for loc in ['/opt/homebrew/bin/ffmpeg', '/usr/local/bin/ffmpeg', '/usr/bin/ffmpeg']:
        if os.path.isfile(loc):
            return loc
    print('  ❌ ffmpeg belum terinstall. Install: brew install ffmpeg (atau ffmpeg-full)')
    return None


def find_ffprobe():
    """Cari binary ffprobe — prioritaskan ffprobe dari ffmpeg-full sebelum which()."""
    for loc in FFPROBE_FULL_CANDIDATES:
        if os.path.isfile(loc):
            return loc
    path = shutil.which('ffprobe')
    if path:
        return path
    for loc in ['/opt/homebrew/bin/ffprobe', '/usr/local/bin/ffprobe', '/usr/bin/ffprobe']:
        if os.path.isfile(loc):
            return loc
    return None


# v0.3 backport dari mix-tui.py v3.11.7: progress bar real-time + ETA
def parse_ffmpeg_progress(line, total_dur):
    """Parse FFmpeg stderr line untuk extract progress.
    Format: 'size=   102kB time=00:01:23.45 bitrate= 100.2kbits/s speed=2.5x'
    Returns: dict {time_sec, percent, size_kb, speed} atau None.
    """
    m = re.search(r'time=(\d+):(\d+):(\d+(?:\.\d+)?)', line)
    if not m:
        return None
    h, mi, s = m.groups()
    time_sec = int(h) * 3600 + int(mi) * 60 + float(s)

    size_m = re.search(r'size=\s*(\d+)kB', line)
    size_kb = int(size_m.group(1)) if size_m else 0

    speed_m = re.search(r'speed=\s*([\d.]+)x', line)
    speed = float(speed_m.group(1)) if speed_m else 0

    percent = (time_sec / total_dur * 100) if total_dur > 0 else 0
    return {
        'time_sec': time_sec,
        'percent': min(percent, 100),
        'size_kb': size_kb,
        'speed': speed,
    }


def run_ffmpeg_with_progress(cmd, total_dur):
    """Jalankan FFmpeg dengan stderr parsing untuk progress bar real-time.
    Pakai threading untuk baca stderr line-by-line — hindari deadlock
    yang bisa terjadi kalau FFmpeg output > 64KB pipe buffer (Mac default).

    Backport mix-tui.py v3.11.7: return tuple (returncode, stderr_text).
    Caller punya akses ke stderr asli dari run yang gagal.
    """
    import threading
    import queue

    proc = subprocess.Popen(
        cmd,
        stderr=subprocess.PIPE,
        stdout=subprocess.DEVNULL,
        universal_newlines=True,
        bufsize=1,
    )

    line_queue = queue.Queue()
    reader_done = threading.Event()
    stderr_lines = []

    def stderr_reader():
        try:
            for line in proc.stderr:
                line_queue.put(line)
                stderr_lines.append(line)
        finally:
            reader_done.set()

    reader_thread = threading.Thread(target=stderr_reader, daemon=True)
    reader_thread.start()

    last_print = 0
    start_time = time.time()

    while True:
        try:
            line = line_queue.get(timeout=0.1)
        except queue.Empty:
            if proc.poll() is not None and reader_done.is_set() and line_queue.empty():
                break
            continue

        progress = parse_ffmpeg_progress(line, total_dur)
        if progress and (time.time() - last_print) > 0.5:
            elapsed = time.time() - start_time
            elapsed_fmt = format_duration(elapsed)
            eta = (total_dur - progress['time_sec']) / max(0.1, progress['speed']) if progress['speed'] > 0 else 0
            eta_fmt = format_duration(eta) if eta > 0 else '?'
            size_mb = progress['size_kb'] / 1024
            sys.stdout.write(
                f'\r  {progress["percent"]:5.1f}% | '
                f'time={format_duration(progress["time_sec"]):>8} / {format_duration(total_dur):>8} | '
                f'size={size_mb:6.1f} MB | '
                f'speed={progress["speed"]:.1f}x | '
                f'elapsed={elapsed_fmt} | ETA={eta_fmt}'
            )
            sys.stdout.flush()
            last_print = time.time()

    proc.wait()
    reader_thread.join(timeout=2)
    sys.stdout.write('\n')
    sys.stdout.flush()
    return proc.returncode, ''.join(stderr_lines)


def resample_audio(audio, src_sr, target_sr):
    """Resample float32 array src_sr → target_sr (linear interpolation, numpy)."""
    if src_sr == target_sr or len(audio) == 0:
        return audio
    try:
        import numpy as np
    except ImportError:
        return audio
    n_src = len(audio)
    n_tgt = int(n_src * target_sr / src_sr)
    if n_tgt <= 0:
        return np.zeros(0, dtype=np.float32)
    idx = np.linspace(0, n_src - 1, n_tgt)
    i0 = idx.astype(np.int32)
    i1 = np.minimum(i0 + 1, n_src - 1)
    frac = (idx - i0).astype(np.float32)
    out = audio[i0] * (1 - frac) + audio[i1] * frac
    return out.astype(np.float32)


def encode_wav(audio, sample_rate, channels, output_path):
    """Encode float32 array → WAV (16-bit PCM). audio shape: (samples,) mono or (samples,2) stereo."""
    try:
        import numpy as np
    except ImportError:
        print('❌ numpy tidak terinstall')
        return False
    audio = np.clip(audio, -1.0, 1.0)
    if channels == 2 and audio.ndim == 1:
        audio = np.stack([audio, audio], axis=1)
    pcm = (audio * 32767).astype(np.int16)
    buf = io.BytesIO()
    with wave.open(buf, 'wb') as wf:
        wf.setnchannels(channels)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm.tobytes())
    with open(output_path, 'wb') as f:
        f.write(buf.getvalue())
    return True


# ============================================================
# Markdown preprocessing → plain text untuk TTS
# ============================================================

def strip_markdown(content):
    """Convert markdown → plain text untuk TTS.
    - Strip YAML frontmatter (--- ... ---)
    - Strip heading # markers (keep text, replace · → ,)
    - Strip blockquote > markers (keep text)
    - Strip HR --- lines
    - Strip markdown link/image/bold/italic/code syntax
    - Preserve paragraph breaks (\\n\\n) sebagai pause cue
    Returns: plain text string.
    """
    # 1. Strip YAML frontmatter (--- ... ---)
    if content.lstrip().startswith('---'):
        content_l = content.lstrip()
        end = content_l.find('\n---', 3)
        if end != -1:
            content = content_l[end + 4:].lstrip()

    # 2. Strip HR lines (--- or *** or ___ alone on a line)
    content = re.sub(r'^[\-\*_]{3,}\s*$', '', content, flags=re.MULTILINE)

    # 3. Strip heading markers: # ## ### → keep text, replace · with ,
    def heading_repl(m):
        text = m.group(1).strip()
        text = text.replace('·', ',').replace('•', ',')
        return text
    content = re.sub(r'^#{1,6}\s+(.+)$', heading_repl, content, flags=re.MULTILINE)

    # 4. Strip blockquote markers
    content = re.sub(r'^>\s?', '', content, flags=re.MULTILINE)

    # 5. Strip images ![alt](url) → remove entirely
    content = re.sub(r'!\[[^\]]*\]\([^)]+\)', '', content)

    # 6. Strip markdown links [text](url) → text
    content = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', content)

    # 7. Strip bold/italic/code markers
    content = re.sub(r'\*\*([^*]+)\*\*', r'\1', content)
    content = re.sub(r'__([^_]+)__', r'\1', content)
    content = re.sub(r'(?<!\*)\*([^*]+)\*(?!\*)', r'\1', content)
    content = re.sub(r'`([^`]+)`', r'\1', content)

    # 8. Collapse 3+ newlines → 2 (paragraph break)
    content = re.sub(r'\n{3,}', '\n\n', content)

    return content.strip()


def chunk_paragraphs(text, max_chars=MAX_CHUNK_CHARS):
    """Split text jadi chunks per paragraph, merge short paragraphs sampai ~max_chars.
    Paragraph terlalu panjang → split per kalimat. Returns list of strings.
    """
    paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
    chunks = []
    current = ''
    for p in paragraphs:
        if len(p) > max_chars:
            # paragraph too long — split by sentences
            if current:
                chunks.append(current)
                current = ''
            sentences = re.split(r'(?<=[.!?。！？])\s+', p)
            sbuf = ''
            for s in sentences:
                if len(sbuf) + len(s) + 1 > max_chars and sbuf:
                    chunks.append(sbuf)
                    sbuf = s
                else:
                    sbuf = (sbuf + ' ' + s).strip() if sbuf else s
            if sbuf:
                chunks.append(sbuf)
        elif len(current) + len(p) + 2 > max_chars and current:
            chunks.append(current)
            current = p
        else:
            current = (current + '\n\n' + p).strip() if current else p
    if current:
        chunks.append(current)
    return chunks


# ============================================================
# Thumbnail aspect detection
# ============================================================

def detect_thumb_resolution(thumb_path):
    """Baca aspect ratio thumbnail → return (w, h, orientation).
    vertical (h>w*1.1) → 1080x1920, horizontal (w>h*1.1) → 1920x1080, else square 1080x1080.
    Fallback vertical kalau PIL gagal.
    """
    try:
        from PIL import Image
        im = Image.open(thumb_path)
        w, h = im.size
        im.close()
    except Exception as e:
        print(f'  ⚠ Thumbnail tidak terbaca ({e}), default vertical 1080x1920')
        return RES_VERTICAL
    if h > w * 1.1:
        return RES_VERTICAL
    elif w > h * 1.1:
        return RES_HORIZONTAL
    else:
        return RES_SQUARE


# ============================================================
# v0.4: Backsound helpers (backport mix-tui.py v3.7.6 ducking)
# ============================================================

def find_backsound_files():
    """Cari file backsound music di lokasi default (auto-detect).

    v0.4: List backsound files (extensions .m4a/.mp3/.wav/.aac/.flac) di
    search path berikut (urutan prioritas):
      1. ~/Dubbing/ (SSD — primary music library)
      2. Same dir as TUI script (os.path.dirname(__file__))
      3. Current working directory

    Returns:
      List of tuples (display_label, absolute_path) sorted by filename.
      display_label = basename (mis. 'pentatonic_dawn.m4a').
      Empty list kalau tidak ada file backsound di lokasi manapun.
    """
    candidates = []
    seen_paths = set()

    search_dirs = [
        os.path.expanduser('~/Dubbing'),
        os.path.dirname(os.path.abspath(__file__)),
        os.getcwd(),
    ]

    for d in search_dirs:
        if not d or not os.path.isdir(d):
            continue
        try:
            for f in sorted(os.listdir(d)):
                if not f or f.startswith('.'):
                    continue
                ext = os.path.splitext(f)[1].lower()
                if ext not in BACKSOUND_EXT:
                    continue
                full = os.path.join(d, f)
                if not os.path.isfile(full):
                    continue
                # Dedup by realpath (~/Dubbing/pentatonic.m4a == /Users/z/Dubbing/pentatonic.m4a)
                rp = os.path.realpath(full)
                if rp in seen_paths:
                    continue
                seen_paths.add(rp)
                candidates.append((f, full))
        except OSError:
            continue

    return candidates


def parse_srt_for_ducking(srt_path, lead_ms=DUCK_LEAD_MS, tail_ms=DUCK_TAIL_MS):
    """Parse SRT → list of (start_sec, end_sec) untuk ducking segments.

    v0.4 backport dari mix-tui.py v3.7: Setiap cue SRT (narration aktif) = window duck music.
    Lead 100ms: duck sebelum narration mulai (smooth transition, avoid click).
    Tail 100ms: duck setelah narration berakhir (let speech tail fade natural, avoid abrupt cut).

    Args:
      srt_path: path ke file .srt
      lead_ms: lead time (ms) sebelum cue start — duck lebih awal
      tail_ms: tail time (ms) setelah cue end — duck lebih lama

    Returns:
      List of (start_sec, end_sec) tuples, sorted by start.
      Empty list kalau SRT tidak ada / parse error.
    """
    if not srt_path or not os.path.isfile(srt_path):
        return []

    segments = []
    cue_pattern = re.compile(
        r'(\d{2}):(\d{2}):(\d{2})[,.](\d{3})\s*-->\s*(\d{2}):(\d{2}):(\d{2})[,.](\d{3})'
    )
    try:
        with open(srt_path, 'r', encoding='utf-8') as f:
            content = f.read()
        for match in cue_pattern.finditer(content):
            h1, m1, s1, ms1, h2, m2, s2, ms2 = match.groups()
            start_sec = int(h1) * 3600 + int(m1) * 60 + int(s1) + int(ms1) / 1000
            end_sec = int(h2) * 3600 + int(m2) * 60 + int(s2) + int(ms2) / 1000
            # Apply lead/tail — duck slightly before start, slightly after end
            duck_start = max(0, start_sec - lead_ms / 1000)
            duck_end = end_sec + tail_ms / 1000
            if duck_end > duck_start:
                segments.append((duck_start, duck_end))
    except Exception as e:
        print(f'  ⚠ Gagal parse SRT untuk ducking: {e}')
        return []
    segments.sort(key=lambda x: x[0])
    return segments


def generate_duck_envelope_wav(segments, total_dur, output_path,
                                 duck_value=0.125, normal_value=1.0,
                                 fade_ms=DEFAULT_DUCK_FADE_MS,
                                 sample_rate=ENVELOPE_SAMPLE_RATE):
    """Generate WAV envelope untuk amultiply music ducking.

    v0.4.2: Linear fade → cosine S-curve (0.5 - 0.5·cos(π·t)).
      - FIX user report "kaget di telinga" saat cue boundary (music naik-turun mendadak).
      - Linear fade punya derivative discontinuity (kink) di 4 titik (start/end ramp-in, start/end ramp-out).
        Telinga manusia sensitif ke kink ini → terdengar "swoosh/click".
      - Cosine S-curve punya zero slope (derivative=0) di kedua ujung → transisi mulus tanpa kink.
      - Default fade_ms naik 200 → 400ms (industry standard ducking music = 400-800ms smooth pumping).
      - Handle segmen pendek (< 2×fade): ramp-in & ramp-out overlap → peak triangle (no flat hold),
        peak amplitude scales down supaya micro-segments tidak pumping audible.

    v0.4 backport dari mix-tui.py v3.7.6 (modified: duck_value=0.125 bukan 0.0).
    Untuk audiobook backsound: mute total saat cue = aneh (radio silence).
    Pakai duck_value = 10^(-18/20) ≈ 0.125 (music -18 dB, masih audible whisper bg).

    Approach: amultiply filter
      - envelope = normal_value (1.0) saat GAP → music normal volume
      - envelope = duck_value (0.125) saat CUE → music -18 dB (audible whisper)
      - music × envelope = music saat gap, music × 0.125 saat cue

    Logic:
      - Default envelope = normal_value (1.0) untuk semua samples
      - Untuk setiap segment (start, end):
          - Long segment (seg_len >= 2×fade_samples): cosine ramp-in (0→1) + hold duck + cosine ramp-out (1→0)
          - Short segment (seg_len < 2×fade_samples): cosine ramp-in & ramp-out overlap → peak triangle

    Args:
      segments: list of (start_sec, end_sec) dari parse_srt_for_ducking
      total_dur: total durasi audio (detik) — narration duration
      output_path: path output WAV file
      duck_value: envelope value saat cue (0.125 = -18 dB, default v0.4)
      normal_value: envelope value saat gap (1.0 = normal, default v0.4)
      fade_ms: fade in/out duration di boundary cue (400ms default v0.4.2, was 200ms)
      sample_rate: sample rate envelope (48000 Hz, match supertonic output)

    Returns:
      Path output WAV file (caller cleanup setelah FFmpeg selesai).
      Return None kalau segments kosong atau error.
    """
    if not segments or total_dur <= 0:
        return None

    try:
        import wave
        import struct

        n_samples = int(total_dur * sample_rate) + sample_rate  # +1s buffer safety
        envelope = [normal_value] * n_samples

        fade_samples = max(1, int(fade_ms * sample_rate / 1000))

        for start, end in segments:
            start_idx = max(0, int(start * sample_rate))
            end_idx = min(n_samples, int(end * sample_rate))
            seg_len = end_idx - start_idx
            if seg_len <= 0:
                continue

            # v0.4.2: Cosine S-curve fade (was linear).
            # Cosine (0.5 - 0.5·cos(π·t)) has zero slope at both endpoints → no kink → no "kaget".
            # Linear fade has derivative discontinuity (kink) at ramp start/end → audible click/swoosh.
            #
            # Two regimes:
            # - Long segment (seg_len >= 2×fade_samples): full ramp-in (0→1) + flat body (hold duck) + ramp-out (1→0).
            #   Peak amplitude = duck_value (full duck in body).
            # - Short segment (seg_len < 2×fade_samples): ramp-in & ramp-out overlap → peak triangle.
            #   Peak amplitude scales down: peak = normal + (duck - normal) * (seg_len / (2*fade_samples)).
            #   Avoids flat-top "hold" on micro-segments AND avoids reaching full duck on a cue too short
            #   for the fade to complete (no audible pumping on rapid cues).
            mid_sample = start_idx + seg_len / 2.0  # midpoint SAMPLE INDEX (absolute, float)
            for i in range(start_idx, end_idx):
                # Relative position from segment start, 0..seg_len
                rel = i - start_idx
                if seg_len >= 2 * fade_samples:
                    # Long segment: full cosine ramps over fade_samples each side, flat body in middle.
                    if rel < fade_samples:
                        # Fade-in: t goes 0 (start) → 1 (at fade_samples)
                        t = rel / fade_samples
                    elif rel > seg_len - fade_samples:
                        # Fade-out: t goes 1 (at seg_len-fade_samples) → 0 (end)
                        t = (seg_len - rel) / fade_samples
                    else:
                        # Body: hold full duck
                        t = 1.0
                else:
                    # Short segment: ramps overlap, peak scales down with seg_len/(2*fade).
                    # t = 0 at boundaries, t = peak_factor at midpoint.
                    # peak_factor = seg_len / (2*fade_samples) < 1.0 (never reaches full duck).
                    peak_factor = seg_len / (2.0 * fade_samples)
                    if rel < seg_len / 2.0:
                        # Fade-in half: t goes 0 → peak_factor
                        t = (rel / (seg_len / 2.0)) * peak_factor
                    else:
                        # Fade-out half: t goes peak_factor → 0
                        t = ((seg_len - rel) / (seg_len / 2.0)) * peak_factor
                t = max(0.0, min(1.0, t))
                # Cosine S-curve: 0 at boundary (t=0), 1 at full duck (t=1).
                # Derivative: 0.5·π·sin(π·t) — zero at t=0 and t=1, max at t=0.5.
                cosine = 0.5 - 0.5 * math.cos(math.pi * t)
                envelope[i] = normal_value + (duck_value - normal_value) * cosine

        # Convert float (0.0-1.0) → int16 (0 to 32767) untuk amultiply
        samples_int16 = []
        for v in envelope:
            v_clamped = max(0.0, min(1.0, v))
            samples_int16.append(int(v_clamped * 32767))

        with wave.open(output_path, 'w') as w:
            w.setnchannels(1)
            w.setsampwidth(2)  # 16-bit PCM
            w.setframerate(sample_rate)
            w.writeframes(struct.pack(f'<{len(samples_int16)}h', *samples_int16))

        return output_path

    except Exception as e:
        print(f'  ⚠ Gagal generate envelope WAV: {e}')
        return None


# ============================================================
# v0.5.2: Indonesian text preprocessing — sentence split + number normalize
# Supertonic path only (edge-tts sudah OK baca angka Indonesian native).
# ============================================================

# Indonesian common abbreviations — jangan split kalimat setelah titik ini.
# Source: KBBI abbreviations + narrative text umum (audiobook sejarah/sastra).
ID_ABBREVIATIONS = (
    'dll', 'dsb', 'dst', 'tsb', 'spt', 'yg', 'krn', 'bln', 'tgl', 'thn', 'th',
    'jl', 'pt', 'cv', 'no', 'bab', 'vol', 'hal', 'jml', 'sda', 'yk', 'hr', 'ms',
    'sd', 'jkt', 'dki', 'kp', 'rt', 'rw', 'dr', 'prof', 'kh', 'h', 'st', 'sdh',
    'bs', 'bg', 'kr', 'utk', 'dgn', 'tdk', 'bgs', 'org', 'cm', 'kp', 'pp',
)


def _int_to_roman(n):
    """Convert int (1-3999) → canonical Roman numeral string. '' if out of range.
    v0.5.4: dipakai _roman_to_int untuk validate canonical (reject non-standard ID/IC/dll)."""
    if not 1 <= n <= 3999:
        return ''
    M = ['', 'M', 'MM', 'MMM']
    C = ['', 'C', 'CC', 'CCC', 'CD', 'D', 'DC', 'DCC', 'DCCC', 'CM']
    X = ['', 'X', 'XX', 'XXX', 'XL', 'L', 'LX', 'LXX', 'LXXX', 'XC']
    I = ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX']
    return M[n // 1000] + C[(n % 1000) // 100] + X[(n % 100) // 10] + I[n % 10]


def _roman_to_int(s):
    """Parse Roman numeral string → int (1-3999). None if invalid/non-canonical.

    v0.5.4: num2words tidak handle Roman input (AttributeError 'str_to_number').
    Pre-convert Roman→int sebelum num2words(int, lang='id').

    Validasi canonical: parse left-to-right (subtractive), lalu re-convert int→Roman,
    bandingkan dengan input. Reject non-standard ("ID", "IC", "VX" dll) + range 1-3999.
    Case-insensitive input (uppercase internal).
    """
    if not s:
        return None
    s = s.upper()
    if not all(c in 'MDCLXVI' for c in s):
        return None
    vals = {'M': 1000, 'D': 500, 'C': 100, 'L': 50, 'X': 10, 'V': 5, 'I': 1}
    total = 0
    prev = 0
    for c in reversed(s):
        cur = vals[c]
        if cur < prev:
            total -= cur
        else:
            total += cur
        prev = cur
    if not 1 <= total <= 3999:
        return None
    # Validate canonical: re-convert, must match input (reject ID, IC, VX, dll)
    if _int_to_roman(total) != s:
        return None
    return total


def normalize_numbers_id(text):
    """Convert angka di text → words Indonesian (bypass supertonic English convention).

    v0.5.2: Supertonic normalisasi angka internal PAKAI KONVENSI ENGLISH
    (',' = thousand, '.' = decimal). Indonesian convention BERBALIK
    ('.' = thousand, ',' = decimal). Akibatnya '50.000' (ID=lima puluh ribu)
    dibaca supertonic "fifty point zero zero zero" → "kurang aurat".
    Pre-convert ke words → supertonic baca words langsung (lang='id' tokenization).

    Pakai num2words(lang='id') — verified: 50000→"lima puluh ribu", 3.14→"tiga
    koma satu empat", ordinal "kelima", year "seribu sembilan ratus sembilan puluh".

    Pattern yg dinormalisasi (urutan PENTING — specific dulu, generic terakhir):
      0a. Romawi (keyword+Roman): Bab I, Chapter II, Volume III, Pasal IV
          → "Bab satu", "Chapter dua", "Volume tiga" (v0.5.4: num2words tidak handle
          Roman, pre-convert Roman→int→words. Keyword: bab/chapter/bagian/section/
          pasal/volume/jilid/season/musim/episode/seri/buku/book/novel/cerita/kisah/part)
      0b. Romawi heading: "I. " / "II) " di awal baris → "satu. " / "dua) "
          (outline/heading format, uppercase Roman only)
      1. Uang Rp    : Rp 50.000, Rp50.000      → "lima puluh ribu rupiah"
      2. Uang $     : $100, $50,5              → "seratus dolar", "lima puluh koma lima dolar"
      3. Persen     : 50%, 50,5%               → "lima puluh persen"
      4. Ordinal    : ke-5, ke-20              → "kelima", "kedua puluh"
      5. Tahun+an   : 1990an, 1990-an          → "seribu... an" (era)
      6. Desimal ,  : 3,14, 50,5               → "tiga koma satu empat"
      7. Ribuan .   : 50.000, 1.500.000        → "lima puluh ribu"
      8. Desimal .  : 1.5, 3.14 (English conv) → "satu koma lima"
      9. Integer    : 2026, 50                 → "dua ribu dua puluh enam"

    Pattern yg TIDAK dinormalisasi (biarkan supertonic handle):
      - Tanggal 17/8/1945 (ambigu, split → salah konteks)
      - Range 1945-2026 (bisa tahun/count)
      - Romawi tanpa keyword context (mis. "III" standalone di prose — ambigu, bisa
        nama/abbrev. Hanya Romawi setelah keyword chapter ATAU heading marker yg dinormalisasi.)
    """
    try:
        from num2words import num2words
    except ImportError:
        # num2words tidak terinstall → skip normalization (text as-is, fallback ke supertonic)
        return text

    # 0a. Romawi setelah keyword chapter/volume: Bab I / Chapter II / Volume III / Pasal IV
    #     v0.5.4: num2words tidak handle Roman input (AttributeError 'str_to_number').
    #     Pre-convert Roman→int (validate canonical) → num2words(int, lang='id').
    #     v0.5.5: Roman jadi CASE-INSENSITIVE (input user banyak lowercase "bab ii").
    #     Guard false-positive ("mix", "lid", "div") dipindah ke _roman_to_int
    #     (validasi canonical: parse + re-convert + bandingkan — "MIX"≠canonical → reject).
    _CHAP_KW = (r'bab|chapter|bagian|section|pasal|volume|jilid|season|musim|episode|'
                r'seri|buku|book|novel|cerita|kisah|part')

    def _roman_kw(m):
        kw, sep, roman = m.group(1), m.group(2), m.group(3)
        val = _roman_to_int(roman)
        if val is None:
            return m.group(0)
        try:
            return kw + sep + num2words(val, lang='id')
        except Exception:
            return m.group(0)
    # (?i:...) scoped ke SELURUH pattern (keyword + roman) supaya "Bab I", "bab i", "BAB II"
    # semua match. _roman_to_int udah case-insensitive internal.
    text = re.sub(
        r'(?i:\b(' + _CHAP_KW + r')(\s+)([ivxlcdm]{1,10}))\b',
        _roman_kw, text)

    # 0b. Romawi sebagai heading marker: "I. " / "II) " / "III: " / "IV - " / "V — " di awal baris.
    #     v0.5.5: punctuation diperluas dari [.) → [.) | colon | hyphen | en/em-dash].
    #     Roman CASE-INSENSITIVE (mirror 0a). MULTILINE (^ = line start).
    #     v0.5.5b: whitespace antara Roman dan punctuation dipreserve (sebelumnya \s* menelan
    #     space → "IV - " jadi "empat-" bukan "empat - ").
    def _roman_heading(m):
        roman, sep, punct = m.group(1), m.group(2), m.group(3)
        val = _roman_to_int(roman)
        if val is None:
            return m.group(0)
        try:
            return num2words(val, lang='id') + sep + punct
        except Exception:
            return m.group(0)
    text = re.sub(
        r'(?i:^([ivxlcdm]{1,10}))(\s*)([.)\-–—:])',
        _roman_heading, text, flags=re.MULTILINE)

    # 0d. Ordinal Romawi: ke-IV / ke-XII / ke-II / ke-iv (v0.5.5c NEW)
    #     v0.5.4 bocor total (supertonic baca "ke iv"). v0.5.5 tanpa 0d jadi "ke-empat"
    #     (double prefix "ke-" + num2words ordinal "keempat"). 0d: convert ke- + Roman →
    #     num2words(int, to='ordinal') YANG SUDAH include prefix "ke" → "keempat" (benar).
    #     Roman case-insensitive (mirror 0a). num2words ordinal ID: 4→"keempat", 5→"kelima".
    #     URUTAN: 0d HARUS sebelum 0c. Kalau 0c duluan, "IV" di "ke-IV" jadi "empat" dulu
    #     → 0d tidak match lagi → output "ke-empat" (double prefix bug).
    def _roman_ord(m):
        roman = m.group(1)
        val = _roman_to_int(roman)
        if val is None:
            return m.group(0)
        try:
            return num2words(val, lang='id', to='ordinal')
        except Exception:
            return m.group(0)
    # (?i:...) scoped ke seluruh "ke-" + Roman supaya "ke-IV", "ke-iv", "KE-IV" semua match.
    text = re.sub(
        r'(?i:ke-([ivxlcdm]{1,10}))\b',
        _roman_ord, text)

    # 0c. Romawi STANDALONE di tengah prose: "Paus Yohanes Paulus II wafat 2005."
    #     v0.5.5 NEW: sebelumnya bocor (hanya 0a keyword + 0b heading yg di-cover).
    #     v0.5.5b: HANYA uppercase Roman 2+ karakter. Alasan guard:
    #       - Lowercase/mixed-case ("mix", "Div", "lid") walau valid canonical Roman (MIX=1009,
    #         DIV=504, LID=... bukan canonical tapi "lid" lowercase) = kemungkinan besar kata
    #         biasa, BUKAN angka. Reject.
    #       - Single char ("I", "V", "X", "L", "C", "D", "M") = ambigu (I=pronoun, V=versus,
    #         X=Twitter, L=size, C=copyright, D=grade, M=size). Reject di 0c; "Bab I" dihandle 0a.
    #     Trade-off: lowercase standalone tanpa keyword ("abad ii masehi") tidak dinormalisasi
    #     (tapi "abad II" uppercase jalan). Acceptable — input formal pakai uppercase Roman.
    #     v0.5.5c: "ke-IV" sudah dihandle 0d (jalan sebelum 0c), sisanya "IV" standalone aman.
    def _roman_standalone(m):
        pre = m.group(1)   # char sebelum Roman, '' jika di awal string/baris
        roman = m.group(2) # sudah uppercase (regex [IVXLCDM]{2,} — no IGNORECASE)
        val = _roman_to_int(roman)
        if val is None:
            return m.group(0)
        try:
            return m.group(1) + num2words(val, lang='id')
        except Exception:
            return m.group(0)
    # (^|\W) capture char sebelum. [IVXLCDM]{2,} = UPPERCASE Roman 2+ char.
    # Lookahead \W|$ = akhir token. NO IGNORECASE — lowercase/mixed ditolak di level regex.
    text = re.sub(
        r'(^|\W)([IVXLCDM]{2,10})(?=\W|$)',
        _roman_standalone, text)




    # 1. Uang Rp: Rp 50.000 / Rp50.000 / Rp.50.000
    def _rp(m):
        amt = m.group(1).replace('.', '')
        try:
            return num2words(int(amt), lang='id') + ' rupiah'
        except Exception:
            return m.group(0)
    text = re.sub(r'[Rr][Pp]\.?\s*(\d{1,3}(?:\.\d{3})+|\d+)', _rp, text)

    # 2. Uang $: $100 / $50,5 / $1.500
    def _usd(m):
        amt = m.group(1)
        if ',' in amt:
            w, d = amt.split(',', 1)
            w = w.replace('.', '')
            try:
                return num2words(float(f'{w}.{d}'), lang='id') + ' dolar'
            except Exception:
                return m.group(0)
        amt_c = amt.replace('.', '')
        try:
            return num2words(int(amt_c), lang='id') + ' dolar'
        except Exception:
            return m.group(0)
    text = re.sub(r'\$(\d{1,3}(?:[.,]\d{3})+(?:,\d+)?|\d+(?:,\d+)?)', _usd, text)

    # 3. Persen: 50% / 50,5%
    def _pct(m):
        s = m.group(1)
        if ',' in s:
            w, d = s.split(',', 1)
            try:
                return num2words(float(f'{w}.{d}'), lang='id') + ' persen'
            except Exception:
                return m.group(0)
        try:
            return num2words(int(s), lang='id') + ' persen'
        except Exception:
            return m.group(0)
    text = re.sub(r'(\d+(?:,\d+)?)\s*%', _pct, text)

    # 4. Ordinal: ke-1 / ke-5 / ke-20 (case insensitive)
    #    num2words ordinal ID sudah include prefix "ke" (5→"kelima", 20→"kedua puluh")
    #    Jadi jangan prepend "ke" lagi (bug awal: "ke"+"kelima"="kekelima")
    def _ord(m):
        try:
            return num2words(int(m.group(1)), lang='id', to='ordinal')
        except Exception:
            return m.group(0)
    text = re.sub(r'ke-(\d+)', _ord, text, flags=re.IGNORECASE)

    # 5. Tahun + sufiks era: 1990an / 1990-an / 1990'an
    def _year_an(m):
        try:
            return num2words(int(m.group(1)), lang='id', to='year') + ' an'
        except Exception:
            return m.group(0)
    text = re.sub(r'(\d{4})(?:-?an|\'an)', _year_an, text)

    # 6. Desimal Indonesian (comma): 3,14 / 50,5  (tapi BUKAN persen — sudah dihandle step 3)
    def _dec_c(m):
        try:
            return num2words(float(f'{m.group(1)}.{m.group(2)}'), lang='id')
        except Exception:
            return m.group(0)
    text = re.sub(r'(\d+),(\d+)(?!\s*%)', _dec_c, text)

    # 7. Ribuan Indonesian (dot separator): 50.000 / 1.500.000
    def _thou(m):
        try:
            return num2words(int(m.group(0).replace('.', '')), lang='id')
        except Exception:
            return m.group(0)
    text = re.sub(r'\d{1,3}(?:\.\d{3})+', _thou, text)

    # 8. Desimal English (dot, sisa yg bukan ribuan): 1.5 / 3.14
    def _dec_d(m):
        try:
            return num2words(float(m.group(0)), lang='id')
        except Exception:
            return m.group(0)
    text = re.sub(r'\d+\.\d+', _dec_d, text)

    # 9. Integer murni (sisa standalone): 2026 / 50 / 1945
    def _int(m):
        try:
            return num2words(int(m.group(0)), lang='id')
        except Exception:
            return m.group(0)
    text = re.sub(r'\b\d+\b', _int, text)

    return text


def split_sentences_id(text):
    """Split text per kalimat Indonesian. Protect abbreviations + angka + URL.

    Algoritma:
    1. Protect patterns yg mengandung titik TAPI bukan akhir kalimat:
       - Abbreviasi (dll. dsb. No. Th.) → titik diganti sentinel
       - Angka dengan titik/koma (50.000, 3,14, 3.14) → protect
       - URL/email → protect
       - Inisial (J.K. A.B.) → protect
    2. Split pada [.!?]+ diikuti whitespace
    3. Restore sentinel → titik
    4. Filter empty, strip

    Returns: list of sentence strings.
    Edge case: abbreviasi di akhir kalimat ("...dll. Dia pergi.") — sentinel protect
    titik abbreviation, jadi TIDAK split di sana. Hasil: 1 chunk berisi 2 kalimat.
    Acceptable (lebih baik dari 1500-char paragraph, dan TTS baca sebagai 1 napas).
    """
    sentinels = []

    # Normalize whitespace: newline → space, collapse multiple spaces
    # (text dari strip_markdown bisa ada \n di tengah kalimat → jangan biarkan
    # break sentence mid-way)
    text = re.sub(r'\s+', ' ', text).strip()

    def _protect(m):
        sentinels.append(m.group(0))
        return f'\x00{len(sentinels) - 1}\x00'

    # Protect abbreviasi: "dll." "No." "Th." dst (word boundary + abbrev + dot)
    text = re.sub(r'\b(?:' + '|'.join(ID_ABBREVIATIONS) + r')\.',
                  _protect, text, flags=re.IGNORECASE)

    # Protect angka dengan titik/koma (ribuan/desimal): 50.000, 3,14, 1.5
    text = re.sub(r'\d{1,3}(?:[.,]\d{3})+', _protect, text)   # ribuan
    text = re.sub(r'\d+[.,]\d+', _protect, text)               # desimal

    # Protect URL + email
    text = re.sub(r'https?://\S+', _protect, text)
    text = re.sub(r'www\.\S+', _protect, text)
    text = re.sub(r'\S+@\S+\.\S+', _protect, text)

    # Protect inisial berurutan: J.K. / A.B.C.
    text = re.sub(r'(?:[A-Z]\.){2,}', _protect, text)

    # Protect ordinal ke-N (titik/koma di dalam angka sudah protected, tapi "ke-" intact)

    # Split pada [.!?]+ diikuti whitespace (akhir kalimat)
    parts = re.split(r'(?<=[.!?])\s+', text)

    # Restore sentinels
    def _restore(m):
        return sentinels[int(m.group(1))]
    sentences = []
    for p in parts:
        p = re.sub(r'\x00(\d+)\x00', _restore, p).strip()
        if p:
            sentences.append(p)
    return sentences


def chunk_sentences(text, max_chars=MAX_SENTENCE_CHARS):
    """Split text per kalimat, merge kalimat pendek sampai ~max_chars.

    v0.5.2 supertonic path: ganti chunk_paragraphs (1500 char) → chunk_sentences
    (300 char ≈ 1-3 kalimat). Supertonic fokus 1-3 kalimat per call → prosody
    lebih natural + crossfade 150ms antar chunk = natural pause antar kalimat.

    Returns: list of chunk strings (tiap chunk = 1-3 kalimat, ≤ max_chars).
    """
    sentences = split_sentences_id(text)
    if not sentences:
        return []
    chunks = []
    current = ''
    for s in sentences:
        # Kalimat sangat panjang (> max_chars) → tetap 1 chunk (tidak split mid-sentence)
        if len(current) + len(s) + 1 > max_chars and current:
            chunks.append(current)
            current = s
        else:
            current = (current + ' ' + s).strip() if current else s
    if current:
        chunks.append(current)
    return chunks


# ============================================================
# Supertonic WAV generation (Narration mode)
# ============================================================

def generate_wav_supertonic(text, voice, out_wav, lang='id'):
    """Generate WAV via supertonic Narration mode (v0.5.2: sentence split + number normalize).

    v0.5.2 pipeline:
    1. normalize_numbers_id(text) — convert angka → words Indonesian
       (bypass supertonic English convention: 50.000 → "lima puluh ribu")
    2. chunk_sentences(text_normalized) — split per kalimat, merge pendek sampai ~300 char
       (vs v0.5.1 chunk_paragraphs 1500 char → prosody lebih natural per kalimat)
    3. synthesize per chunk → concat w/ crossfade 150ms (natural pause antar kalimat)
    4. resample 44100→48kHz stereo → encode WAV

    Edge-tts path TIDAK pakai ini (edge sudah OK baca angka Indonesian native).

    Returns: (duration_sec, True) or (0, False) on failure.
    """
    try:
        from supertonic import TTS as SupertonicTTS
        import numpy as np
    except ImportError as e:
        print(f'  ❌ supertonic/numpy tidak terinstall: {e}')
        print('     Install: pip install supertonic numpy')
        return (0, False)

    # v0.5.2: normalize angka → words Indonesian (bypass supertonic English convention)
    text_norm = normalize_numbers_id(text)
    if text_norm != text:
        print(f'  v0.5.2: angka dinormalisasi → words Indonesian (num2words lang=id)')
    # v0.5.2: split per kalimat (vs v0.5.1 per paragraph 1500 char)
    chunks = chunk_sentences(text_norm, max_chars=MAX_SENTENCE_CHARS)
    if not chunks:
        print('  ❌ Text kosong setelah strip markdown / sentence split')
        return (0, False)
    print(f'  v0.5.2: {len(chunks)} chunk kalimat (max {MAX_SENTENCE_CHARS} char, crossfade {SENTENCE_CROSSFADE_MS}ms)')

    print(f'  Load supertonic model (first run download ~400MB, cached)...')
    try:
        tts = SupertonicTTS(auto_download=True)
        style = tts.get_voice_style(voice)
    except Exception as e:
        print(f'  ❌ supertonic load gagal: {e}')
        return (0, False)

    all_audio = []  # list of float32 mono arrays at SUPERTONIC_NATIVE_SR
    total_dur = 0.0
    for i, chunk in enumerate(chunks):
        try:
            # Mirror supertonic-tts-tui proven signature: verbose=False, NO silence_duration
            wav, dur = tts.synthesize(
                text=chunk, voice_style=style, total_steps=DEFAULT_STEPS,
                speed=DEFAULT_SPEED, lang=lang, verbose=False)
            # wav = np.ndarray mono float32 at SUPERTONIC_NATIVE_SR. dur = np.ndarray (BUKAN float).
            if wav is None or len(wav) == 0:
                continue
            audio_arr = wav
            if isinstance(audio_arr, list):
                audio_arr = np.array(audio_arr, dtype=np.float32)
            # Squeeze dims → mono 1D (mirror generate_cue_audio)
            if audio_arr.ndim > 1:
                audio_arr = audio_arr.squeeze()
                if audio_arr.ndim > 1:
                    audio_arr = audio_arr[0] if isinstance(audio_arr[0], np.ndarray) else audio_arr
            audio_arr = audio_arr.astype(np.float32)
            all_audio.append(audio_arr)
            # dur is np.ndarray → squeeze to scalar then float (avoid "only 0-dim" error)
            dur_f = float(np.squeeze(dur)) if hasattr(dur, 'shape') else float(dur)
            total_dur += dur_f
            print(f'  [{i + 1}/{len(chunks)}] {dur_f:.1f}s')
        except Exception as e:
            print(f'  ⚠ Chunk {i + 1} gagal: {e}')
            continue

    if not all_audio:
        return (0, False)

    # concat with crossfade (SENTENCE_CROSSFADE_MS — natural pause antar kalimat, v0.5.2)
    crossfade_samples = int(SUPERTONIC_NATIVE_SR * SENTENCE_CROSSFADE_MS / 1000)
    final = all_audio[0]
    for nxt in all_audio[1:]:
        if len(final) >= crossfade_samples and len(nxt) >= crossfade_samples:
            fade_out = np.linspace(1, 0, crossfade_samples, dtype=np.float32)
            fade_in = np.linspace(0, 1, crossfade_samples, dtype=np.float32)
            tail = final[-crossfade_samples:] * fade_out
            head = nxt[:crossfade_samples] * fade_in
            final = np.concatenate([final[:-crossfade_samples], tail + head, nxt[crossfade_samples:]])
        else:
            final = np.concatenate([final, nxt])

    # resample native → 48kHz
    if SUPERTONIC_NATIVE_SR != NARR_SAMPLE_RATE:
        final = resample_audio(final, SUPERTONIC_NATIVE_SR, NARR_SAMPLE_RATE)

    # encode WAV 48kHz stereo 16-bit
    ok = encode_wav(final, NARR_SAMPLE_RATE, NARR_CHANNELS, out_wav)
    if not ok:
        return (0, False)
    return (len(final) / NARR_SAMPLE_RATE, True)


# ============================================================
# v0.5.0: Edge TTS WAV generation (adopt dari edge-tts-tui v7.6)
# ============================================================

def normalize_tts_text(text):
    """Normalize text supaya Edge TTS bisa baca reliable.

    Port dari edge-tts-tui v7.6 + enhancement v0.5.0:
    - Strip aksen Jawa (é/è/ê → e) — Edge TTS gak kenal aksen Jawa.
    - Hapus tag italic/bold/underline (SRT styling).
    - v0.5.0 enhancement: normalize karakter yang sering bikin Edge TTS
      reject dengan "No audio was received" error:
      * Smart quotes (' ' " ") → straight quotes (' ')
      * Em-dash (—) dan en-dash (–) → hyphen biasa (-)
      * Non-breaking space (\xa0) → space biasa
      * Zero-width chars (\u200b \u200c \u200d \ufeff) → hapus
      * Ellipsis (…) → tiga titik (...)
      * Multiple spaces → single space

    Tanpa normalize ini, chunk dengan karakter di atas sering kena
    "No audio was received. Please verify that your parameters are correct."
    """
    # Strip aksen Jawa
    text = (text.replace('é', 'e').replace('è', 'e').replace('ê', 'e')
                .replace('É', 'E').replace('È', 'E').replace('Ê', 'E'))
    # Hapus tag styling
    text = (text.replace('<i>', '').replace('</i>', '')
                .replace('<b>', '').replace('</b>', '')
                .replace('<u>', '').replace('</u>', ''))
    # v0.5.0: Normalize karakter bermasalah (penyebab umum "No audio was received")
    text = (text.replace('\u2018', "'").replace('\u2019', "'")    # smart single quotes
                .replace('\u201c', '"').replace('\u201d', '"')     # smart double quotes
                .replace('\u2013', '-').replace('\u2014', '-')     # en-dash, em-dash
                .replace('\u00a0', ' ')                            # non-breaking space
                .replace('\u2026', '...')                          # ellipsis
                .replace('\u200b', '').replace('\u200c', '')       # zero-width space, joiner
                .replace('\u200d', '').replace('\ufeff', ''))      # zero-width joiner, BOM
    # Collapse multiple spaces/newlines
    text = re.sub(r'[ \t]+', ' ', text)
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()


def decode_mp3_to_pcm(mp3_path, target_sr=EDGE_NATIVE_SR):
    """Decode MP3 → mono PCM float32 di target sample rate via ffmpeg.

    Port dari edge-tts-tui v7.6. Edge TTS output MP3 → perlu decode ke PCM
    sebelum trim/normalize/crossfade. ffmpeg dipakai karena sudah ada di
    dependency existing (find_ffmpeg).

    Returns: numpy float32 array mono, atau list float kalau numpy unavailable.
    """
    try:
        import numpy as np
        has_np = True
    except ImportError:
        has_np = False

    ffmpeg = find_ffmpeg()
    if not ffmpeg:
        raise RuntimeError('ffmpeg tidak terinstall. Install: brew install ffmpeg')

    cmd = [
        ffmpeg, '-v', 'error', '-i', mp3_path,
        '-ac', '1', '-ar', str(target_sr),
        '-f', 's16le', '-acodec', 'pcm_s16le', '-',
    ]
    result = subprocess.run(cmd, capture_output=True)
    if result.returncode != 0:
        raise RuntimeError(f'ffmpeg decode gagal: {result.stderr.decode(errors="replace")[-300:]}')

    if has_np:
        audio = np.frombuffer(result.stdout, dtype=np.int16).astype(np.float32) / 32768.0
        return audio
    else:
        n = len(result.stdout) // 2
        samples = struct.unpack(f'<{n}h', result.stdout[:n * 2])
        return [s / 32768.0 for s in samples]


def trim_silence_asymmetric(audio, sr, padding_ms=TRIM_PADDING_MS):
    """Asymmetric trim silence head/tail.

    Port dari edge-tts-tui v7.6. Head trim lebih aggressive (-30 dB),
    tail trim sama (-30 dB). Tambah 30ms padding di kedua ujung supaya
    tidak ada klik di boundary.

    Returns: trimmed audio (numpy array atau list, same type as input).
    """
    try:
        import numpy as np
        has_np = True
    except ImportError:
        has_np = False

    if len(audio) == 0:
        return audio

    head_thresh = db_to_amplitude(TRIM_HEAD_DB)
    tail_thresh = db_to_amplitude(TRIM_TAIL_DB)

    if has_np:
        abs_audio = np.abs(audio)
        # Head: first sample > head_thresh
        head_idx = 0
        for i in range(len(abs_audio)):
            if abs_audio[i] > head_thresh:
                head_idx = i
                break
        # Tail: from end, first sample > tail_thresh
        tail_idx = len(audio)
        for i in range(len(abs_audio) - 1, -1, -1):
            if abs_audio[i] > tail_thresh:
                tail_idx = i + 1
                break
        pad_samples = int(sr * padding_ms / 1000)
        head_idx = max(0, head_idx - pad_samples)
        tail_idx = min(len(audio), tail_idx + pad_samples)
        if tail_idx <= head_idx:
            return audio[:0]
        return audio[head_idx:tail_idx].copy()
    else:
        abs_audio = [abs(x) for x in audio]
        head_idx = 0
        for i, v in enumerate(abs_audio):
            if v > head_thresh:
                head_idx = i
                break
        tail_idx = len(audio)
        for i in range(len(abs_audio) - 1, -1, -1):
            if abs_audio[i] > tail_thresh:
                tail_idx = i + 1
                break
        pad_samples = int(sr * padding_ms / 1000)
        head_idx = max(0, head_idx - pad_samples)
        tail_idx = min(len(audio), tail_idx + pad_samples)
        if tail_idx <= head_idx:
            return audio[:0]
        return audio[head_idx:tail_idx]


def peak_normalize(audio, target_db=NORMALIZE_DBFS, noise_floor_db=NOISE_FLOOR_DB):
    """Peak normalize ke target dBFS, skip kalau di bawah noise floor.

    Port dari edge-tts-tui v7.6. Setiap chunk audio di-normalize ke -2 dBFS
    supaya volume konsisten antar chunk (Edge TTS kadang output volume beda).
    Skip kalau peak < -50 dB (noise/silent) supaya gak boost noise.
    """
    try:
        import numpy as np
        has_np = True
    except ImportError:
        has_np = False

    if len(audio) == 0:
        return audio

    if has_np:
        peak = float(np.max(np.abs(audio)))
        if peak <= 0:
            return audio
        peak_db = 20 * math.log10(peak)
        if peak_db < noise_floor_db:
            return audio
        target_linear = db_to_amplitude(target_db)
        gain = target_linear / peak
        return (audio * gain).astype(np.float32)
    else:
        peak = max(abs(x) for x in audio) if audio else 0
        if peak <= 0:
            return audio
        peak_db = 20 * math.log10(peak)
        if peak_db < noise_floor_db:
            return audio
        target_linear = db_to_amplitude(target_db)
        gain = target_linear / peak
        return [x * gain for x in audio]


def format_edge_rate(ratio):
    """Convert ratio (1.5 = 150%) → Edge TTS rate string ('+50%').

    Port dari edge-tts-tui v7.6 dengan enhancement: round() instead of int()
    untuk hindari floating-point precision bug. Edge TTS rate format: '+N%' atau '-N%'.

    Bug di edge-tts-tui v7.6 (int()): int((0.9 - 1.0) * 100) = int(-9.999...) = -9
    (truncation toward zero), padahal user expect -10%.
    Fix v0.5.0: round() → round(-9.999...) = -10 (benar).
    """
    percent = round((ratio - 1.0) * 100)
    return f'+{percent}%' if percent >= 0 else f'{percent}%'


def chunk_sentences(text, max_chars=EDGE_CHUNK_CHARS):
    """Split text jadi chunk kecil per kalimat untuk Edge TTS safe request.

    v0.5.0 NEW helper. Dipakai untuk auto-split retry kalau chunk gagal
    dengan "No audio was received". Strategi:
    1. Split per kalimat (titik/tanda seru/tanda tanya + spasi).
    2. Merge kalimat sampai mendekati max_chars.
    3. Kalau satu kalimat > max_chars → split per kata (hard cut).

    Args:
      text: plain text (sudah di-normalize via normalize_tts_text)
      max_chars: batas maksimal char per chunk (default 600, safe Edge TTS)

    Returns:
      List of chunk strings, masing-masing ≤ max_chars (atau sedikit lebih
      kalau ada satu kata panjang).
    """
    if not text:
        return []
    # Split per kalimat (support . ! ? di akhir kalimat, baik ASCII maupun CJK 。！？)
    sentences = re.split(r'(?<=[.!?。！？])\s+', text)
    chunks = []
    buf = ''
    for s in sentences:
        s = s.strip()
        if not s:
            continue
        # Kalau satu kalimat > max_chars → split per kata (hard cut)
        if len(s) > max_chars:
            if buf:
                chunks.append(buf)
                buf = ''
            words = s.split()
            wbuf = ''
            for w in words:
                if len(wbuf) + len(w) + 1 > max_chars and wbuf:
                    chunks.append(wbuf)
                    wbuf = w
                else:
                    wbuf = (wbuf + ' ' + w).strip() if wbuf else w
            if wbuf:
                buf = wbuf
            continue
        # Merge kalimat sampai mendekati max_chars
        if len(buf) + len(s) + 1 > max_chars and buf:
            chunks.append(buf)
            buf = s
        else:
            buf = (buf + ' ' + s).strip() if buf else s
    if buf:
        chunks.append(buf)
    return chunks


def generate_cue_edge_tts(text, voice, rate, pitch, output_mp3, cue_idx=0):
    """Generate 1 cue via edge_tts Python → MP3 file. Return True/False/sentinel.

    Port dari edge-tts-tui v7.6 generate_cue_tts + v0.5.0 enhancement.

    Returns:
      - True  : MP3 berhasil dibuat (file exists + size > 0).
      - False : gagal permanen (network down, voice invalid, dll).
      - 'no_audio' : gagal dengan error "No audio was received" — caller bisa
                     retry dengan split text jadi kalimat lebih kecil.
        v0.5.0: klasifikasi error ini supaya caller (generate_wav_edge_tts)
        bisa auto-split retry, bukan langsung skip chunk.

    Retry logic untuk 429 rate limit: 30s → 60s → 120s → return False.
    Untuk "No audio was received": TIDAK di-retry di sini (akan sama saja),
    langsung return 'no_audio' supaya caller split + retry.
    """
    import asyncio
    import edge_tts

    last_error = None
    # 1 initial + 3 retries (RATE_LIMIT_BACKOFF = [30, 60, 120])
    for attempt in range(len(RATE_LIMIT_BACKOFF) + 1):
        try:
            communicate = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
            async def _save():
                await communicate.save(output_mp3)
            asyncio.run(_save())
            if os.path.isfile(output_mp3) and os.path.getsize(output_mp3) > 0:
                return True
            # File kosong/gagal tapi no exception → treat as "no_audio" sentinel
            # (Microsoft return empty stream tanpa error message)
            return 'no_audio'
        except Exception as e:
            last_error = e
            err_str = str(e).lower()
            # v0.5.0: Detect "No audio was received" — kasus umum text terlalu
            # panjang ATAU ada karakter yang Edge TTS reject.
            # Return sentinel supaya caller bisa auto-split retry.
            if 'no audio was received' in err_str or 'no audio' in err_str:
                return 'no_audio'
            # Detect rate limit (429) — Edge TTS Python pakai berbagai pesan
            is_rate_limit = (
                '429' in err_str or
                'rate limit' in err_str or
                'too many requests' in err_str or
                'throttle' in err_str
            )
            if not is_rate_limit:
                # Bukan rate limit, bukan no_audio → gagal permanen
                print(f'  ⚠ Edge TTS gagal chunk {cue_idx}: {e}')
                return False
            # Rate limit → retry dengan backoff
            if attempt < len(RATE_LIMIT_BACKOFF):
                wait_s = RATE_LIMIT_BACKOFF[attempt]
                print(f'  ⏸ Chunk {cue_idx} kena rate limit (429). Tunggu {wait_s}s, '
                      f'retry {attempt + 1}/{len(RATE_LIMIT_BACKOFF)}...')
                time.sleep(wait_s)
                continue
            else:
                print(f'  ⚠ Edge TTS gagal chunk {cue_idx} setelah {len(RATE_LIMIT_BACKOFF)} '
                      f'retry: {last_error}')
                return False

    print(f'  ⚠ Edge TTS gagal chunk {cue_idx}: {last_error}')
    return False


def generate_wav_edge_tts(text, voice, out_wav, lang='id',
                          rate=DEFAULT_EDGE_RATE, pitch=DEFAULT_EDGE_PITCH,
                          cache_dir=None):
    """Generate WAV via Edge TTS Narration mode (v0.5.0 NEW).

    Mirror flow generate_wav_supertonic supaya drop-in compatible:
    1. chunk_sentences (v0.5.0 NEW, ≤EDGE_CHUNK_CHARS=600 chars per chunk —
       lebih kecil dari supertonic 1500 chars karena Edge TTS sering reject
       text > ~800 chars dengan "No audio was received")
    2. normalize_tts_text per chunk (strip aksen Jawa + smart quotes +
       em-dash + zero-width chars + multiple spaces)
    3. Per chunk: cek cache MP3 (MD5 hash text+voice+pitch) → kalau miss,
       generate_cue_edge_tts dengan 429 retry backoff
    4. v0.5.0 AUTO-SPLIT RETRY: kalau generate_cue_edge_tts return 'no_audio',
       split chunk jadi kalimat lebih kecil (chunk_sentences recursive),
       generate per sub-chunk, concat hasil. Hindari skip chunk mentah-mentah.
    5. decode_mp3_to_pcm → trim_silence_asymmetric → peak_normalize (-2 dBFS)
    6. Crossfade antar chunk (CROSSFADE_MS=50, mirror supertonic flow)
    7. Resample 24kHz → 48kHz (pakai resample_audio existing)
    8. Upmix mono → stereo (encode_wav existing dengan NARR_CHANNELS=2)
    9. Encode WAV 48kHz stereo 16-bit (match supertonic output format)

    Cache file: {cache_dir}/{stem}-chunk-{NNN}-{hash}.mp3
    Default cache_dir = {out_wav_dir}/.edge-cache/ (persistent untuk resume).
    Kalau Ctrl+C mid-process → chunk yg sudah ada MP3-nya skip di run berikutnya.

    Args:
      text: plain text (sudah di-strip markdown oleh caller)
      voice: Edge TTS voice ID (mis. 'id-ID-ArdiNeural')
      out_wav: path output WAV file (akan di-create/overwrite)
      lang: bahasa (default 'id' — Edge TTS gak pakai lang param, hanya untuk compat)
      rate: rate string ('+0%', '-10%', '+10%')
      pitch: pitch string ('+0Hz', '-10Hz', etc)
      cache_dir: directory untuk cache MP3. None = default {out_wav_dir}/.edge-cache/

    Returns:
      (duration_sec, True, fail_count, total_chunks) on success with possible partial failures.
      (0, False, fail_count, total_chunks) on failure (no audio produced or all chunks failed).
      v0.5.0: 4-tuple supaya caller (process_bab) bisa prompt user kalau fail_count > 0 —
      hindari auto-lanjut ke SRT gen + render dengan WAV yg ada gap audio.
    """
    try:
        import numpy as np
        has_np = True
    except ImportError:
        has_np = False
        print('  ❌ numpy tidak terinstall (Edge TTS butuh numpy untuk audio processing)')
        print('     Install: pip install numpy')
        return (0, False, 0, 0)

    try:
        import edge_tts  # noqa: F401 — cek edge_tts available
    except ImportError:
        print('  ❌ edge-tts tidak terinstall')
        print('     Install: pip install edge-tts')
        return (0, False, 0, 0)

    # v0.5.0: Pakai chunk_sentences (≤600 chars) bukan chunk_paragraphs (1500).
    # Edge TTS sering reject text > ~800 chars. 600 chars safe + granular cache.
    chunks = chunk_sentences(text, max_chars=EDGE_CHUNK_CHARS)
    if not chunks:
        print('  ❌ Text kosong setelah strip markdown')
        return (0, False, 0, 0)

    # Setup cache dir (persistent untuk resume support)
    if cache_dir is None:
        wav_dir = os.path.dirname(out_wav) or '.'
        wav_stem = os.path.splitext(os.path.basename(out_wav))[0]
        cache_dir = os.path.join(wav_dir, '.edge-cache', wav_stem)
    os.makedirs(cache_dir, exist_ok=True)

    print(f'  Edge TTS engine: voice={voice}, rate={rate}, pitch={pitch}')
    print(f'  Cache dir: {cache_dir}')
    print(f'  Chunks: {len(chunks)} (≤{EDGE_CHUNK_CHARS} chars each — safe Edge TTS limit)')

    all_audio = []  # list of float32 mono arrays at EDGE_NATIVE_SR (24kHz)
    total_dur = 0.0
    success_count = 0
    fail_count = 0

    for i, chunk in enumerate(chunks):
        cue_idx = i + 1
        # Normalize text: strip aksen Jawa + smart quotes + em-dash + zero-width
        norm_text = normalize_tts_text(chunk)
        if not norm_text:
            print(f'  [{cue_idx}/{len(chunks)}] skip (kosong setelah normalize)')
            continue

        # Cache key: MD5(text + voice + pitch) — kalau text/voice/pitch sama, reuse MP3
        cache_key = hashlib.md5(
            f'{norm_text}|{voice}|{pitch}'.encode('utf-8')
        ).hexdigest()[:12]
        cache_mp3 = os.path.join(cache_dir, f'chunk-{cue_idx:04d}-{cache_key}.mp3')

        # Cek cache: kalau MP3 ada + valid size → skip generate (resume support)
        cache_hit = os.path.isfile(cache_mp3) and os.path.getsize(cache_mp3) > 0

        if not cache_hit:
            # Generate via Edge TTS (dengan 429 retry backoff)
            result = generate_cue_edge_tts(norm_text, voice, rate, pitch, cache_mp3, cue_idx=cue_idx)
            if result == 'no_audio':
                # v0.5.0 AUTO-SPLIT RETRY: chunk kena "No audio was received".
                # Biasanya text masih terlalu panjang atau ada karakter reject.
                # Split jadi kalimat lebih kecil, generate per sub-chunk, concat.
                print(f'  [{cue_idx}/{len(chunks)}] ⚠ no_audio — auto-split retry (sentence-level)...')
                sub_chunks = chunk_sentences(norm_text, max_chars=EDGE_CHUNK_CHARS // 2)
                if len(sub_chunks) <= 1:
                    # v0.5.0 FIX: sub_chunks <= 1 artinya chunk asli sudah satu kalimat pendek
                    # (≤300 chars) → chunk_sentences(max_chars=300) gak bisa split lebih lanjut.
                    # TAPI chunk bisa di-split lagi via chunk_sentences(max_chars=100) — kalimat
                    # 300 chars biasanya terdiri dari 2-3 kalimat pendek. Coba third-level dulu
                    # sebelum skip chunk mentah-mentah (mirror edge-tts-tui v7.7 behavior).
                    print(f'  [{cue_idx}/{len(chunks)}] ⚠ sub-chunk single — third-level split ke kalimat individual (≤100 chars)...')
                    micro_chunks = chunk_sentences(norm_text, max_chars=100)
                    if len(micro_chunks) <= 1:
                        # Benar-benar satu kalimat pendek (<100 chars) yg Edge TTS reject → skip
                        fail_count += 1
                        preview = norm_text[:80].replace('\n', ' ')
                        print(f'  [{cue_idx}/{len(chunks)}] ❌ tetap gagal setelah 3 level split — skip chunk')
                        print(f'    Preview text bermasalah: {preview}')
                        continue
                    # Hapus cache MP3 lama (kosong/corrupt)
                    if os.path.isfile(cache_mp3):
                        try:
                            os.remove(cache_mp3)
                        except OSError:
                            pass
                    # Generate per micro-chunk (kalimat individual)
                    micro_audios = []
                    micro_ok = 0
                    micro_fail = 0
                    for k, micro in enumerate(micro_chunks, 1):
                        micro_key = hashlib.md5(
                            f'{micro}|{voice}|{pitch}'.encode('utf-8')
                        ).hexdigest()[:12]
                        micro_mp3 = os.path.join(cache_dir,
                            f'chunk-{cue_idx:04d}-mic{k:02d}-{micro_key}.mp3')
                        if not (os.path.isfile(micro_mp3) and os.path.getsize(micro_mp3) > 0):
                            micro_result = generate_cue_edge_tts(micro, voice, rate, pitch, micro_mp3, cue_idx=cue_idx)
                            if micro_result is not True:
                                micro_fail += 1
                                preview = micro[:60].replace('\n', ' ')
                                print(f'    mic [{k}/{len(micro_chunks)}] ❌ skip — {preview}')
                                continue
                        try:
                            micro_pcm = decode_mp3_to_pcm(micro_mp3, EDGE_NATIVE_SR)
                            micro_trim = trim_silence_asymmetric(micro_pcm, EDGE_NATIVE_SR)
                            micro_norm = peak_normalize(micro_trim)
                            if len(micro_norm) > 0:
                                micro_audios.append(micro_norm)
                                micro_ok += 1
                        except Exception as e:
                            micro_fail += 1
                            print(f'    mic [{k}/{len(micro_chunks)}] ❌ decode gagal: {e}')
                            continue
                    if not micro_audios:
                        fail_count += 1
                        print(f'  [{cue_idx}/{len(chunks)}] ❌ semua micro-chunk gagal — skip chunk')
                        continue
                    # Concat micro-audios langsung
                    concat_micro = np.concatenate(micro_audios) if len(micro_audios) > 1 else micro_audios[0]
                    all_audio.append(concat_micro)
                    chunk_dur = len(concat_micro) / EDGE_NATIVE_SR
                    total_dur += chunk_dur
                    success_count += 1
                    text_preview = norm_text[:40].replace('\n', ' ')
                    print(f'  [{cue_idx}/{len(chunks)}] ✓ {chunk_dur:.1f}s '
                          f'(third-level: {micro_ok} ok / {micro_fail} fail) — {text_preview}')
                    continue  # lanjut chunk berikutnya
                # Hapus cache MP3 lama (kosong/corrupt) supaya gak reuse file gagal
                if os.path.isfile(cache_mp3):
                    try:
                        os.remove(cache_mp3)
                    except OSError:
                        pass
                # Generate per sub-chunk, concat PCM langsung (tanpa crossfade, simple)
                # v0.5.0 third-level retry: kalau sub-chunk (300 chars) masih kena 'no_audio',
                # split ke kalimat individual (~100 chars) via chunk_sentences(max_chars=100).
                # Kalau satu kalimat masih reject → skip cuma kalimat itu (bukan seluruh chunk).
                sub_audios = []
                sub_ok = 0
                sub_fail = 0
                for j, sub in enumerate(sub_chunks, 1):
                    sub_cache_key = hashlib.md5(
                        f'{sub}|{voice}|{pitch}'.encode('utf-8')
                    ).hexdigest()[:12]
                    sub_mp3 = os.path.join(cache_dir, f'chunk-{cue_idx:04d}-sub{j:02d}-{sub_cache_key}.mp3')
                    if not (os.path.isfile(sub_mp3) and os.path.getsize(sub_mp3) > 0):
                        sub_result = generate_cue_edge_tts(sub, voice, rate, pitch, sub_mp3, cue_idx=cue_idx)
                        if sub_result == 'no_audio':
                            # THIRD-LEVEL: sub-chunk 300 chars masih reject → split ke kalimat individual.
                            # chunk_sentences(max_chars=100) effectively produces 1-2 sentences per micro-chunk.
                            print(f'    sub [{j}/{len(sub_chunks)}] ⚠ no_audio — split ke kalimat individual (≤100 chars)...')
                            micro_chunks = chunk_sentences(sub, max_chars=100)
                            if len(micro_chunks) <= 1:
                                # Sub-chunk sudah 1 kalimat tapi masih reject → skip (text bermasalah)
                                sub_fail += 1
                                print(f'    sub [{j}/{len(sub_chunks)}] ❌ tetap gagal — skip sub-chunk')
                                continue
                            micro_ok = 0
                            micro_fail = 0
                            for k, micro in enumerate(micro_chunks, 1):
                                micro_key = hashlib.md5(
                                    f'{micro}|{voice}|{pitch}'.encode('utf-8')
                                ).hexdigest()[:12]
                                micro_mp3 = os.path.join(cache_dir,
                                    f'chunk-{cue_idx:04d}-sub{j:02d}-mic{k:02d}-{micro_key}.mp3')
                                if not (os.path.isfile(micro_mp3) and os.path.getsize(micro_mp3) > 0):
                                    micro_result = generate_cue_edge_tts(micro, voice, rate, pitch, micro_mp3, cue_idx=cue_idx)
                                    if micro_result is not True:
                                        micro_fail += 1
                                        # Print preview kalimat yg gagal supaya user tahu konten bermasalah
                                        preview = micro[:60].replace('\n', ' ')
                                        print(f'      mic [{k}/{len(micro_chunks)}] ❌ skip — {preview}')
                                        continue
                                try:
                                    micro_pcm = decode_mp3_to_pcm(micro_mp3, EDGE_NATIVE_SR)
                                    micro_trim = trim_silence_asymmetric(micro_pcm, EDGE_NATIVE_SR)
                                    micro_norm = peak_normalize(micro_trim)
                                    if len(micro_norm) > 0:
                                        sub_audios.append(micro_norm)
                                        micro_ok += 1
                                except Exception as e:
                                    micro_fail += 1
                                    print(f'      mic [{k}/{len(micro_chunks)}] ❌ decode gagal: {e}')
                                    continue
                            print(f'    sub [{j}/{len(sub_chunks)}] {"✓" if micro_ok else "⚠"} '
                                  f'split: {micro_ok} ok / {micro_fail} fail')
                            if micro_ok > 0:
                                sub_ok += 1
                            else:
                                sub_fail += 1
                            continue  # sub-chunk ini sudah dihandle (micro level)
                        elif sub_result is not True:
                            sub_fail += 1
                            print(f'    sub [{j}/{len(sub_chunks)}] ❌ gagal permanen — skip')
                            continue
                    # Sub-chunk sukses (atau cache hit) → decode + trim + normalize
                    try:
                        sub_pcm = decode_mp3_to_pcm(sub_mp3, EDGE_NATIVE_SR)
                        sub_trim = trim_silence_asymmetric(sub_pcm, EDGE_NATIVE_SR)
                        sub_norm = peak_normalize(sub_trim)
                        if len(sub_norm) > 0:
                            sub_audios.append(sub_norm)
                            sub_ok += 1
                    except Exception as e:
                        sub_fail += 1
                        print(f'    sub [{j}/{len(sub_chunks)}] ❌ decode gagal: {e}')
                        continue
                if not sub_audios:
                    fail_count += 1
                    print(f'  [{cue_idx}/{len(chunks)}] ❌ semua sub-chunk + micro gagal — skip chunk')
                    continue
                # Concat sub-audios langsung (no crossfade — simple, natural pause antar kalimat)
                concat = np.concatenate(sub_audios) if len(sub_audios) > 1 else sub_audios[0]
                all_audio.append(concat)
                chunk_dur = len(concat) / EDGE_NATIVE_SR
                total_dur += chunk_dur
                success_count += 1
                text_preview = norm_text[:40].replace('\n', ' ')
                print(f'  [{cue_idx}/{len(chunks)}] ✓ {chunk_dur:.1f}s '
                      f'(split: {sub_ok} ok / {sub_fail} fail) — {text_preview}')
                continue  # lanjut chunk berikutnya (skip decode path di bawah)
            elif result is not True:
                fail_count += 1
                print(f'  [{cue_idx}/{len(chunks)}] ❌ generate gagal — skip chunk')
                continue
        else:
            pass  # cache hit — skip print agar progress bersih

        # Decode MP3 → PCM, trim silence, peak normalize (path normal, bukan split-retry)
        try:
            audio_pcm = decode_mp3_to_pcm(cache_mp3, EDGE_NATIVE_SR)
            audio_trimmed = trim_silence_asymmetric(audio_pcm, EDGE_NATIVE_SR)
            audio_norm = peak_normalize(audio_trimmed)
            if len(audio_norm) == 0:
                print(f'  [{cue_idx}/{len(chunks)}] ⚠ audio kosong setelah trim — skip')
                fail_count += 1
                continue
            all_audio.append(audio_norm)
            chunk_dur = len(audio_norm) / EDGE_NATIVE_SR
            total_dur += chunk_dur
            status = 'cache' if cache_hit else '✓'
            text_preview = norm_text[:40].replace('\n', ' ')
            print(f'  [{cue_idx}/{len(chunks)}] {status} {chunk_dur:.1f}s — {text_preview}')
            success_count += 1
        except Exception as e:
            fail_count += 1
            print(f'  [{cue_idx}/{len(chunks)}] ❌ decode/trim gagal: {e}')
            continue

    if not all_audio:
        print(f'  ❌ Semua chunk gagal ({fail_count} fail, 0 success)')
        return (0, False, fail_count, len(chunks))

    print(f'  Edge TTS generate: {success_count} OK, {fail_count} gagal dari {len(chunks)} chunk')

    # Crossfade antar chunk (mirror supertonic flow, CROSSFADE_MS=50)
    crossfade_samples = int(EDGE_NATIVE_SR * CROSSFADE_MS / 1000)
    final = all_audio[0]
    for nxt in all_audio[1:]:
        if len(final) >= crossfade_samples and len(nxt) >= crossfade_samples:
            fade_out = np.linspace(1, 0, crossfade_samples, dtype=np.float32)
            fade_in = np.linspace(0, 1, crossfade_samples, dtype=np.float32)
            tail = final[-crossfade_samples:] * fade_out
            head = nxt[:crossfade_samples] * fade_in
            final = np.concatenate([final[:-crossfade_samples], tail + head, nxt[crossfade_samples:]])
        else:
            final = np.concatenate([final, nxt])

    # Resample 24kHz → 48kHz (match supertonic output)
    if EDGE_NATIVE_SR != NARR_SAMPLE_RATE:
        final = resample_audio(final, EDGE_NATIVE_SR, NARR_SAMPLE_RATE)

    # Encode WAV 48kHz stereo 16-bit (encode_wav auto-upmix mono → stereo)
    ok = encode_wav(final, NARR_SAMPLE_RATE, NARR_CHANNELS, out_wav)
    if not ok:
        return (0, False, fail_count, len(chunks))
    # v0.5.0: Return fail_count + total_chunks supaya caller (process_bab) bisa
    # prompt user kalau ada chunk gagal — hindari auto-lanjut ke SRT gen + render
    # dengan WAV yg ada gap (user mungkin mau inspect dulu atau re-run dengan fix).
    return (len(final) / NARR_SAMPLE_RATE, True, fail_count, len(chunks))


# ============================================================
# v0.5.3: SRT cue split — fix subtitle memenuhi layar saat cue panjang
# Post-process SRT (whisper command UNCHANGED — zero risk ke proven v0.4.5).
# Split cue panjang → cue pendek per strategy. Timing proportional (word count).
# ============================================================

def _parse_srt_full(srt_path):
    """Parse SRT → list of dict {idx, start_sec, end_sec, text}.

    Mirror parse_srt_for_ducking timestamp regex, tapi capture TEXT juga.
    Returns: list of cue dicts (sorted by start), empty list on error.
    """
    if not srt_path or not os.path.isfile(srt_path):
        return []
    cues = []
    try:
        with open(srt_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception:
        return []

    # Split per cue block (numbered, dipisah blank line)
    blocks = re.split(r'\n\s*\n', content.strip())
    ts_re = re.compile(
        r'(\d{2}):(\d{2}):(\d{2})[,.](\d{3})\s*-->\s*(\d{2}):(\d{2}):(\d{2})[,.](\d{3})'
    )
    for block in blocks:
        lines = [ln for ln in block.split('\n') if ln.strip()]
        if len(lines) < 2:
            continue
        # Cari timestamp line (biasanya line ke-2 setelah cue number)
        ts_match = None
        ts_line_idx = -1
        for i, ln in enumerate(lines):
            m = ts_re.search(ln)
            if m:
                ts_match = m
                ts_line_idx = i
                break
        if not ts_match:
            continue
        h1, m1, s1, ms1, h2, m2, s2, ms2 = ts_match.groups()
        start_sec = int(h1) * 3600 + int(m1) * 60 + int(s1) + int(ms1) / 1000
        end_sec = int(h2) * 3600 + int(m2) * 60 + int(s2) + int(ms2) / 1000
        # Text = lines setelah timestamp line
        text_lines = lines[ts_line_idx + 1:]
        text = ' '.join(t.strip() for t in text_lines).strip()
        if end_sec <= start_sec or not text:
            continue
        cues.append({'start': start_sec, 'end': end_sec, 'text': text})
    return cues


def _fmt_srt_time(sec):
    """Format seconds → SRT timestamp HH:MM:SS,mmm."""
    if sec < 0:
        sec = 0
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = int(sec % 60)
    ms = int(round((sec - int(sec)) * 1000))
    if ms == 1000:  # round-up overflow
        ms = 0
        s += 1
    return f'{h:02d}:{m:02d}:{s:02d},{ms:03d}'


def _split_text_to_groups(text, strategy):
    """Split cue text → list of sub-text groups per strategy.

    strategy:
      'word_1'  → 1 kata per group
      'word_3'  → max 3 kata per group
      'word_4'  → max 4 kata per group
      'sentence' → 1 kalimat per group (reuse split_sentences_id v0.5.2)
    Returns: list of strings (sub-text groups).
    """
    if strategy == 'sentence':
        groups = split_sentences_id(text)
        # Kalau split_sentences return 1 group = text utuh, dan text panjang →
        # fallback ke word_3 (avoid 1 group panjang untuk strategy sentence)
        if len(groups) <= 1:
            words = text.split()
            groups = [' '.join(words[i:i + 3]) for i in range(0, len(words), 3)] if words else [text]
        return groups
    # word_N strategies
    n = {'word_1': 1, 'word_3': 3, 'word_4': 4}.get(strategy, 3)
    words = text.split()
    if not words:
        return [text]
    return [' '.join(words[i:i + n]) for i in range(0, len(words), n)]


def split_srt_cues(srt_path, strategy, out_srt):
    """Split SRT cue panjang → cue pendek per strategy. Timing proportional.

    v0.5.3: Whisper default → 1 segment = 1 cue → cue bisa panjang (10-30s, banyak
    kata) → burn ke MP4 → subtitle menumpuk penuh layar. Post-process split → cue
    pendek (1/3/4 kata atau 1 kalimat). Timing proportional: durasi cue dibagi
    proporsional per kata (6 kata, 3s → 6 cue × 0.5s). Contiguous (no gap/overlap).

    Whisper command UNCHANGED (proven v0.4.5, zero regression risk).
    Applied ke mode A/B/C (SRT generated atau ready).

    Args:
      srt_path: path ke SRT original (whisper output)
      strategy: salah satu SRT_SPLIT_STRATEGIES ('default' = no split, copy as-is)
      out_srt: path output SRT split
    Returns: True kalau split SRT ditulis, False kalau gagal.
    """
    if strategy == 'default':
        # No split — copy original ke out_srt (supaya render pakai path konsisten)
        try:
            shutil.copyfile(srt_path, out_srt)
            return True
        except Exception:
            return False

    cues = _parse_srt_full(srt_path)
    if not cues:
        return False

    new_cues = []
    for cue in cues:
        start, end, text = cue['start'], cue['end'], cue['text']
        dur = end - start
        groups = _split_text_to_groups(text, strategy)
        if len(groups) <= 1:
            # Cue sudah pendek (1 group) — keep as-is
            new_cues.append((start, end, groups[0] if groups else text))
            continue
        # Distribusi timing proportional per word count
        word_counts = [len(g.split()) for g in groups]
        total_words = sum(word_counts) or 1
        cursor = start
        for i, g in enumerate(groups):
            if i == len(groups) - 1:
                # Last group — sisa durasi sampai end (avoid rounding gap)
                sub_end = end
            else:
                sub_dur = dur * (word_counts[i] / total_words)
                sub_end = cursor + sub_dur
            if sub_end <= cursor:
                sub_end = cursor + 0.2  # floor 200ms anti zero-duration
            new_cues.append((cursor, sub_end, g))
            cursor = sub_end

    # Write SRT
    try:
        with open(out_srt, 'w', encoding='utf-8') as f:
            for i, (start, end, text) in enumerate(new_cues, 1):
                f.write(f'{i}\n')
                f.write(f'{_fmt_srt_time(start)} --> {_fmt_srt_time(end)}\n')
                f.write(f'{text}\n\n')
    except Exception as e:
        print(f'  ⚌ Gagal tulis split SRT: {e}')
        return False
    return True


def prompt_srt_cue_strategy():
    """Prompt user pick SRT cue strategy (Step 4). Returns strategy string."""
    print('  ── SRT cue strategy (v0.5.3 NEW — fix subtitle memenuhi layar) ──')
    print('     Whisper default = cue panjang → subtitle menumpuk. Split ke cue pendek.')
    choices = []
    for key in SRT_SPLIT_STRATEGIES:
        marker = ' ★' if key == SRT_SPLIT_DEFAULT else ''
        choices.append(questionary.Choice(
            title=f'{SRT_SPLIT_LABELS[key]}{marker}', value=key))
    strategy = questionary.select(
        'Pilih strategi split cue SRT:', choices=choices,
        default=SRT_SPLIT_DEFAULT).ask()
    if not strategy:
        strategy = SRT_SPLIT_DEFAULT
    print(f'  ✓ SRT cue strategy: {strategy} — {SRT_SPLIT_LABELS[strategy]}')
    return strategy


# ============================================================
# Whisper SRT generation (subprocess call whisper-cli)
# ============================================================

def generate_srt_whisper(wav_path, out_srt, lang='id'):
    """Call whisper-cli binary → generate SRT from WAV. Returns True on success.

    v0.4.8: Audit fix — hapus bug v0.4.7 yang BISA MEMUTUS SRT gen.
    User: "AI sudah 3 kali fix, semua gagal, sebelum saya download. ai audit code,
    baca pelan-pelan. pastikan tak ada kesalahan."

    Audit temuan v0.4.7 (3 bug, 1 kritis):
    - BUG #1 KRITIS: flag `-pp` spekulatif + salah target. -pp = print-progress
      (bukan transcript). Lebih bahaya: command v0.4.5 (tanpa -pp) itu PROVEN working
      (SRT lo berhasil, render subtitle jalan). Tambah -pp → kalau build gak kenal →
      whisper-cli error exit → SRT gen GAGAL → regresi parah dari v0.4.5.
      FIX: revert command ke v0.4.5 proven (TANPA -pp). Heartbeat saja cukup, gak sentuh command.
    - BUG #2: expect_text_next shared state antara stdout+stderr reader → race condition.
      Stdout set flag True, stderr baca noise → di-emit sebagai cue palsu.
      FIX: make_parser() factory → parser + state PER-STREAM terpisah.
    - BUG #3: print() dari 3 thread tanpa lock → output bisa interleave.
      FIX: print_lock + safe_print().
    - Heartbeat logic: sudah benar (verified — fire di t=10s kalau no cue, pause saat cue
      mengalir, stop flag benar). Tidak ada bug.

    Strategi final v0.4.8 (minimal-risk):
    1. Command = v0.4.5 proven (TANPA modifikasi). SRT gen dijamin tetap jalan.
    2. Heartbeat fallback = solusi utama untuk "tidak sepi" — gak bergantung pada
       flag command apapun. Fire tiap 10s kalau gak ada cue.
    3. Parser best-effort: tangkap transcript KALAU build emit (format A realtime
       bracket + format B SRT block), gak wajib. Kalau gak emit → heartbeat ambil alih.
    4. Note "build gak stream transcript" kalau 0 cues tapi SRT file ada → user tahu normal.

    Contract preserved: timeout 3600s (kill), return True/False, stderr tail on failure.
    """
    whisper_cli = find_whisper_cli()
    if not whisper_cli:
        print('  ❌ whisper-cli tidak terinstall')
        print('     Install: brew install whisper.cpp')
        return False
    model = find_whisper_model()
    if not model:
        print('  ❌ Model whisper.cpp tidak ditemukan (ggml-*.bin)')
        print('     Download: https://huggingface.co/ggerganog/whisper.cpp')
        print('     Taruh di ~/.cache/whisper/ atau ~/Dubbing/whisper-models/')
        return False

    output_base = out_srt[:-4] if out_srt.endswith('.srt') else out_srt
    # Command = v0.4.5 proven working (TIDAK ditambah flag spekulatif).
    # v0.4.7 BUG fix: flag -pp dihapus. -pp = print-progress (bukan transcript),
    # dan menambah flag ke command proven = risiko regresi (build gak kenal → error → SRT gagal).
    # Live display diandalkan ke HEARTBEAT fallback (gak sentuh command) + parser
    # yang tangkap transcript KALAU build kebetulan emit (best-effort, gak wajib).
    cmd = [whisper_cli, '-m', model, '-l', lang, '-f', wav_path,
           '-t', '8', '-osrt', '-of', output_base]
    print(f'  whisper-cli: {os.path.basename(model)} → {os.path.basename(out_srt)}')
    print(f'  📝 Transcribing (heartbeat tiap 10s kalau build gak stream transcript):')
    print(f'  ' + '─' * 60)

    import threading
    import time
    import re as _re

    proc = None
    try:
        proc = subprocess.Popen(
            cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, bufsize=1,  # line-buffered
        )
    except Exception as e:
        print(f'  ⚠ whisper-cli error: {e}')
        return False

    stderr_lines = []  # capture for error tail (kalau gagal)
    cue_count = 0
    start_time = time.time()
    last_cue_time = [start_time]  # mutable holder untuk thread; reset saat cue
    stop_heartbeat = [False]
    print_lock = threading.Lock()  # thread-safe print (BUG #3 fix)

    def safe_print(msg):
        with print_lock:
            print(msg, flush=True)

    # Regex realtime satu-baris: "[00:00:00.000 --> 00:00:03.000]  text"
    # whisper.cpp print_realtime callback format. Bracket REQUIRED to distinguish
    # from SRT block timestamp line (which has no brackets).
    realtime_re = _re.compile(r'^\[\s*\d{2}:\d{2}:\d{2}[.,]\d{3}\s*-->\s*\d{2}:\d{2}:\d{2}[.,]\d{3}\s*\]\s*(.*)$')

    def make_parser():
        """Factory parser dengan state TERPISAH per-stream (BUG #2 fix).
        Sebelumnya expect_text_next shared antara stdout+stderr reader → race condition.
        Sekarang setiap stream punya parser + state sendiri."""
        state = {'expect_text_next': False}

        def parse(line):
            stripped = line.rstrip('\n')
            s = stripped.strip()
            if not s:
                return (False, None)
            # Format a: realtime satu-baris "[ts --> ts]  text" (bracket required)
            m = realtime_re.match(s)
            if m:
                text = m.group(1).strip()
                if text:
                    return (True, text)
                return (False, None)
            # Format b: SRT block — timestamp line (ts --> ts, NO bracket), next line = text
            if '-->' in s:
                state['expect_text_next'] = True
                return (False, None)
            if state['expect_text_next']:
                state['expect_text_next'] = False
                if s and not s.isdigit():
                    return (True, s)
            return (False, None)

        return parse

    def emit_cue(text):
        nonlocal cue_count
        cue_count += 1
        last_cue_time[0] = time.time()
        if len(text) > 70:
            text = text[:67] + '...'
        safe_print(f'  [{cue_count:>4}] {text}')

    def stream_reader(stream, lines_sink=None):
        """Baca stream baris-demi-baris, parse (state lokal), emit cue kalau ketemu."""
        parse = make_parser()  # parser + state PER-STREAM
        for line in iter(stream.readline, ''):
            if lines_sink is not None:
                lines_sink.append(line)
            is_cue, text = parse(line)
            if is_cue:
                emit_cue(text)

    def heartbeat():
        """Cetak 'transcribing... Xs elapsed' tiap 10s kalau gak ada cue baru.
        Mencegah terminal sepi saat build whisper-cli tidak stream realtime.
        INI solusi utama — gak bergantung pada flag command (yang bisa break SRT gen)."""
        last_print = start_time
        while not stop_heartbeat[0]:
            time.sleep(1)
            if stop_heartbeat[0]:
                break
            now = time.time()
            # Cetak heartbeat tiap 10s, HANYA kalau gak ada cue dalam 10s terakhir.
            if (now - last_cue_time[0] >= 10) and (now - last_print >= 10):
                total = int(now - start_time)
                safe_print(f'  ⏳ transcribing... {total}s elapsed')
                last_print = now

    t_out = threading.Thread(target=stream_reader, args=(proc.stdout, None), daemon=True)
    t_err = threading.Thread(target=stream_reader, args=(proc.stderr, stderr_lines), daemon=True)
    t_hb = threading.Thread(target=heartbeat, daemon=True)
    t_out.start()
    t_err.start()
    t_hb.start()

    try:
        proc.wait(timeout=3600)
        stop_heartbeat[0] = True
        t_out.join(timeout=5)
        t_err.join(timeout=5)
        t_hb.join(timeout=2)
    except subprocess.TimeoutExpired:
        stop_heartbeat[0] = True
        proc.kill()
        proc.wait()
        print(f'  ⚠ whisper-cli timeout (1 jam)')
        return False

    total_elapsed = int(time.time() - start_time)
    print(f'  ' + '─' * 60)
    if os.path.isfile(out_srt) and os.path.getsize(out_srt) > 0:
        if cue_count == 0:
            # Build whisper-cli tidak stream realtime — SRT tetap ditulis di akhir.
            # Ini NORMAL (bukan hang). Heartbeat sudah pastikan terminal gak sepi.
            print(f'  ✓ SRT selesai ({total_elapsed}s) — {os.path.getsize(out_srt)} bytes '
                  f'(build gak stream transcript, heartbeat yang jadi indikator)')
        else:
            print(f'  ✓ SRT selesai: {cue_count} cues ({total_elapsed}s)')
        return True
    print(f'  ⚠ whisper-cli selesai tapi SRT tidak ditemukan ({total_elapsed}s)')
    if stderr_lines:
        tail = ''.join(stderr_lines[-5:]).strip()
        print(f'  stderr tail: ...{tail[-300:]}')
    return False


# ============================================================
# Render MP4 (ffmpeg: static image + burn subtitle + loudnorm + optional backsound)
# ============================================================

def render_mp4(thumb_path, wav_path, srt_path, out_mp4, resolution,
               burn_sub=True, lufs=LUFS_TARGET,
               backsound_path=None, duck_level_db=DEFAULT_DUCK_LEVEL_DB,
               duck_fade_ms=DEFAULT_DUCK_FADE_MS,
               srt_segments=None,
               backsound_mode=DEFAULT_BACKSOUND_MODE,
               constant_level_db=DEFAULT_CONSTANT_LEVEL_DB,
               logo_path=None, logo_position='top-right',
               logo_opacity=DEFAULT_LOGO_OPACITY, logo_size=DEFAULT_LOGO_SIZE):
    """Render final MP4: thumbnail (static) + WAV audio + burn subtitle + loudnorm + optional backsound + optional logo.
    Single ffmpeg run. Returns True on success.

    v0.4.4 changes:
    - NEW: Backsound mode — constant (default) vs ducking (opt-in).
      User feedback: TTS audiobook = narration padat (cue coverage 106%), ducking bikin telinga
      "kaget" walaupun cosine S-curve. Constant mode = music stabil sepanjang video.
    - Constant: volume=factor (stabil), no envelope, no amultiply. Simpler + ~15-20% lebih cepat.
    - Ducking: SRT-driven envelope × amultiply (existing v0.4.2/4.3 behavior, untuk jeda panjang).
    - Param: `backsound_mode` ('constant'/'ducking'), `constant_level_db` (18/20/22/24).
      duck_level_db + duck_fade_ms hanya untuk ducking mode. SRT untuk audio dihilangkan di constant.

    v0.4.3 changes:
    - NEW: Optional logo PNG burn (backport mix-tui.py v3.8.2 + enhancements).
    - Auto-detect logo via find_logo_file() (~/Dubbing/logo.png atau HDD/input/audiobook/logo.png).
    - User pick position (4 corner: top-right/top-left/bottom-right/bottom-left),
      opacity (100% full / 50% subtle / 30% very subtle), size (default 100px).
    - Filter chain: [logo_idx:v]format=rgba,scale=SIZE:SIZE,colorchannelmixer=aa=OPACITY[logo_input];
      [vsub][logo_input]overlay=X:Y[vout]
    - colorchannelmixer=aa=opacity: alpha channel multiply (preserve RGB, hanya reduce transparency).
      Mix-tui v3.8.2 tidak ada opacity — enhancement baru v0.4.3.
    - No-backsound path: kalau ada logo, switch dari -vf/-af ke -filter_complex (perlu chain video filter).
      With-backsound path: append logo sebagai input terakhir, chain overlay setelah [vsub] (subtitle output).
    - Input index management:
      - No backsound + logo: 3 input (thumb=0, wav=1, logo=2)
      - Backsound no ducking + logo: 4 input (thumb=0, wav=1, backsound=2, logo=3)
      - Backsound with ducking + logo: 5 input (thumb=0, wav=1, backsound=2, envelope=3, logo=4)

    v0.4.2 changes:
    - FIX user report "kaget di telinga" saat cue boundary (music naik-turun mendadak).
    - Linear fade → cosine S-curve (0.5 - 0.5·cos(π·t)) di generate_duck_envelope_wav.
      Cosine punya zero slope di boundary → no kink → transisi mulus.
    - Default fade_ms 200 → 400ms (industry standard ducking music = 400-800ms smooth pumping).
    - Tambah param `duck_fade_ms` (user pick 200/400/600/800ms di Step 4).
    - Handle segmen pendek (< 2×fade): ramp-in & ramp-out overlap → peak triangle (no audible pumping).

    v0.4.1 changes:
    - Hapus Ken Burns effect (user request: "image still saja, biar tidak berat").
      Thumbnail sekarang static (scale + crop only, no zoompan).
      Hapus param `ken_burns` dari signature. Hapus KEN_BURNS_ZOOM_END constant.
      Manfaat: render ~30-50% lebih cepat (no per-frame zoompan computation),
      static image cocok untuk audiobook (thumbnail sebagai "album cover").

    v0.4 changes (dipertahankan):
    - Tambah optional backsound music dengan SRT-driven ducking (amultiply + envelope WAV).
      Kalau backsound_path diset: build -filter_complex dengan 4 input
      (thumbnail + narration WAV + backsound looped + envelope WAV).
      Kalau backsound_path None: v0.3 behavior exactly (existing -vf + -af path).
    - Duck level default -18 dB (music ~12.5% volume saat cue, still audible as background).
    - Music base volume 1.0 (normal, no attenuate — user request "normal saja").
    - Intro fade-in 2s + outro fade-out 2s (afade filter, user request "intro dikit").
    - Kalau srt_segments kosong + backsound ON: skip ducking (constant music volume = base).
    - Cleanup envelope WAV temp file di finally block (success/fail/exception).

    v0.3 changes (dipertahankan):
    - Tambah -framerate {RENDER_FPS} di input image (match input/output fps).
    - Encoder: h264_videotoolbox (hardware, ~5-10x faster) + -b:v {VIDEO_BITRATE}.
    - Tambah -movflags +faststart untuk web streaming.
    - Pakai run_ffmpeg_with_progress() → progress bar real-time + ETA.

    v0.2 fix (dipertahankan): subtitles filter ONE quote pair (force_style only),
    path SRT via temp symlink clean name. stderr 40 baris terakhir kalau gagal.

    Args:
      thumb_path: path thumbnail (.jpg/.png)
      wav_path: path narration WAV (supertonic output, 48kHz stereo)
      srt_path: path SRT untuk burn subtitle (None kalau no burn)
      out_mp4: path output MP4
      resolution: tuple (w, h, orientation) dari detect_thumb_resolution
      burn_sub: True = burn subtitle ke video (libass)
      lufs: loudnorm target LUFS (default -16, YouTube)
      backsound_path: path file backsound music, atau None (no backsound)
      duck_level_db: duck level in dB (default 18 = -18 dB saat cue)
      duck_fade_ms: fade in/out duration di cue boundary (default 400ms v0.4.2, was 200ms)
      srt_segments: list of (start_sec, end_sec) dari parse_srt_for_ducking.
                    None/empty + backsound ON → no ducking (constant music volume).
      logo_path: path file logo PNG, atau None (no logo, v0.4.2 behavior)
      logo_position: salah satu LOGO_POSITIONS ('top-right' default)
      logo_opacity: 0.0-1.0 alpha multiply (1.0 full opaque, 0.5 subtle watermark)
      logo_size: ukuran logo pixel (default 100, square)

    Returns:
      True on success, False on failure.
    """
    ffmpeg = find_ffmpeg()
    if not ffmpeg:
        return False

    w, h, orient = resolution
    total_dur = get_audio_duration(wav_path)
    if total_dur <= 0:
        print('  ❌ Tidak bisa baca durasi audio (ffprobe)')
        return False

    # v0.4.3: Validate logo_path. has_logo flag drives filter chain structure.
    has_logo = bool(logo_path) and os.path.isfile(logo_path)
    if logo_path and not has_logo:
        print(f'  ⚠ Logo file tidak ditemukan: {logo_path}')
        print(f'    Skip logo (v0.4.2 behavior)')

    # v0.4.1: Static image (no Ken Burns). User request: "image still saja, biar tidak berat".
    # scale + crop + setsar=1 (square pixels) — thumbnail as "album cover" for audiobook.
    # v0.4.3: Kalau ada logo, video filter ends with [vsub] (intermediate), lalu logo overlay → [vout].
    #         Kalau no logo, video filter ends with [vout] directly (existing behavior).
    vf_base = f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},setsar=1"

    # v0.2 backport v3.11.6: ONE quote pair (force_style only), path UNQUOTED via symlink
    srt_symlink_path = None
    if burn_sub and srt_path and os.path.isfile(srt_path):
        srt_symlink_path = os.path.join(
            tempfile.gettempdir(),
            f'mix_audiobook_sub_{uuid.uuid4().hex[:8]}.srt'
        )
        try:
            if os.path.lexists(srt_symlink_path):
                os.remove(srt_symlink_path)
            os.symlink(srt_path, srt_symlink_path)
            srt_for_filter = srt_symlink_path  # clean path, UNQUOTED
        except OSError:
            srt_for_filter = (srt_path.replace('\\', '\\\\').replace(':', '\\:')
                              .replace(',', '\\,'))
            srt_symlink_path = None

        # v0.3.1: FontSize 18 (was 22 — terlalu besar di vertical 1080x1920).
        force_style = ("FontName=Noto Sans SC,FontSize=18,"
                       "PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,"
                       "BorderStyle=1,Outline=2,Shadow=1,Bold=1,"
                       "MarginV=30,Alignment=2")
        vf_base = f"{vf_base},subtitles={srt_for_filter}:force_style='{force_style}'"

    # v0.4.3: Build final video filter label.
    # - has_logo: vf ends with [vsub] (intermediate), logo overlay chain produces [vout].
    # - no logo: vf ends with [vout] directly (existing v0.4.2 behavior).
    # For -vf path (no backsound, no logo): plain string (no label wrapping).
    # For -filter_complex path (backsound OR logo): wrap with [0:v]...[label].
    video_filter_output_label = 'vsub' if has_logo else 'vout'

    # v0.4: Branch — backsound ON atau OFF
    envelope_wav_path = None  # v0.4: temp envelope WAV (cleanup di finally)
    has_backsound = bool(backsound_path) and os.path.isfile(backsound_path)
    if backsound_path and not has_backsound:
        # User set backsound_path tapi file tidak ada → fallback ke v0.3 behavior (no backsound)
        print(f'  ⚠ Backsound file tidak ditemukan: {backsound_path}')
        print(f'    Fallback: render tanpa backsound (v0.3 behavior)')
    # v0.4.4: is_ducking_mode di-define di branch backsound (constant mode = no ducking).
    # has_ducking (legacy var) di-set False di sini supaya render info aman kalau no backsound.
    has_ducking = False

    if not has_backsound:
        # === No backsound path: -vf/-af (no logo) atau -filter_complex (with logo) ===
        if not has_logo:
            # No backsound + no logo: v0.3 behavior (simple -vf + -af, 2 input)
            af = f"loudnorm=I={lufs}:TP=-1.5:LRA=11"
            cmd = [
                ffmpeg, '-y',
                '-loop', '1',
                '-framerate', str(RENDER_FPS),
                '-i', thumb_path,
                '-i', wav_path,
                '-vf', vf_base,
                '-af', af,
                '-c:v', VIDEO_ENCODER, '-b:v', VIDEO_BITRATE,
                '-pix_fmt', 'yuv420p', '-r', str(RENDER_FPS),
                '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2',
                '-shortest',
                '-movflags', '+faststart',
                out_mp4,
            ]
        else:
            # v0.4.3: No backsound + logo → switch to -filter_complex (3 input: thumb + wav + logo)
            # Input index: 0:v=thumb, 1:a=wav, 2:v=logo
            # Video: [0:v]vf_base[vsub]; [2:v]format=rgba,scale,colorchannelmixer[logo_input];
            #        [vsub][logo_input]overlay=X:Y[vout]
            # Audio: [1:a]loudnorm[aout]
            logo_overlay = build_logo_overlay_filter(
                logo_path, logo_input_index=2,
                base_filter_output_label='vsub', final_output_label='vout',
                position=logo_position, logo_size=logo_size,
                margin=DEFAULT_LOGO_MARGIN, opacity=logo_opacity,
            )
            audio_filter_nobg = f"[1:a]loudnorm=I={lufs}:TP=-1.5:LRA=11[aout]"
            filter_complex_nobg = (
                f"[0:v]{vf_base}[vsub];"
                f"{logo_overlay};"
                f"{audio_filter_nobg}"
            )
            cmd = [
                ffmpeg, '-y',
                '-loop', '1',
                '-framerate', str(RENDER_FPS),
                '-i', thumb_path,            # input 0 (video)
                '-i', wav_path,              # input 1 (narration)
                '-i', logo_path,             # input 2 (logo PNG)
                '-filter_complex', filter_complex_nobg,
                '-map', '[vout]', '-map', '[aout]',
                '-c:v', VIDEO_ENCODER, '-b:v', VIDEO_BITRATE,
                '-pix_fmt', 'yuv420p', '-r', str(RENDER_FPS),
                '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2',
                '-shortest',
                '-movflags', '+faststart',
                out_mp4,
            ]
    else:
        # === With backsound: -filter_complex ===
        # Input index:
        #   0:v = thumbnail (looped, scale+crop + subtitle)
        #   1:a = narration WAV (loudnorm)
        #   2:a = backsound (looped, volume + intro/outro fade)
        #   3:a = envelope WAV — ONLY ducking mode
        #
        # v0.4.4: 'constant' → no envelope, no amultiply, volume=factor (stabil).
        #         'ducking'  → SRT-driven envelope × amultiply (existing v0.4.2/4.3 behavior).

        is_constant_mode = (backsound_mode == BACKSOUND_MODE_CONSTANT)
        is_ducking_mode = (backsound_mode == BACKSOUND_MODE_DUCKING) and bool(srt_segments)

        if is_constant_mode:
            # Constant: music volume konstan sepanjang video.
            # -18 dB → 0.125, -20 → 0.100, -22 → 0.079, -24 → 0.063
            constant_factor = db_to_amplitude(-constant_level_db)
        else:
            # Ducking: music × envelope (duck saat cue).
            duck_factor = db_to_amplitude(-duck_level_db)

        if is_ducking_mode:
            # Generate envelope WAV (mono, 48kHz) untuk amultiply.
            envelope_wav_path = os.path.join(
                tempfile.gettempdir(),
                f'mix_audiobook_env_{uuid.uuid4().hex[:8]}.wav'
            )
            print(f'  📄 Generate envelope WAV (amultiply)...')
            envelope_wav_path = generate_duck_envelope_wav(
                srt_segments, total_dur, envelope_wav_path,
                duck_value=duck_factor, normal_value=1.0,
                fade_ms=duck_fade_ms, sample_rate=ENVELOPE_SAMPLE_RATE,
            )
            if envelope_wav_path:
                env_size_kb = os.path.getsize(envelope_wav_path) / 1024
                total_cue_dur = sum(e - s for s, e in srt_segments)
                cue_coverage = total_cue_dur / total_dur * 100 if total_dur > 0 else 0
                print(f'     ✓ {os.path.basename(envelope_wav_path)} '
                      f'({env_size_kb:.1f} KB, {len(srt_segments)} cues, {total_dur:.0f}s audio)')
                print(f'     Cue coverage: {total_cue_dur:.0f}s / {total_dur:.0f}s = {cue_coverage:.1f}%')
                if cue_coverage > 80:
                    print(f'     ⚠ Cue coverage >80% — narration padat, music sering di-duck.')
                    print(f'       (Tip: kalau telinga "kaget", coba constant mode)')
            else:
                print(f'  ⚠ Envelope generate gagal, fallback: constant music volume')
                is_ducking_mode = False

        has_ducking = is_ducking_mode  # legacy var untuk render info display

        # Audio filter chain:
        #   [1:a] loudnorm → [narr]
        #   [2:a] volume + afade intro/outro → [bg_vol]
        #     constant: volume=constant_factor (stabil). ducking: volume=1.0 (duck via envelope).
        #   ducking only: [bg_vol][env_fmt] amultiply → [bg_ducked]
        #   [narr][bg_ducked|bg_vol] amix duration=first normalize=0 → [aout]
        # amix duration=first: stop saat narration selesai. normalize=0: no auto-attenuate.

        outro_start = max(0, total_dur - BACKSOUND_OUTRO_FADE_S)
        music_volume = constant_factor if is_constant_mode else BACKSOUND_BASE_VOLUME
        bg_filter = (
            f"[2:a]volume={music_volume},"
            f"afade=t=in:st=0:d={BACKSOUND_INTRO_FADE_S},"
            f"afade=t=out:st={outro_start:.3f}:d={BACKSOUND_OUTRO_FADE_S}[bg_vol]"
        )

        if is_ducking_mode and envelope_wav_path:
            # Ducking: bg_vol × envelope → bg_ducked, lalu mix dengan narration.
            # amultiply butuh same channel layout → convert bg_vol + envelope ke mono,
            # setelah amultiply convert ke stereo supaya match [narr].
            audio_filter = (
                f"[1:a]loudnorm=I={lufs}:TP=-1.5:LRA=11[narr];"
                f"{bg_filter};"
                f"[3:a]aformat=sample_fmts=s16:channel_layouts=mono[env_fmt];"
                f"[bg_vol]aformat=sample_fmts=s16:channel_layouts=mono[bg_mono];"
                f"[bg_mono][env_fmt]amultiply[bg_ducked_mono];"
                f"[bg_ducked_mono]aformat=channel_layouts=stereo[bg_ducked];"
                f"[narr][bg_ducked]amix=inputs=2:duration=first:normalize=0[aout]"
            )
        else:
            # Constant mode (default) ATAU ducking fallback (envelope gagal/no SRT):
            # bg_vol langsung mix dengan narration (both stereo).
            audio_filter = (
                f"[1:a]loudnorm=I={lufs}:TP=-1.5:LRA=11[narr];"
                f"{bg_filter};"
                f"[narr][bg_vol]amix=inputs=2:duration=first:normalize=0[aout]"
            )

        # filter_complex = video filter (vf) + audio filter (audio_filter) + optional logo overlay
        # v0.4.3: Kalau ada logo, video filter ends with [vsub], lalu logo overlay chain → [vout].
        #         Kalau no logo, video filter ends with [vout] directly (existing v0.4 behavior).
        # Input index management (with backsound):
        #   - thumb=0, wav=1, backsound=2, envelope=3 (kalau ducking), logo=3 atau 4 (tergantung ducking)
        if has_logo:
            # Logo input index = 3 (no ducking) atau 4 (with ducking, envelope di 3)
            logo_input_idx = 4 if (has_ducking and envelope_wav_path) else 3
            logo_overlay = build_logo_overlay_filter(
                logo_path, logo_input_index=logo_input_idx,
                base_filter_output_label='vsub', final_output_label='vout',
                position=logo_position, logo_size=logo_size,
                margin=DEFAULT_LOGO_MARGIN, opacity=logo_opacity,
            )
            filter_complex = (
                f"[0:v]{vf_base}[vsub];"
                f"{logo_overlay};"
                f"{audio_filter}"
            )
        else:
            filter_complex = f"[0:v]{vf_base}[vout];{audio_filter}"

        cmd = [
            ffmpeg, '-y',
            '-loop', '1',
            '-framerate', str(RENDER_FPS),
            '-i', thumb_path,                # input 0 (video)
            '-i', wav_path,                  # input 1 (narration)
            '-stream_loop', '-1',            # v0.4: loop backsound infinite
            '-i', backsound_path,            # input 2 (backsound, looped)
        ]
        if has_ducking and envelope_wav_path:
            cmd.extend(['-i', envelope_wav_path])  # input 3 (envelope, kalau ducking)
        if has_logo:
            cmd.extend(['-i', logo_path])    # input terakhir (logo PNG, v0.4.3)
        cmd.extend([
            '-filter_complex', filter_complex,
            '-map', '[vout]', '-map', '[aout]',
            '-c:v', VIDEO_ENCODER, '-b:v', VIDEO_BITRATE,
            '-pix_fmt', 'yuv420p', '-r', str(RENDER_FPS),
            '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2',
            '-shortest',  # stop saat input terpendek selesai (narration via amix duration=first)
            '-movflags', '+faststart',
            out_mp4,
        ])

    # Print render info
    print(f'  ffmpeg render: {w}x{h} {orient}, static image (no Ken Burns, v0.4.1)')
    print(f'  Encoder: {VIDEO_ENCODER} (hardware) bitrate={VIDEO_BITRATE}, '
          f'burn_sub={"on" if burn_sub else "off"}, LUFS={lufs}')
    if has_backsound:
        print(f'  Backsound : {os.path.basename(backsound_path)} (looped)')
        if is_constant_mode:
            # Constant mode: music stabil sepanjang video.
            constant_pct = constant_factor * 100
            print(f'  Mode      : constant — music stabil -{constant_level_db} dB '
                  f'(~{constant_pct:.1f}% volume)')
            print(f'  Fade      : intro {BACKSOUND_INTRO_FADE_S}s + outro {BACKSOUND_OUTRO_FADE_S}s')
        else:
            # Ducking mode: SRT-driven envelope × amultiply.
            duck_pct = (1 - duck_factor) * 100 if has_ducking else 0
            duck_info = (f'-{duck_level_db} dB saat cue (~{duck_pct:.0f}% attenuate)'
                         if has_ducking else 'no ducking (fallback constant)')
            print(f'  Mode      : ducking — SRT-driven envelope × amultiply')
            print(f'  Music base: {BACKSOUND_BASE_VOLUME}, duck: {duck_info}')
            print(f'  Fade      : intro {BACKSOUND_INTRO_FADE_S}s + outro {BACKSOUND_OUTRO_FADE_S}s '
                  f'+ cue {duck_fade_ms}ms (cosine S-curve)')
            if has_ducking:
                print(f'  Envelope  : {os.path.basename(envelope_wav_path)} ({len(srt_segments)} cues)')
    else:
        print(f'  Backsound : no (v0.3 behavior)')
    if has_logo:
        print(f'  Logo      : {os.path.basename(logo_path)} → {logo_position}, '
              f'opacity {logo_opacity*100:.0f}%, size {logo_size}px (v0.4.3)')
    else:
        print(f'  Logo      : no')
    if srt_symlink_path:
        print(f'  SRT symlink: {srt_symlink_path} → {os.path.basename(srt_path)}')
    print('  Progress:')
    print()

    try:
        # v0.3: progress bar real-time + ETA (backport mix-tui.py v3.11.7)
        exit_code, ffmpeg_stderr = run_ffmpeg_with_progress(cmd, total_dur)
        success = exit_code == 0 and os.path.isfile(out_mp4) and os.path.getsize(out_mp4) > 0
        if not success:
            print()
            print(f'  ⚠ ffmpeg exit code {exit_code}, output tidak ada/empty')
            if ffmpeg_stderr:
                print(f'  🔍 ffmpeg stderr (40 baris terakhir):')
                print('  ' + '─' * 60)
                stderr_lines = ffmpeg_stderr.rstrip().split('\n')
                for line in stderr_lines[-40:]:
                    if line.strip():
                        print(f'  {line}')
                print('  ' + '─' * 60)
            else:
                print('  (stderr kosong — exit code non-zero tanpa pesan. Cek argumen cmd.)')
        return success
    except subprocess.TimeoutExpired:
        print('  ⚠ ffmpeg timeout (2 jam)')
        return False
    except Exception as e:
        print(f'  ⚠ ffmpeg error: {e}')
        return False
    finally:
        # v0.2: cleanup symlink temp file (success/fail/exception)
        if srt_symlink_path and os.path.lexists(srt_symlink_path):
            try:
                os.remove(srt_symlink_path)
            except OSError:
                pass
        # v0.4: cleanup envelope WAV temp file (success/fail/exception)
        if envelope_wav_path and os.path.isfile(envelope_wav_path):
            try:
                os.remove(envelope_wav_path)
            except OSError:
                pass


# ============================================================
# Per-bab orchestration
# ============================================================

def detect_bab_mode(stem, input_dir):
    """Detect processing mode per bab berdasarkan file yg ada.
    Mode A: .txt/.md ada, .wav absent → text→full
    Mode B: .wav ada, .srt absent → wav→render (gen SRT)
    Mode C: .wav + .srt ada → ready (skip gen)
    Returns: (mode, files_dict)
    """
    txt = os.path.join(input_dir, stem + '.txt')
    md = os.path.join(input_dir, stem + '.md')
    wav = os.path.join(input_dir, stem + '.wav')
    srt = os.path.join(input_dir, stem + '.srt')
    jpg = os.path.join(input_dir, stem + '.jpg')
    png = os.path.join(input_dir, stem + '.png')

    thumb = jpg if os.path.isfile(jpg) else (png if os.path.isfile(png) else None)
    text_file = txt if os.path.isfile(txt) else (md if os.path.isfile(md) else None)
    has_wav = os.path.isfile(wav)
    has_srt = os.path.isfile(srt)

    if text_file and not has_wav:
        return ('A', {'text': text_file, 'wav': wav, 'srt': srt, 'thumb': thumb})
    elif has_wav and not has_srt:
        return ('B', {'text': text_file, 'wav': wav, 'srt': srt, 'thumb': thumb})
    elif has_wav and has_srt:
        return ('C', {'text': text_file, 'wav': wav, 'srt': srt, 'thumb': thumb})
    else:
        return (None, {})


def process_bab(stem, input_dir, output_dir, voice, burn_sub,
                force_regen_srt, force_regen_wav, lang='id',
                backsound_path=None, duck_level_db=DEFAULT_DUCK_LEVEL_DB,
                duck_fade_ms=DEFAULT_DUCK_FADE_MS,
                backsound_mode=DEFAULT_BACKSOUND_MODE,
                constant_level_db=DEFAULT_CONSTANT_LEVEL_DB,
                logo_path=None, logo_position='top-right',
                logo_opacity=DEFAULT_LOGO_OPACITY, logo_size=DEFAULT_LOGO_SIZE,
                tts_engine=DEFAULT_TTS_ENGINE,
                edge_voice=DEFAULT_EDGE_VOICE, edge_rate=DEFAULT_EDGE_RATE,
                edge_pitch=DEFAULT_EDGE_PITCH,
                srt_cue_strategy=SRT_SPLIT_DEFAULT):
    """Process single bab. Returns True on success.

    v0.5.0: Tambah param `tts_engine` ('supertonic'/'edge-tts') + edge params
    (edge_voice, edge_rate, edge_pitch). Di Mode A / force_regen_wav, dispatch
    ke generate_wav_supertonic atau generate_wav_edge_tts berdasarkan engine.
    Default tts_engine='supertonic' (v0.4.8 behavior preserved).

    v0.4.3: Tambah params logo_path/position/opacity/size (burn PNG logo ke video corner).

    v0.4.2: Tambah param `duck_fade_ms` (cosine S-curve, default 400ms, was 200ms linear).

    v0.4.1: Hapus param `ken_burns` (image selalu static sekarang).

    v0.4: Tambah params backsound_path + duck_level_db.
    - Kalau backsound_path diset: parse SRT → duck segments, pass ke render_mp4.
    - Kalau SRT tidak ada + backsound ON: warning, skip ducking (constant music volume).
    - Kalau backsound_path None: v0.3 behavior (no backsound).
    """
    mode, files = detect_bab_mode(stem, input_dir)
    if mode is None:
        print(f'  ❌ {stem}: tidak ada .txt/.md/.wav — skip')
        return False
    if not files.get('thumb'):
        print(f'  ⚠ {stem}: tidak ada thumbnail (.jpg/.png) — skip')
        return False

    print(f'\n▶ {stem} (mode {mode})')

    # Mode A: gen WAV from text (atau force_regen_wav)
    # v0.5.0: Dispatch engine — supertonic (existing) atau edge-tts (NEW).
    if (mode == 'A' or (force_regen_wav and files.get('text'))):
        if not files.get('text'):
            print(f'  ⚠ {stem}: force_regen_wav tapi tidak ada .txt/.md')
        else:
            with open(files['text'], 'r', encoding='utf-8') as f:
                content = f.read()
            plain = strip_markdown(content)
            if not plain:
                print(f'  ❌ {stem}: text kosong setelah strip markdown')
                return False
            if tts_engine == TTS_ENGINE_EDGE:
                print(f'  TTS engine: edge-tts (voice={edge_voice}, rate={edge_rate}, pitch={edge_pitch})')
                # v0.5.0: generate_wav_edge_tts return 4-tuple (dur, ok, fail_count, total_chunks).
                # fail_count > 0 artinya WAV jadi tapi ada gap audio (chunk yg skip).
                # Prompt user: lanjut render dengan gap, atau batal supaya bisa inspect/re-run.
                dur, ok, edge_fail, edge_total = generate_wav_edge_tts(
                    plain, edge_voice, files['wav'], lang=lang,
                    rate=edge_rate, pitch=edge_pitch,
                )
                if not ok:
                    print(f'  ❌ {stem}: edge-tts gen gagal total (0 chunk sukses)')
                    return False
                if edge_fail > 0:
                    # v0.5.0: Ada chunk yg gagal → WAV ada gap. Prompt user sebelum lanjut SRT+render.
                    print()
                    print(f'  ⚠ {stem}: {edge_fail}/{edge_total} chunk gagal — WAV jadi tapi ada gap audio.')
                    print(f'    WAV durasi: {dur:.1f}s (loss ~{edge_fail * 30:.0f}s estimasi gap)')
                    print(f'    Cache disimpan di .edge-cache/{stem}/ → bisa resume chunk yg gagal di re-run.')
                    print(f'    Pilihan:')
                    print(f'      [Lanjut render] — pakai WAV dgn gap, SRT+render jalan (MP4 ada bagian silence)')
                    print(f'      [Batal]          — stop, WAV tetap ada, user inspect / perbaiki text / re-run')
                    proceed = questionary.confirm(
                        f'Lanjut render dengan WAV gap?', default=False
                    ).ask()
                    if not proceed:
                        print(f'  ⏹ {stem}: dibatalkan user — WAV tetap di {files["wav"]}')
                        print(f'    Fix text bermasalah lalu re-run untuk resume chunk yg gagal.')
                        return False
                    print(f'  ✓ Lanjut render dengan gap ({edge_fail} chunk skip)')
            else:
                gender = 'perempuan' if voice.startswith('F') else 'laki-laki'
                print(f'  TTS engine: supertonic (voice={voice} — {gender})')
                dur, ok = generate_wav_supertonic(plain, voice, files['wav'], lang=lang)
                if not ok:
                    print(f'  ❌ {stem}: supertonic gen gagal')
                    return False
            print(f'  ✓ WAV: {dur:.1f}s → {os.path.basename(files["wav"])}')

    # gen SRT if absent or force (mode A/B)
    need_srt = (mode in ('A', 'B')) or force_regen_srt
    burn_sub_this = burn_sub
    if need_srt and not os.path.isfile(files['srt']):
        if not os.path.isfile(files['wav']):
            print(f'  ❌ {stem}: WAV tidak ada untuk gen SRT')
            return False
        ok = generate_srt_whisper(files['wav'], files['srt'], lang=lang)
        if not ok:
            print(f'  ⚠ {stem}: SRT gen gagal — render tanpa subtitle')
            burn_sub_this = False
        else:
            print(f'  ✓ SRT: {os.path.basename(files["srt"])}')

    # v0.5.3: Split SRT cue panjang → pendek per strategy (fix subtitle memenuhi layar).
    # Whisper command UNCHANGED. Post-process: parse → split → proportional timing → write.
    # Applied ke mode A/B/C (SRT generated atau ready). Split SRT dipakai render + ducking.
    if burn_sub_this and files.get('srt') and os.path.isfile(files['srt']):
        if srt_cue_strategy != 'default':
            split_srt = files['srt'].replace('.srt', f'.{srt_cue_strategy}.srt')
            ok_split = split_srt_cues(files['srt'], srt_cue_strategy, split_srt)
            if ok_split:
                # Count cues before/after untuk info
                orig_cues = _parse_srt_full(files['srt'])
                new_cues = _parse_srt_full(split_srt)
                print(f'  ✓ SRT split ({srt_cue_strategy}): {len(orig_cues)} → {len(new_cues)} cues')
                files['srt'] = split_srt  # render + ducking pakai split SRT
            else:
                print(f'  ⚠ SRT split gagal — pakai original (whisper segment)')
        # default: files['srt'] tetap original (no split)

    # Parse SRT → duck segments (hanya untuk ducking mode).
    # v0.4.4: Constant mode skip parse total — music stabil, SRT dibaca libass langsung untuk burn subtitle.
    srt_segments = None
    if backsound_path and backsound_mode == BACKSOUND_MODE_DUCKING:
        if files.get('srt') and os.path.isfile(files['srt']):
            srt_segments = parse_srt_for_ducking(
                files['srt'], lead_ms=DUCK_LEAD_MS, tail_ms=DUCK_TAIL_MS)
            if srt_segments:
                print(f'  ✓ SRT ducking: {len(srt_segments)} cues untuk envelope')
            else:
                print(f'  ⚠ SRT kosong — music tanpa ducking (fallback constant)')
        else:
            print(f'  ⚠ Backsound ON tapi SRT tidak tersedia — music tanpa ducking (fallback constant)')
    # Constant mode: tidak ada log di sini — render info akan tampilkan mode + level.

    # detect resolution from thumbnail
    resolution = detect_thumb_resolution(files['thumb'])
    w, h, orient = resolution
    print(f'  Resolution: {w}x{h} ({orient})')

    # render
    out_mp4 = os.path.join(output_dir, stem + '.mp4')
    ok = render_mp4(files['thumb'], files['wav'], files['srt'], out_mp4,
                    resolution, burn_sub=burn_sub_this,
                    backsound_path=backsound_path, duck_level_db=duck_level_db,
                    duck_fade_ms=duck_fade_ms,
                    srt_segments=srt_segments,
                    backsound_mode=backsound_mode,
                    constant_level_db=constant_level_db,
                    logo_path=logo_path, logo_position=logo_position,
                    logo_opacity=logo_opacity, logo_size=logo_size)
    if ok:
        size_mb = os.path.getsize(out_mp4) / 1024 / 1024
        print(f'  ✓ MP4: {size_mb:.1f} MB → {out_mp4}')
        return True
    else:
        print(f'  ❌ {stem}: render gagal')
        return False


# ============================================================
# TUI navigation helpers
# ============================================================

def find_audiobook_judul():
    """Browse AUDIOBOOK_INPUT_DIR for judul folders."""
    if not os.path.isdir(AUDIOBOOK_INPUT_DIR):
        return []
    return sorted([d for d in os.listdir(AUDIOBOOK_INPUT_DIR)
                   if os.path.isdir(os.path.join(AUDIOBOOK_INPUT_DIR, d))])


def find_seasons(judul_dir):
    """Browse judul folder for season-N folders."""
    if not os.path.isdir(judul_dir):
        return []
    return sorted([d for d in os.listdir(judul_dir)
                   if os.path.isdir(os.path.join(judul_dir, d)) and d.lower().startswith('season')])


def find_babs(season_dir):
    """Find bab stems in season dir (files with .wav/.txt/.md)."""
    if not os.path.isdir(season_dir):
        return []
    stems = set()
    for f in os.listdir(season_dir):
        for ext in ('.wav', '.txt', '.md'):
            if f.lower().endswith(ext):
                stems.add(os.path.splitext(f)[0])
    return sorted(stems)


def prompt_bab_range(babs):
    """Prompt user pilih range bab (mis. '1-5' = bab index 1 sampai 5).

    User input format: "START-END" (1-based, inclusive).
    Contoh:
      "1-5"  → bab index 1,2,3,4,5 (5 bab pertama)
      "6-10" → bab index 6,7,8,9,10
      "3-3"  → bab tunggal index 3 (sama dengan pilih tunggal)
      "1-176"→ semua bab (sama dengan batch all)

    Re-prompt on invalid input (non-numeric, start>end, out of range, empty).

    Args:
      babs: list of bab stems (sorted) dari find_babs().

    Returns:
      List of selected bab stems (subset of babs).
    """
    n = len(babs)
    # Index hint: tampilkan bab pertama + terakhir supaya user tahu numbering.
    print(f'  ℹ Total {n} bab. Range 1-based, inclusive.')
    print(f'    Bab 1   = {babs[0]}')
    if n > 1:
        print(f'    Bab {n:<3} = {babs[-1]}')
    print(f'    Format: START-END (mis. 1-5 untuk bab 1 sampai 5).')
    while True:
        raw = questionary.text(f'Range bab (1-{n}):').ask()
        if not raw or not raw.strip():
            print(f'  ⚠ Input kosong. Coba lagi.')
            continue
        raw = raw.strip()
        # Accept "1-5", "1 - 5", "1–5" (en-dash), "1—5" (em-dash)
        parts = None
        for sep in ('-', '–', '—'):
            if sep in raw:
                pieces = raw.split(sep)
                if len(pieces) == 2:
                    parts = pieces
                    break
        if parts is None:
            print(f'  ⚠ Format salah. Gunakan START-END (mis. 1-5). Coba lagi.')
            continue
        try:
            start = int(parts[0].strip())
            end = int(parts[1].strip())
        except ValueError:
            print(f'  ⚠ Bukan angka. Gunakan format START-END (mis. 1-5). Coba lagi.')
            continue
        if start > end:
            print(f'  ⚠ Start ({start}) > End ({end}). Coba lagi.')
            continue
        if start < 1 or end > n:
            print(f'  ⚠ Range {start}-{end} di luar batas (1-{n}). Coba lagi.')
            continue
        # Convert 1-based index → 0-based slice (inclusive)
        selected = babs[start - 1:end]
        print(f'  ✓ Range {start}-{end} → {len(selected)} bab dipilih:')
        # Confirmation: tampilkan selected babs dengan index (truncate kalau banyak)
        if len(selected) <= 5:
            for i, stem in enumerate(selected, start=start):
                print(f'      {i:>3}. {stem}')
        else:
            # Show first 2 + ... + last 2
            for i, stem in enumerate(selected[:2], start=start):
                print(f'      {i:>3}. {stem}')
            print(f'      ...')
            for i, stem in enumerate(selected[-2:], start=end - 1):
                print(f'      {i:>3}. {stem}')
        return selected


# ============================================================
# v0.4: Backsound TUI prompts
# ============================================================

def prompt_backsound():
    """Prompt user pilih backsound file dari list, atau skip.

    v0.4: List semua file backsound (.m4a/.mp3/.wav/.aac/.flac) di lokasi default
    (~/Dubbing/, script dir, cwd). User pilih salah satu, atau "[No backsound]"
    untuk skip (v0.3 behavior), atau "[Ketik path manual]" kalau file di lokasi lain.

    Returns:
      Tuple (backsound_path, backsound_label):
        - backsound_path: absolute path ke file backsound, atau None kalau skip.
        - backsound_label: label display (mis. 'pentatonic_dawn.m4a'), atau 'no backsound'.
    """
    candidates = find_backsound_files()
    if candidates:
        # Display list with size info supaya user bisa pilih informed
        choices = []
        for label, path in candidates:
            try:
                size_kb = os.path.getsize(path) / 1024
                if size_kb < 1024:
                    size_str = f'{size_kb:.0f} KB'
                else:
                    size_str = f'{size_kb / 1024:.1f} MB'
                parent = os.path.basename(os.path.dirname(path))
                choices.append(f'{label}  ({size_str}, {parent}/)')
            except OSError:
                choices.append(label)
        choices.append('[No backsound]  (v0.3 behavior, music tidak ditambahkan)')
        choices.append('[Ketik path manual]')
        default_choice = choices[0]
        selected = questionary.select(
            f'Backsound music (ditemukan {len(candidates)} file):',
            choices=choices,
            default=default_choice,
        ).ask()
    else:
        # Tidak ada backsound di default path → prompt manual atau skip
        print(f'  ℹ Tidak ada file backsound di ~/Dubbing/, script dir, atau cwd.')
        print(f'    Extension yang dicari: {", ".join(BACKSOUND_EXT)}')
        choices = [
            '[No backsound]  (v0.3 behavior, music tidak ditambahkan)',
            '[Ketik path manual]',
        ]
        selected = questionary.select(
            'Backsound music:',
            choices=choices,
            default=choices[0],
        ).ask()

    if not selected or selected.startswith('[No backsound]'):
        return None, 'no backsound'
    if selected.startswith('[Ketik path manual]'):
        path = questionary.text('Path file backsound (.m4a/.mp3/.wav/.aac/.flac):').ask()
        if not path or not os.path.isfile(path):
            print(f'  ⚠ File tidak ditemukan: {path}')
            print(f'    Skip backsound (v0.3 behavior).')
            return None, 'no backsound'
        return os.path.abspath(os.path.expanduser(path)), os.path.basename(path)
    # Pilih dari list — parse label (sebelum "  (" yang menandai size info)
    label = selected.split('  (')[0].strip()
    for cand_label, cand_path in candidates:
        if cand_label == label:
            return cand_path, cand_label
    # Fallback (shouldn't happen)
    return None, 'no backsound'


def prompt_backsound_mode():
    """Prompt user pilih backsound mode: constant (default) atau ducking.

    Constant = music stabil sepanjang video (untuk TTS audiobook, narration padat).
    Ducking = SRT-driven, untuk jeda panjang antar paragraf.

    Returns:
      String mode ('constant' atau 'ducking'). Default 'constant'.
    """
    choices = [
        f'constant — music stabil di -{DEFAULT_CONSTANT_LEVEL_DB} dB sepanjang video '
        f'(REKOMENDASI untuk TTS audiobook, render lebih cepat)',
        f'ducking — SRT-driven, music di-duck saat cue narration '
        f'(untuk jeda panjang antar paragraf)',
    ]
    selected = questionary.select(
        'Backsound mode:',
        choices=choices,
        default=choices[0],
    ).ask()
    if not selected or selected.startswith('constant'):
        return BACKSOUND_MODE_CONSTANT
    return BACKSOUND_MODE_DUCKING


def prompt_constant_level():
    """Prompt user pilih constant music level (dB attenuation, stabil sepanjang video).

    Hanya untuk constant mode. Default -18 dB (12.5% volume, whisper bg).

    Returns:
      Integer dB level (18/20/22/24). Default 18.
    """
    choices = []
    for db in CONSTANT_LEVEL_OPTIONS:
        vol_pct = db_to_amplitude(-db) * 100
        default_tag = ' (default) — REKOMENDASI' if db == DEFAULT_CONSTANT_LEVEL_DB else ''
        choices.append(
            f'-{db} dB ({vol_pct:.1f}% volume){default_tag}'
        )
    selected = questionary.select(
        'Constant music level:',
        choices=choices,
        default=choices[0],
    ).ask()
    if not selected:
        return DEFAULT_CONSTANT_LEVEL_DB
    try:
        # Parse "-18 dB (..." → 18
        return int(selected.split(' dB')[0].lstrip('-'))
    except (ValueError, IndexError):
        return DEFAULT_CONSTANT_LEVEL_DB


def prompt_duck_level():
    """Prompt user pilih duck level (music attenuation saat narration cue).

    v0.4: Duck level = berapa dB music diturunkan saat cue SRT aktif.
    - Default -18 dB (music ~12.5% volume, masih audible whisper background).
    - User confirmed -18 dB (request #1).

    Returns:
      Integer dB (negatif semakin aggressive). Default 18 (= -18 dB).
    """
    duck_choices = [
        f'18 dB (default) — music -18 dB saat cue (~12.5% volume, audible whisper bg) — REKOMENDASI',
        '12 dB — music -12 dB saat cue (~25% volume, music lebih prominent)',
        '6 dB — music -6 dB saat cue (~50% volume, music prominent, mungkin ganggu narration)',
        '24 dB — music -24 dB saat cue (~6% volume, music hampir hilang, heavy ducking)',
    ]
    selected = questionary.select(
        'Duck level (music attenuation saat narration):',
        choices=duck_choices,
        default=duck_choices[0],
    ).ask()
    if not selected:
        return DEFAULT_DUCK_LEVEL_DB
    try:
        # Parse integer dB dari awal string ("18 dB (default)..." → 18)
        return int(selected.split(' dB')[0])
    except (ValueError, IndexError):
        return DEFAULT_DUCK_LEVEL_DB


def prompt_duck_fade_ms():
    """Prompt user pilih fade duration di cue boundary (music naik-turun smoothness).

    v0.4.2: FIX user report "kaget di telinga" saat cue boundary.
    - Linear 200ms punya kink (derivative discontinuity) → audible swoosh/click.
    - Cosine S-curve (0.5 - 0.5·cos(π·t)) punya zero slope di boundary → mulus.
    - Default naik 200 → 400ms (industry standard ducking music = 400-800ms smooth pumping).

    Trade-off:
    - Fade pendek (200ms): responsive, music cepat duck/un-duck. Tapi boundary lebih audible.
    - Fade panjang (600-800ms): smooth "breathing" effect, music terasa natural. Tapi music
      masih agak duck saat narration sudah berhenti bicara sebentar (lag time).
    - Audiobook padat (89.7% cue coverage): fade panjang bisa bikin music "selalu ducking",
      karena gap antar cue < 2×fade → envelope jadi wave terus (no normal plateau).

    Returns:
      Integer ms (fade in/out duration). Default 400ms (v0.4.2).
    """
    fade_choices = [
        f'400 ms (default) — cosine S-curve, smooth pumping, industry standard — REKOMENDASI',
        '200 ms — cepat responsive, boundary agak audible (v0.4 behavior, was linear)',
        '600 ms — smooth "breathing", natural, untuk music ambient/generative',
        '800 ms — very smooth, untuk gap antar cue cukup lebar (narration renggang)',
    ]
    selected = questionary.select(
        'Duck fade (smoothness naik-turun music di cue boundary):',
        choices=fade_choices,
        default=fade_choices[0],
    ).ask()
    if not selected:
        return DEFAULT_DUCK_FADE_MS
    try:
        # Parse integer ms dari awal string ("400 ms (default)..." → 400)
        return int(selected.split(' ms')[0])
    except (ValueError, IndexError):
        return DEFAULT_DUCK_FADE_MS


# ============================================================
# v0.5.0: Edge TTS engine prompts (adopt dari edge-tts-tui v7.6)
# ============================================================

def prompt_tts_engine():
    """Prompt user pilih TTS engine: supertonic (existing) atau edge-tts (NEW v0.5).

    Returns:
      String engine ('supertonic' atau 'edge-tts'). Default 'supertonic'.
    """
    choices = [
        f'supertonic (default) — lokal, deterministic, 10 voice F1-F5/M1-M5 (prompt v0.5.1), ~11s/bab — REKOMENDASI',
        f'edge-tts (NEW v0.5) — Microsoft Edge online, 4 voice ID/Jawa (Ardi/Gadis/Dimas/Siti), '
        f'free, ~30-60s/bab',
    ]
    selected = questionary.select(
        'TTS engine (Mode A: text → WAV):',
        choices=choices,
        default=choices[0],
    ).ask()
    if not selected or selected.startswith('supertonic'):
        return TTS_ENGINE_SUPERTONIC
    return TTS_ENGINE_EDGE


def prompt_edge_voice():
    """Prompt user pilih Edge TTS voice (4 voice ID/Jawa).

    Adopt dari edge-tts-tui v7.6 EDGE_VOICES.
    Voice: Ardi/Gadis (Indonesia), Dimas/Siti (Jawa).

    Returns:
      Voice ID string (mis. 'id-ID-ArdiNeural'). Default 'id-ID-ArdiNeural'.
    """
    voice_labels = [v[1] for v in EDGE_VOICES]
    selected = questionary.select(
        'Edge TTS voice:',
        choices=voice_labels,
        default=voice_labels[0],
    ).ask()
    if not selected:
        return DEFAULT_EDGE_VOICE
    for voice_id, label in EDGE_VOICES:
        if label == selected:
            return voice_id
    return DEFAULT_EDGE_VOICE


def prompt_supertonic_voice():
    """Prompt user pilih Supertonic voice (10 built-in: F1-F5 perempuan, M1-M5 laki).

    v0.5.1 NEW. Mirror struktur prompt_edge_voice() supaya UX konsisten antar engine.

    Riset supertonic-1.3.1 (lihat constant SUPERTONIC_VOICES untuk citation):
      - 10 voice style JSON di ~/.cache/supertonic3/voice_styles/{M1..M5,F1..F5}.json
      - Voice styles = style vectors LANGUAGE-AGNOSTIC → semua 10 voice jalan untuk
        Indonesia (id), bukan cuma M5. v0.5.0 bug = tidak ada prompt voice (cuma
        --voice CLI default M5). v0.5.1 fix = prompt interaktif 10 voice.
      - Label TIDAK ada deskripsi nada resmi (supertonic tidak publish per-voice
        characterization) — cuma code + gender + index. User audition sendiri.

    Returns:
      Voice code string ('F1'..'F5' atau 'M1'..'M5'). Default DEFAULT_VOICE ('M5').
    """
    voice_labels = [v[1] for v in SUPERTONIC_VOICES]
    # Default = label dari DEFAULT_VOICE ('M5') supaya highlight item default di menu.
    default_label = next(
        (v[1] for v in SUPERTONIC_VOICES if v[0] == DEFAULT_VOICE),
        voice_labels[0],
    )
    selected = questionary.select(
        'Supertonic voice (5 perempuan F1-F5 + 5 laki-laki M1-M5 — semua jalan untuk Indonesia):',
        choices=voice_labels,
        default=default_label,
    ).ask()
    if not selected:
        return DEFAULT_VOICE
    for voice_code, label in SUPERTONIC_VOICES:
        if label == selected:
            return voice_code
    return DEFAULT_VOICE


def prompt_edge_rate():
    """Prompt user pilih Edge TTS rate (kecepatan bicara).

    Returns:
      Rate string ('+0%', '-10%', '+10%'). Default '+0%' (natural).
    """
    choices = [
        '+0% (natural) — kecepatan normal — REKOMENDASI',
        '-10% (sedikit lambat) — untuk audiobook santai, narasi mendalam',
        '+10% (sedikit cepat) — untuk konten info padat, hemat durasi',
    ]
    selected = questionary.select(
        'Edge TTS rate (kecepatan bicara):',
        choices=choices,
        default=choices[0],
    ).ask()
    if not selected:
        return DEFAULT_EDGE_RATE
    if '-10%' in selected:
        return '-10%'
    if '+10%' in selected:
        return '+10%'
    return DEFAULT_EDGE_RATE


def prompt_edge_pitch():
    """Prompt user pilih Edge TTS pitch (nada suara).

    Adopt dari edge-tts-tui v7.6 pitch choices.

    Returns:
      Pitch string ('+0Hz', '-10Hz', '-15Hz', '+10Hz', '+15Hz'). Default '+0Hz'.
    """
    choices = [
        '+0Hz (natural) — nada asli voice — REKOMENDASI',
        '-10Hz (laki, lebih bas) — Ardi/Dimas lebih dalam',
        '-15Hz (laki, lebih bas lagi) — untuk narasi thriller/misteri',
        '+10Hz (perempuan, lebih tinggi) — Gadis/Siti lebih cerah',
        '+15Hz (perempuan, lebih tinggi lagi) — untuk konten anak/ceria',
    ]
    selected = questionary.select(
        'Edge TTS pitch (nada suara):',
        choices=choices,
        default=choices[0],
    ).ask()
    if not selected:
        return DEFAULT_EDGE_PITCH
    # Parse pitch dari awal string ("+10Hz ..." → "+10Hz")
    for p in ('+15Hz', '-15Hz', '+10Hz', '-10Hz', '+0Hz'):
        if selected.startswith(p):
            return p
    return DEFAULT_EDGE_PITCH


# ============================================================
# Logo overlay (v0.4.3 — backport mix-tui.py v3.8.2 + enhancements)
# ============================================================

def find_logo_file():
    """Cari logo PNG di lokasi default (auto-detect).

    v0.4.3 NEW (backport mix-tui.py v3.8.2 + audiobook-specific search path).
    Auto-detect di lokasi berikut (urutan prioritas):
      1. HDD/input/audiobook/logo.png (kalau HDD ter-colok, audiobook folder)
      2. ~/Dubbing/logo.png (SSD, default Dubbing workspace)
      3. Script dir/logo.png (kalau script dipindah, portable)

    User tinggal taruh file "logo.png" di salah satu lokasi.
    Logo akan di-burn ke corner video (default top-right, 20px margin).

    Returns:
      Path logo PNG (string) kalau ditemukan, None kalau tidak ada.
    """
    candidates = []

    # Priority 1: HDD/input/audiobook/logo.png (kalau HDD ter-colok)
    try:
        from config import AUDIOBOOK_INPUT_DIR, ensure_hdd
        if ensure_hdd():
            candidates.append(Path(AUDIOBOOK_INPUT_DIR) / 'logo.png')
    except Exception:
        pass

    # Priority 2: ~/Dubbing/logo.png (SSD, default Dubbing workspace)
    candidates.append(Path.home() / 'Dubbing' / 'logo.png')

    # Priority 3: Script dir/logo.png (portable kalau script dipindah bareng logo)
    try:
        script_dir = Path(__file__).resolve().parent
        candidates.append(script_dir / 'logo.png')
    except Exception:
        pass

    for path in candidates:
        if path.is_file():
            return str(path)
    return None


def build_logo_overlay_filter(logo_path, logo_input_index, base_filter_output_label,
                               final_output_label, position='top-right',
                               logo_size=DEFAULT_LOGO_SIZE, margin=DEFAULT_LOGO_MARGIN,
                               opacity=DEFAULT_LOGO_OPACITY):
    """Build FFmpeg overlay filter untuk burn logo PNG ke video.

    v0.4.3 NEW (enhanced dari mix-tui.py v3.8.2):
    - Mix-tui v3.8.2: position fixed top-right, no opacity control.
    - v0.4.3 enhancement: user pick 4 corner position (top-right/top-left/bottom-right/bottom-left),
      + opacity control (1.0 full / 0.5 subtle watermark), + configurable margin (default 20px).
    - Opacity via colorchannelmixer=aa={opacity} (alpha channel multiply — works untuk PNG dengan
      transparan background, preserve edge anti-aliasing).

    Filter chain (dijadikan satu segmen filter_complex):
      [{logo_idx}:v]format=rgba,scale={SIZE}:{SIZE},colorchannelmixer=aa={opacity}[logo_input];
      [{base_label}][logo_input]overlay={x}:{y}[{final_label}]

    Position → overlay x:y mapping (margin dari edge):
      - top-right:     x=main_w-overlay_w-margin, y=margin
      - top-left:      x=margin, y=margin
      - bottom-right:  x=main_w-overlay_w-margin, y=main_h-overlay_h-margin
      - bottom-left:   x=margin, y=main_h-overlay_h-margin

    Args:
      logo_path: path ke file logo PNG (used untuk validation, bukan di-filter)
      logo_input_index: index input logo di FFmpeg cmd (mis. 2 untuk input ke-3 no-backsound,
                        3 atau 4 untuk with-backsound tergantung ducking)
      base_filter_output_label: label output dari video filter sebelumnya (mis. 'vsub' dari subtitle)
      final_output_label: label output final (mis. 'vout')
      position: salah satu dari LOGO_POSITIONS ('top-right' default)
      logo_size: ukuran logo dalam pixel (default 100, square)
      margin: margin dari pinggir video dalam pixel (default 20)
      opacity: 0.0-1.0, alpha multiply (1.0 = full opaque, 0.5 = subtle watermark)

    Returns:
      String filter overlay untuk di-chain ke filter_complex, atau None kalau logo invalid.
    """
    if not logo_path or not os.path.isfile(logo_path):
        return None

    # Validate position
    if position not in LOGO_POSITIONS:
        position = 'top-right'

    # Position → overlay x:y expressions
    if position == 'top-right':
        x_expr = f'main_w-overlay_w-{margin}'
        y_expr = f'{margin}'
    elif position == 'top-left':
        x_expr = f'{margin}'
        y_expr = f'{margin}'
    elif position == 'bottom-right':
        x_expr = f'main_w-overlay_w-{margin}'
        y_expr = f'main_h-overlay_h-{margin}'
    else:  # bottom-left
        x_expr = f'{margin}'
        y_expr = f'main_h-overlay_h-{margin}'

    # Clamp opacity 0.0-1.0
    opacity = max(0.0, min(1.0, float(opacity)))

    # colorchannelmixer=aa={opacity}: multiply alpha channel by opacity factor.
    #   aa=1.0 → full opaque (logo as-is)
    #   aa=0.5 → 50% transparent (subtle watermark)
    #   Hanya affects alpha channel, RGB tetap (preserve color fidelity).
    # Alternative: format=rgba,geq=r=r(X,Y):g=g(X,Y):b=b(X,Y):a=alpha(X,Y)*{opacity}
    #   tapi colorchannelmixer lebih simple + hardware-friendly.
    overlay_filter = (
        f'[{logo_input_index}:v]format=rgba,'
        f'scale={logo_size}:{logo_size},'
        f'colorchannelmixer=aa={opacity:.3f}[logo_input];'
        f'[{base_filter_output_label}][logo_input]overlay={x_expr}:{y_expr}[{final_output_label}]'
    )
    return overlay_filter


def prompt_logo():
    """Prompt user konfirmasi burn logo + pilih position/opacity/size.

    v0.4.3 NEW. Auto-detect logo PNG via find_logo_file().
    Kalau logo ditemukan → prompt konfirmasi burn + position (4 corner) + opacity (full/subtle).
    Kalau logo tidak ditemukan → skip (no logo, v0.4.2 behavior).

    Returns:
      Tuple (logo_path, position, opacity, logo_size):
        - logo_path: path ke logo PNG, atau None (no logo)
        - position: salah satu LOGO_POSITIONS
        - opacity: 0.0-1.0
        - logo_size: int pixel (default 100)
    """
    logo_path = find_logo_file()
    if not logo_path:
        print('  ℹ Tidak ada logo di default path')
        print('    Untuk burn logo, taruh file "logo.png" di ~/Dubbing/ atau HDD/input/audiobook/')
        return None, 'top-right', DEFAULT_LOGO_OPACITY, DEFAULT_LOGO_SIZE

    logo_size_kb = os.path.getsize(logo_path) / 1024
    print(f'  ✓ Logo ditemukan: {logo_path} ({logo_size_kb:.1f} KB)')

    # Confirm burn logo
    burn = questionary.confirm(
        'Burn logo ke video?',
        default=True,
    ).ask()
    if not burn:
        print(f'  ✓ Logo skip (no burn)')
        return None, 'top-right', DEFAULT_LOGO_OPACITY, DEFAULT_LOGO_SIZE

    # Pick position (4 corner)
    pos_choices = [
        'top-right (default) — kanan atas, konvensional watermark — REKOMENDASI',
        'top-left — kiri atas',
        'bottom-right — kanan bawah',
        'bottom-left — kiri bawah',
    ]
    selected_pos = questionary.select(
        'Logo position:',
        choices=pos_choices,
        default=pos_choices[0],
    ).ask()
    if not selected_pos:
        position = 'top-right'
    elif selected_pos.startswith('top-left'):
        position = 'top-left'
    elif selected_pos.startswith('bottom-right'):
        position = 'bottom-right'
    elif selected_pos.startswith('bottom-left'):
        position = 'bottom-left'
    else:
        position = 'top-right'

    # Pick opacity (full opaque vs subtle watermark)
    opacity_choices = [
        '100% (full opaque) — logo solid, jelas terlihat — REKOMENDASI untuk branding channel',
        '50% (subtle watermark) — logo semi-transparan, tidak mengganggu visual',
        '30% (very subtle) — hampir invisible, hanya hint branding',
    ]
    selected_op = questionary.select(
        'Logo opacity:',
        choices=opacity_choices,
        default=opacity_choices[0],
    ).ask()
    if not selected_op:
        opacity = 1.0
    elif selected_op.startswith('50%'):
        opacity = 0.5
    elif selected_op.startswith('30%'):
        opacity = 0.3
    else:
        opacity = 1.0

    print(f'  ✓ Logo: {os.path.basename(logo_path)} → {position}, opacity {opacity*100:.0f}%, '
          f'size {DEFAULT_LOGO_SIZE}px')
    return logo_path, position, opacity, DEFAULT_LOGO_SIZE


# ============================================================
# Main TUI
# ============================================================

def main():
    parser = argparse.ArgumentParser(description='Mix Audiobook TUI — audiobook MP4 generator (TUI #21)')
    parser.add_argument('--voice', default=DEFAULT_VOICE,
                        help=f'Supertonic voice code: F1-F5 (perempuan) atau M1-M5 (laki-laki), '
                             f'default {DEFAULT_VOICE}. Voice styles LANGUAGE-AGNOSTIC — semua 10 '
                             f'jalan untuk Indonesia (id). v0.5.1: kalau default → TUI prompt voice '
                             f'interaktif; pass eksplisit (mis. --voice F3) untuk skip prompt '
                             f'(non-interaktif / batch script). Hanya dipakai kalau --tts-engine=supertonic.')
    parser.add_argument('--tts-engine', default=DEFAULT_TTS_ENGINE,
                        choices=TTS_ENGINES,
                        help=f'TTS engine (default {DEFAULT_TTS_ENGINE}). '
                             f'supertonic=lokal deterministic, edge-tts=Microsoft Edge online.')
    parser.add_argument('--edge-voice', default=DEFAULT_EDGE_VOICE,
                        help=f'Edge TTS voice ID (default {DEFAULT_EDGE_VOICE}). '
                             f'Pilihan: id-ID-ArdiNeural/id-ID-GadisNeural/jv-ID-DimasNeural/jv-ID-SitiNeural.')
    parser.add_argument('--edge-rate', default=DEFAULT_EDGE_RATE,
                        help='Edge TTS rate (default +0pct). Contoh: +0pct, -10pct, +10pct '
                             '(gunakan tanda persen saat invoke, di sini ditulis pct untuk hindari '
                             'konflik format argparse).')
    parser.add_argument('--edge-pitch', default=DEFAULT_EDGE_PITCH,
                        help='Edge TTS pitch (default +0Hz). Contoh: +0Hz, -10Hz, +10Hz.')
    parser.add_argument('--no-burn-sub', action='store_true', help='Don\'t burn subtitle')
    parser.add_argument('--force-regen-srt', action='store_true', help='Force regenerate SRT from WAV')
    parser.add_argument('--force-regen-wav', action='store_true', help='Force regenerate WAV from text')
    parser.add_argument('--srt-cue-strategy', default=SRT_SPLIT_DEFAULT,
                        choices=SRT_SPLIT_STRATEGIES,
                        help=f'SRT cue split strategy (default {SRT_SPLIT_DEFAULT}). '
                             f'Fix subtitle memenuhi layar: default=whisper segment (panjang), '
                             f'word_1=1 kata, word_3=max 3 kata, word_4=max 4 kata, '
                             f'sentence=max 1 kalimat per cue.')
    args = parser.parse_args()

    clear_screen()
    print_banner()
    print('📋 Mode: Audiobook MP4 generator (text/WAV + thumbnail → MP4 + static image + subtitle + logo)')
    print('   Navigasi: ↑↓ arrow keys, Enter konfirmasi, Ctrl+C batal')
    print()

    if not ensure_hdd():
        sys.exit(1)
    os.makedirs(AUDIOBOOK_INPUT_DIR, exist_ok=True)

    # Step 1: judul
    print('▶ Step 1/5: Pilih judul audiobook')
    juduls = find_audiobook_judul()
    if juduls:
        judul = questionary.select(
            f'Judul (ditemukan {len(juduls)} di {AUDIOBOOK_INPUT_DIR}):',
            choices=juduls + ['[Ketik nama baru]'],
            default=juduls[0],
        ).ask()
        if judul == '[Ketik nama baru]':
            judul = questionary.text('Nama judul:').ask()
    else:
        judul = questionary.text(f'Tidak ada judul di {AUDIOBOOK_INPUT_DIR}. Ketik nama:').ask()
    if not judul:
        sys.exit(1)
    judul_dir = os.path.join(str(AUDIOBOOK_INPUT_DIR), judul)
    os.makedirs(judul_dir, exist_ok=True)
    print(f'  ✓ {judul}')
    print()

    # Step 2: season
    print('▶ Step 2/5: Pilih season')
    seasons = find_seasons(judul_dir)
    if seasons:
        season = questionary.select(
            f'Season (ditemukan {len(seasons)}):',
            choices=seasons + ['[Ketik nama baru, mis. season-1]'],
            default=seasons[0],
        ).ask()
        if season == '[Ketik nama baru, mis. season-1]':
            season = questionary.text('Nama season:', default='season-1').ask()
    else:
        season = questionary.text('Nama season:', default='season-1').ask()
    if not season:
        sys.exit(1)
    season_dir = os.path.join(judul_dir, season)
    os.makedirs(season_dir, exist_ok=True)
    print(f'  ✓ {season}')
    print()

    # Step 3: bab scope
    print('▶ Step 3/5: Pilih bab')
    babs = find_babs(season_dir)
    if not babs:
        print(f'❌ Tidak ada bab di {season_dir}')
        print('   Taruh file per bab: {stem}.txt/.md + {stem}.jpg + (optional .wav/.srt)')
        print('   Contoh: S1_B001.txt + S1_B001.jpg')
        sys.exit(1)
    scope = questionary.select(
        f'Bab scope ({len(babs)} bab ditemukan):',
        choices=[
            f'Batch semua bab ({len(babs)})',
            'Pilih range bab (mis. 1-5)',
            'Pilih bab tunggal',
        ],
        default=f'Batch semua bab ({len(babs)})',
    ).ask()
    if scope.startswith('Batch'):
        selected = babs
    elif scope.startswith('Pilih range'):
        selected = prompt_bab_range(babs)
    else:
        bab = questionary.select('Pilih bab:', choices=babs, default=babs[0]).ask()
        selected = [bab]
    preview = ', '.join(selected[:3]) + ('...' if len(selected) > 3 else '')
    print(f'  ✓ {len(selected)} bab: {preview}')
    print()

    # Step 4: options
    print('▶ Step 4/5: Options')
    voice = args.voice or DEFAULT_VOICE
    burn_sub = not args.no_burn_sub

    # v0.5.0: TTS engine selection — supertonic (existing) atau edge-tts (NEW).
    # CLI args bisa override (non-interaktif mode). Kalau default → TUI prompt.
    print('  ── TTS engine (v0.5 NEW) ──')
    if args.tts_engine == DEFAULT_TTS_ENGINE:
        tts_engine = prompt_tts_engine()
    else:
        tts_engine = args.tts_engine
        print(f'  ✓ Engine (dari --tts-engine): {tts_engine}')

    edge_voice = args.edge_voice
    edge_rate = args.edge_rate
    edge_pitch = args.edge_pitch
    if tts_engine == TTS_ENGINE_EDGE:
        # Cek edge_tts available sebelum prompt detail (fail fast, bukan setelah user input semua).
        try:
            import edge_tts  # noqa: F401
        except ImportError:
            print(f'  ❌ edge-tts module tidak terinstall. Install: pip install edge-tts')
            print(f'     Fallback ke engine supertonic (v0.4.8 behavior).')
            tts_engine = TTS_ENGINE_SUPERTONIC
        else:
            # Kalau CLI default → TUI prompt voice/rate/pitch.
            if args.edge_voice == DEFAULT_EDGE_VOICE:
                edge_voice = prompt_edge_voice()
            else:
                print(f'  ✓ Voice (dari --edge-voice): {edge_voice}')
            if args.edge_rate == DEFAULT_EDGE_RATE:
                edge_rate = prompt_edge_rate()
            else:
                print(f'  ✓ Rate (dari --edge-rate): {edge_rate}')
            if args.edge_pitch == DEFAULT_EDGE_PITCH:
                edge_pitch = prompt_edge_pitch()
            else:
                print(f'  ✓ Pitch (dari --edge-pitch): {edge_pitch}')
            print(f'  ✓ Engine  : edge-tts')
            print(f'    Voice   : {edge_voice}')
            print(f'    Rate    : {edge_rate}')
            print(f'    Pitch   : {edge_pitch}')
    else:
        # v0.5.1: Supertonic voice picker (10 voice — F1-F5 perempuan, M1-M5 laki).
        # Mirror edge-tts flow: kalau CLI default (--voice=M5) → TUI prompt voice;
        # kalau user pass --voice F3 eksplisit → pakai F3, skip prompt.
        # Konsisten dengan args.edge_voice == DEFAULT_EDGE_VOICE check di atas.
        if args.voice == DEFAULT_VOICE:
            voice = prompt_supertonic_voice()
        else:
            print(f'  ✓ Voice (dari --voice): {voice}')
        gender = 'perempuan' if voice.startswith('F') else 'laki-laki'
        print(f'  ✓ Engine  : supertonic (voice {voice} — {gender})')
    print()

    # v0.5.3: SRT cue strategy — split cue panjang → pendek (fix subtitle memenuhi layar).
    if args.srt_cue_strategy == SRT_SPLIT_DEFAULT:
        srt_cue_strategy = prompt_srt_cue_strategy()
    else:
        srt_cue_strategy = args.srt_cue_strategy
        print(f'  ✓ SRT cue strategy (dari --srt-cue-strategy): {srt_cue_strategy}')
    print()

    print(f'  Visual       : static image (no Ken Burns, v0.4.1)')
    print(f'  Burn subtitle: {"ON" if burn_sub else "OFF"}')
    print(f'  Force SRT    : {"YES" if args.force_regen_srt else "no"}')
    print(f'  Force WAV    : {"YES" if args.force_regen_wav else "no"}')
    print()

    # v0.4: Backsound music prompt + duck level prompt
    print('  ── Backsound music (v0.4 NEW) ──')
    backsound_path, backsound_label = prompt_backsound()
    backsound_mode = DEFAULT_BACKSOUND_MODE
    constant_level_db = DEFAULT_CONSTANT_LEVEL_DB
    duck_level_db = DEFAULT_DUCK_LEVEL_DB
    duck_fade_ms = DEFAULT_DUCK_FADE_MS
    if backsound_path:
        print(f'  ✓ Backsound : {backsound_label}')
        print(f'    Path      : {backsound_path}')
        backsound_mode = prompt_backsound_mode()
        if backsound_mode == BACKSOUND_MODE_CONSTANT:
            constant_level_db = prompt_constant_level()
            print(f'  ✓ Mode      : constant — music stabil -{constant_level_db} dB '
                  f'(~{db_to_amplitude(-constant_level_db)*100:.1f}% volume)')
        else:
            duck_level_db = prompt_duck_level()
            print(f'  ✓ Duck level: -{duck_level_db} dB saat cue '
                  f'(music ~{db_to_amplitude(-duck_level_db)*100:.1f}% volume)')
            duck_fade_ms = prompt_duck_fade_ms()
            print(f'  ✓ Duck fade : {duck_fade_ms}ms (cosine S-curve)')
    else:
        print(f'  ✓ Backsound : no (v0.3 behavior)')

    # v0.4.3: Logo overlay (auto-detect PNG, prompt position + opacity)
    print()
    print('  ── Logo overlay (v0.4.3 NEW) ──')
    logo_path, logo_position, logo_opacity, logo_size = prompt_logo()
    print()

    # Step 5: output + confirm
    print('▶ Step 5/5: Output + konfirmasi')
    output_dir = os.path.join(str(AUDIOBOOK_DIR), judul, season)
    os.makedirs(output_dir, exist_ok=True)
    print(f'  Output: {output_dir}')
    print()

    print('═' * 64)
    print('📋 Ringkasan:')
    print('═' * 64)
    print(f'  Judul   : {judul}')
    print(f'  Season  : {season}')
    print(f'  Bab     : {len(selected)} ({preview})')
    if tts_engine == TTS_ENGINE_EDGE:
        print(f'  Engine  : edge-tts (v0.5 NEW) — Microsoft Edge online')
        print(f'    Voice : {edge_voice}')
        print(f'    Rate  : {edge_rate}')
        print(f'    Pitch : {edge_pitch}')
    else:
        gender = 'perempuan' if voice.startswith('F') else 'laki-laki'
        print(f'  Engine  : supertonic — voice {voice} ({gender}, 10 voice tersedia v0.5.1)')
    print(f'  Visual  : static image (no Ken Burns, v0.4.1) — thumbnail as album cover')
    print(f'  Subtitle: {"burn (libass)" if burn_sub else "no burn"}')
    print(f'  Audio   : loudnorm {LUFS_TARGET} LUFS (YouTube target), AAC 192k 48kHz stereo')
    if backsound_path:
        if backsound_mode == BACKSOUND_MODE_CONSTANT:
            constant_pct = db_to_amplitude(-constant_level_db) * 100
            print(f'  Backsound: {backsound_label} (looped, constant mode)')
            print(f'    Level  : -{constant_level_db} dB stabil (~{constant_pct:.1f}% volume)')
            print(f'    Fade   : intro {BACKSOUND_INTRO_FADE_S}s + outro {BACKSOUND_OUTRO_FADE_S}s')
        else:
            duck_pct = db_to_amplitude(-duck_level_db) * 100
            print(f'  Backsound: {backsound_label} (looped, ducking mode)')
            print(f'    Duck   : -{duck_level_db} dB saat cue (~{duck_pct:.1f}% music volume)')
            print(f'    Fade   : intro {BACKSOUND_INTRO_FADE_S}s + outro {BACKSOUND_OUTRO_FADE_S}s '
                  f'+ cue {duck_fade_ms}ms (cosine S-curve)')
    else:
        print(f'  Backsound: no (v0.3 behavior)')
    if logo_path:
        print(f'  Logo    : {os.path.basename(logo_path)} → {logo_position}, '
              f'opacity {logo_opacity*100:.0f}%, size {logo_size}px (v0.4.3)')
    else:
        print(f'  Logo    : no')
    print(f'  Output  : {output_dir}')
    print('═' * 64)
    print()
    print('⚠ Mode auto-detect per bab:')
    if tts_engine == TTS_ENGINE_EDGE:
        print(f'  A = .txt/.md ada (→ edge-tts WAV → whisper SRT → render)')
    else:
        print(f'  A = .txt/.md ada (→ supertonic WAV → whisper SRT → render)')
    print('  B = .wav ada, .srt absent (→ whisper SRT → render)')
    print('  C = .wav + .srt ada (→ langsung render)')
    print('  Thumbnail .jpg/.png wajib per bab. Resolution auto-detect dari aspect.')
    if backsound_path:
        if backsound_mode == BACKSOUND_MODE_CONSTANT:
            print(f'  Backsound: constant -{constant_level_db} dB sepanjang video.')
        else:
            print('  Backsound: SRT-driven ducking (fallback constant kalau SRT absent).')
    if logo_path:
        print(f'  Logo: PNG auto-detect → burn ke {logo_position} corner (opacity {logo_opacity*100:.0f}%).')
    print()

    if not questionary.confirm('Lanjut render?', default=True).ask():
        print('Batal.')
        sys.exit(0)

    # process
    ok_count = 0
    fail_count = 0
    start = time.time()
    for stem in selected:
        try:
            if process_bab(stem, season_dir, output_dir, voice, burn_sub,
                           args.force_regen_srt, args.force_regen_wav,
                           backsound_path=backsound_path, duck_level_db=duck_level_db,
                           duck_fade_ms=duck_fade_ms,
                           backsound_mode=backsound_mode,
                           constant_level_db=constant_level_db,
                           logo_path=logo_path, logo_position=logo_position,
                           logo_opacity=logo_opacity, logo_size=logo_size,
                           tts_engine=tts_engine,
                           edge_voice=edge_voice, edge_rate=edge_rate,
                           edge_pitch=edge_pitch,
                           srt_cue_strategy=srt_cue_strategy):
                ok_count += 1
            else:
                fail_count += 1
        except KeyboardInterrupt:
            print('\n⚠ Dihentikan user')
            break
        except Exception as e:
            print(f'\n⚠ {stem} error: {e}')
            fail_count += 1

    elapsed = time.time() - start
    print()
    print('═' * 64)
    print(f'✅ SELESAI: {ok_count} ok / {fail_count} fail / {len(selected)} total ({format_duration(elapsed)})')
    print(f'   Output: {output_dir}')
    print('═' * 64)

    # v0.5.0: Cleanup Edge TTS cache (mirror edge-tts-tui SRT mode behavior).
    # Cache persistent untuk resume support — tapi setelah WAV final jadi + render selesai,
    # cache gak berguna lagi (Mode C pakai WAV existing di run berikutnya).
    # Default Yes kalau 100% sukses (gak butuh resume), No kalau ada fail (bisa resume chunk yg gagal).
    if tts_engine == TTS_ENGINE_EDGE:
        edge_cache_root = os.path.join(season_dir, '.edge-cache')
        cache_subdirs = []
        cache_total_size = 0
        cache_file_count = 0
        if os.path.isdir(edge_cache_root):
            for sub in os.listdir(edge_cache_root):
                sub_path = os.path.join(edge_cache_root, sub)
                if not os.path.isdir(sub_path):
                    continue
                # Hanya cleanup cache untuk bab yg dipilih di run ini (jangan sentuh bab lain)
                if sub not in selected:
                    continue
                sub_files = [f for f in os.listdir(sub_path) if f.endswith('.mp3')]
                if not sub_files:
                    continue
                sub_size = sum(os.path.getsize(os.path.join(sub_path, f)) for f in sub_files)
                cache_subdirs.append((sub_path, len(sub_files), sub_size))
                cache_file_count += len(sub_files)
                cache_total_size += sub_size
        if cache_subdirs:
            cleanup_default = (fail_count == 0 and ok_count > 0)
            resume_hint = '' if cleanup_default else ' (gak hapus = bisa resume chunk yg gagal)'
            print()
            print(f'🗑  Edge TTS cache: {cache_file_count} MP3, {cache_total_size / 1024 / 1024:.1f} MB '
                  f'di {len(cache_subdirs)} bab')
            if questionary.confirm(f'Hapus edge-tts cache?{resume_hint}', default=cleanup_default).ask():
                import shutil as _shutil
                for sub_path, _, _ in cache_subdirs:
                    try:
                        _shutil.rmtree(sub_path)
                    except OSError as e:
                        print(f'  ⚠ Gagal hapus {sub_path}: {e}')
                # Hapus parent .edge-cache dir kalau kosong
                try:
                    if os.path.isdir(edge_cache_root) and not os.listdir(edge_cache_root):
                        os.rmdir(edge_cache_root)
                except OSError:
                    pass
                print(f'  ✓ Cache dihapus ({cache_total_size / 1024 / 1024:.1f} MB freed)')
            else:
                print(f'  Cache disimpan: {edge_cache_root}')
                print(f'  Kalau re-run bab yg sama + text sama → cache dipakai (skip TTS generate)')
        else:
            print(f'  ℹ Edge TTS cache kosong (tidak ada MP3 di {edge_cache_root})')

    print()
    print('🎬 Langkah berikutnya:')
    print(f'   1. Preview MP4 di {output_dir}')
    print(f'   2. Upload ke YouTube (audiobook vertical, HP-friendly)')


if __name__ == '__main__':
    main()
