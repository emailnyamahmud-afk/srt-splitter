#!/usr/bin/env python3
"""update-docs-krama-tui.py — Update 4 docs utk TUI #22 krama-tui (rule #7)."""
import re
from pathlib import Path

REPO = Path(__file__).parent.parent

ROW_22_AGENTS = "| 22 | **krama-tui v1.0** (konversi SRT Jawa ngoko→krama via jv.wiktionary.json + tambah kosakata manual, timestamps preserve, OVERRIDE+EXCLUDE anti-salah-makna) | ⚠ UNTESTED (sandbox test 25/25 OK 19 Dec 2026, belum diuji di Mac) |"
ROW_22_RULES = "| 22 | krama-tui v1.0 | ⚠ UNTESTED (konversi SRT Jawa ngoko→krama + tambah kosakata manual; sandbox 25/25 OK 19 Dec 2026) |"
ROW_22_README = "| 22 | krama-tui.py v1.0 | Konversi SRT Jawa ngoko→krama (pasangan ngoko-krama jv.wiktionary.json = SOURCE OF TRUTH, timestamps preserve, laporan .md) + tambah kosakata manual ke JSON | ⚠ UNTESTED (sandbox test 25/25 OK 19 Dec 2026) |"
ROW_22_SCRIPTS = "| 22 | krama-tui.py v1.0 (konversi SRT Jawa ngoko→krama + tambah kosakata, timestamps preserve) | ⚠ UNTESTED (sandbox 25/25 OK 19 Dec 2026) |"


def insert_after_row21(text, new_row):
    """Insert new_row setelah baris tabel yg mulai dgn '| 21 |'."""
    lines = text.split('\n')
    idx = next(i for i, l in enumerate(lines) if l.startswith('| 21 |'))
    lines.insert(idx + 1, new_row)
    return '\n'.join(lines)


def patch(path, edits):
    p = REPO / path
    s = p.read_text(encoding='utf-8')
    for old, new in edits:
        assert old in s, f'{path}: anchor gak ketemu: {old[:60]!r}'
        s = s.replace(old, new, 1)
    p.write_text(s, encoding='utf-8')
    print(f'✓ {path}')


# ---------- AGENTS.md ----------
s_agents = (REPO / 'AGENTS.md').read_text(encoding='utf-8')
s_agents = s_agents.replace('## 21 TUI', '## 22 TUI', 1)
s_agents = insert_after_row21(s_agents, ROW_22_AGENTS)
(REPO / 'AGENTS.md').write_text(s_agents, encoding='utf-8')
patch('AGENTS.md', [
    ('├── scripts/                           # Python TUI (18 TUI) — DIDOWNLOAD USER ke ~/Dubbing/',
     '├── scripts/                           # Python TUI (22 TUI) — DIDOWNLOAD USER ke ~/Dubbing/'),
    ('- Jangan amnesia: ada **21 TUI** (#1-#21). Baca `git ls-tree origin/main scripts/` untuk verifikasi sebelum pilih nomor TUI baru',
     '- Jangan amnesia: ada **22 TUI** (#1-#22). Baca `git ls-tree origin/main scripts/` untuk verifikasi sebelum pilih nomor TUI baru\n'
     '- TUI #22 = krama-tui v1.0 (konversi SRT Jawa ngoko→krama via pasangan jv.wiktionary.json + tambah kosakata manual; NO krama karangan AI; core di-embed dari convert-srt-ngoko-krama.py; output {base}-krama.srt + laporan .md; sandbox test 25/25 OK 19 Dec 2026, pending user Mac test)'),
    ('yt-dlp v6.6.1 → srt-editor v1.0.1 → gemini-tts-tui v1.1 SRT mode (JV) → mix-tui v3.11',
     'yt-dlp v6.6.1 → krama-tui #22 (SRT jw ngoko→krama) → gemini-tts-tui v1.1 SRT mode (JV) → mix-tui v3.11\nyt-dlp v6.6.1 → srt-editor v1.0.1 → gemini-tts-tui v1.1 SRT mode (JV) → mix-tui v3.11  (tanpa krama, langsung ngoko)'),
])

# ---------- PROJECT_RULES.md ----------
s_rules = (REPO / 'PROJECT_RULES.md').read_text(encoding='utf-8')
s_rules = s_rules.replace('## 21 TUI', '## 22 TUI', 1)
s_rules = insert_after_row21(s_rules, ROW_22_RULES)
(REPO / 'PROJECT_RULES.md').write_text(s_rules, encoding='utf-8')
print('✓ PROJECT_RULES.md')

# ---------- README.md (root) ----------
s_readme = (REPO / 'README.md').read_text(encoding='utf-8')
s_readme = s_readme.replace('## 21 TUI', '## 22 TUI', 1)
s_readme = insert_after_row21(s_readme, ROW_22_README)
(REPO / 'README.md').write_text(s_readme, encoding='utf-8')
print('✓ README.md')

# ---------- scripts/README.md ----------
s_scripts = (REPO / 'scripts' / 'README.md').read_text(encoding='utf-8')
s_scripts = s_scripts.replace('## 21 TUI', '## 22 TUI', 1)
s_scripts = insert_after_row21(s_scripts, ROW_22_SCRIPTS)
(REPO / 'scripts' / 'README.md').write_text(s_scripts, encoding='utf-8')
patch('scripts/README.md', [
    ('| convert-srt-ngoko-krama.py | — | CLI konversi SRT Jawa ngoko→krama pakai pasangan jv.wiktionary.json (SOURCE OF TRUTH, override sens-matched + EXCLUDE salah-makna, timestamps preserve) | — |',
     '| convert-srt-ngoko-krama.py | — | CLI konversi SRT Jawa ngoko→krama (core di-embed di krama-tui #22 — TUI versi user-facing) | — |\n| krama-tui.py v1.0 | 22 | TUI konversi SRT Jawa ngoko→krama + tambah kosakata manual + cek coverage + info kamus | — (output sebelah input) |'),
])

print('\nSemua docs updated.')
