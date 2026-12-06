# SaM — One-Dimensional Kinematics (video project)

## Who you are working with

The user creates **SaM — "Science and Maths"** (tagline: *Science and Maths for everyone*), a YouTube
channel of long-form, 3Blue1Brown-style lessons for **SSC/HSC students preparing for competitive exams**
(JEE-style problems; Bangladeshi context, e.g. Dhaka–Cumilla). They write the source notes (A1–A7 for
this video), review renders, and ask for revisions. Treat them as the author: they decide content; you
build, verify and report.

**How we work**
- Go step by step and report each result (what ran, what passed, what didn't) before moving on.
- **Ask before installing heavy system software** (e.g. MiKTeX) and before anything that overwrites
  finished deliverables (`tools/build.py stitch` rewrites `output/`).
- Verify, don't assume: run the checks below and compare against the previous render where possible.
- A byte-exact backup of the original cloud project (`Kinematics_Project_full.zip`, checksums in
  `MANIFEST.sha256`) is kept offline.

## The project

Final cut (rebuilt locally on 2026-12-04): **2:00:25**, 1920×1080, 30 fps, **64 scenes**, 504 narration
lines (~16,200 words), 64 YouTube chapters, narration −16 LUFS with an original music bed ducked
underneath. See `README.md` for deliverables and `docs/corrections.md` for every fix made to the notes.

| Path | What |
|---|---|
| `manim/p1_intro.py` … `manim/p9_conclusion.py` | One file per phase; the narration script lives inside the scenes |
| `manim/common.py` | Style kit, `NarratedScene` base class, narration sync (`with self.say(...)`), motion rig |
| `manim/order.py` | Scene order (`ORDER`) and YouTube chapter titles (`CHAPTERS`) |
| `tools/build.py` | `render` / `stitch` / `docs` pipeline; `tools/tts.py` voice; `tools/music.py` music |
| `tests/verify_exercises.py` | SymPy checks of every equation and number (55 checks) |
| `tests/verify_audio.py` | Checks every narration line is audible in the render |
| `build/audio/` | Cached narration WAVs (517); `recordings/<line_id>.wav` overrides them |
| `output/` | Final MP4 (with music), voice-only MP4, merged `.srt` |

Reusable brand kit for **new** videos: `channel_base.py` (`BrandScene`, `BrandThreeDScene`; same
values as `common.py`). Full style guide: `channel_style_guide.md` (summarised below).

## The 9-phase structure

Every lesson opens with a **cold open** (curiosity-gap puzzle + *Pause & Try*, answer withheld), the
**logo greeting**, then a **roadmap** with the 9-node phase chain. Each phase starts with
`section_card(n, title, subtitle)` and ends with `clear()`.

Two names per phase: the short label in the top-right corner and the phase chain (`PHASES` in
`common.py`), and the title on the phase's section card.

| # | Label (`PHASES`) | Section-card title | File | Scenes | Content in this video |
|---|---|---|---|---|---|
| 1 | Introductory | Introductory | `p1_intro.py` | 10 | Hook (45 km/h trap), roadmap, mechanics, kinematics vs kinetics, rest/motion, point mass, particle, rigid body, motion types |
| 2 | Restrictions | Foundational Core | `p2_restrictions.py` | 3 | The three restrictions of 1D kinematics, why they exist, real world |
| 3 | Math Preliminary | Mathematical Preliminary | `p3_math.py` | 8 | ∀/∃, coordinates, vectors, triangle inequality, reference frames, position vector, Wavy Curve Method |
| 4 | Terminology | Motion Terminology | `p4_terminology.py` | 11 | Distance, displacement, graph tests, speed, instantaneous, velocity, acceleration, speeding up, trajectory |
| 5 | Equations | Equations of Motion | `p5_equations.py` | 11 | Sign convention; algebraic, calculus and graphical derivations; ⟨v⟩ = (u+v)/2; corollaries; units; history; a = v dv/dx; proportionality |
| 6 | Graphs | Describing Motion with Graphs | `p6_graphs.py` | 6 | Uniform velocity; uniform-acceleration cases A–D; gallery |
| 7 | Observations | Observations | `p7_observations.py` | 3 | Slopes & turning points, signed areas, surprises |
| 8 | Exercises | Exercises | `p8_exercises.py` | 10 | Intro + 9 original exercises, easy → hard |
| 9 | Conclusion | Conclusion | `p9_conclusion.py` | 2 | Formula gist, shortcuts & cautions; closing, "Next video" card, end card |

**Inside a phase, each concept follows this order:** definition card → properties (one bullet per
spoken sentence) → `DIM` dimension badge → proof → worked examples (easy → hard) → *Pause & Try*
(5–8 s countdown) → reveal (✓ `GOOD`, ✗ `ACC`). The hook's answer is given on screen before the end card.

## Plugins / MCP servers

| Server | Status | Notes |
|---|---|---|
| **ElevenLabs** | **claude.ai connector** (connected 2026-12-04; voice and speech tools only) | **Free tier: 10,000 characters/month**, about 11 min of narration; the Kinematics narration was about 95k characters. `creative_generate_speech` spends credits: get an `estimate_only` price and the user's OK first, and never retry by calling it again. Save narration as `recordings/<line_id>.wav` (IDs in `docs/recording_sheet.csv`), then re-render; scenes re-time themselves to the audio. **No API key in files.** The direct hosted server (`https://api.elevenlabs.io/v1/mcp` in `.mcp.json`) was removed because ElevenLabs' server sends malformed chunked HTTP/1.1 responses, so Claude Code's `/mcp` sign-in fails with `InvalidHTTPResponse`. Re-test: `curl.exe -sS -D - -H "MCP-Protocol-Version: 2025-06-18" https://api.elevenlabs.io/.well-known/oauth-protected-resource`; healthy is a `Content-Length` header and no curl error. |
| **Chalkcast** | Installed in `.mcp.json` (stdio via `uvx`) | Source: `github.com/FredMichel/chalkcast` (MIT, alpha), pinned to commit `082b28a` through GitHub's archive tarball (Git isn't installed). It runs `--offline` from uv's cache, starting in about 15–19 s; to update, change the SHA and run it once without `--offline`. Drafts, renders and checks Manim scenes, but in its **own** themes (green "chalkboard" by default), not SaM's, so it's for drafting and layout checks; final scenes use `manim/common.py`. Creates `.chalkcast/` in the project root. |
| **GeoGebra, Stem, SciCompute** | **Parked** (user decision, 2026-12-04) | Not used in the previous videos. If a future video needs one, install it without asking first, but read its source before installing. Stem and SciCompute weren't found anywhere, so pick an equivalent and say which. GeoGebra community servers need Node.js (not installed; ask before installing it). |

Also available as claude.ai connectors: Wolfram (useful for checking maths), Mathify, Claude Docs.

## Typography rules (from `channel_style_guide.md`)

- **SI typography:** quantities *italic* (*v*, *t*); unit symbols upright (m, s, km h⁻¹); the
  differential **d upright** (`\dd`). Dimensions upright **sans-serif** per ISO 80000 (`\dL \dT \dM`,
  `\dimof{v}`). Write **km h⁻¹ / mile h⁻¹, never "kph"/"mph"**.
- Units via **siunitx v3** with `per-mode=power` (m s⁻¹), thin space between units,
  `retain-explicit-plus` (+8 m keeps its +): `\qty{20}{m.s^{-1}}`, `\si{km.h^{-1}}`.
- **Vectors** take the arrow accent (`\vec v`); **averages** use angle brackets `\avg{v}` — never an
  overbar for "average".
- One letter, one meaning: distance *d*, position r⃗ / *x*, displacement Δr⃗ / *s*. Don't reuse a
  letter (e.g. no *r* for distance, no *d* for retardation).
- Fonts: Computer Modern for equations and prose (`M(...)`, `T(...)`, `para`, bold `B(...)`); section
  numbers "01"–"09" in DejaVu Sans Bold 150 `BRAND`; thumbnails in CM Sans Bold.
- Sizes: body 30 (26–32), equations 40 (key results 44–48), scene heading 40 bold, small labels
  22–28, **minimum 18 anywhere**.
- **Colour = meaning, fixed across videos:** position `POS #58C4DD`, velocity `VEL #83C167`,
  acceleration `ACC #FC6255`, distance/path/particle `DIST #FFC83D` (also the main highlight), time
  `TIM #C59BFF`. Feedback: correct `GOOD #6BCB77`, wrong/myth `ACC`, caution `WARN #FF9F43`.
  Background `BG #0D1322`, cards `PANEL #16203A` (0.92), text `INK #EEF1F6`, secondary `MUTED #93A0B8`,
  structure `FAINT #3A4766`, brand `BRAND #4C8DF6`. A new quantity gets its own colour, never reused.
- Layout: about 6 main elements at once; text ≥ 0.5 units from edges; heading top-left with `BRAND`
  underline; phase label top-right; end card's right half (x ≥ 960 px) left empty for YouTube.
- Timing: every animation sits inside `with self.say("…"):`; the scene waits for the line + 0.4 s.
  Sub-scenes end with `clear()` (0.7 s fade + 0.2 s); **no hard cuts, no crossfades**.

## Rigor rules

- **Every equation and number is checked by `tests/verify_exercises.py` before rendering.**
- Derivations are honest: `a = v dv/dx` is the **chain rule, stated with its condition** (v is a
  function of x) — nothing is "cancelled". v² = u² + 2as is derived from d(v² − 2ax)/dt = 0, which
  holds **through turning points**.
- Keep **average and instantaneous** separate: Δv/Δt = dv/dt only for uniform motion.
- ⟨ ⟩ is a **time-weighted** average (total change ÷ total time), equal to the arithmetic mean only
  for equal time intervals.
- **Retardation means slowing down** (a⃗·v⃗ < 0); negative *a* alone does not mean slowing down
  (d(v²)/dt = 2v⃗·a⃗). Speed can be zero and can decrease; distance never decreases.
- The slope of x–t **is** the velocity (its sign gives the direction). With a non-zero intercept use
  x = x₀ + ut + ½at² — the intercept is the initial position.
- Flag **dimensional cautions** (the nth-second formula hides a factor of 1 s).
- Exact definitions stay exact: 1 ft = 0.3048 m **exactly**; 1 mile h⁻¹ = 1.609344 km h⁻¹ exactly.
- Logic is explained, not dropped: ∀ and ∃ get a plain-English introduction ("not for all" = "there
  exists … not").
- Exercises are **original**, written *in the style of* JEE / Resnick–Halliday / Physics Galaxy /
  Udvash — never copied (copyright). When the notes are wrong, fix them in the video and log the
  change in `docs/corrections.md`.

## Narration conventions

Formal, clear, measured; **British spelling** (metre, idealised). Numbers spoken as words; acronyms
spelled out in speech ("S S C") but kept on screen; no "e.g." aloud. Placeholder voice: Kokoro
`bm_george`, speed 0.92, `en-gb` (~149 wpm). Subtitle cues ≤ 84 characters.

## Commands (Windows, run from this folder; don't use `Activate.ps1`)

```powershell
.venv\Scripts\python tools\build.py render -q l --only P5_04_Graphical   # 480p draft of one scene
.venv\Scripts\python tools\build.py render -q h -j 1                     # all scenes, 1080p30 (~9.7 h here)
.venv\Scripts\python tools\build.py stitch -q h                          # final MP4s + srt + chapters (~50 min)
.venv\Scripts\python tools\build.py docs                                 # narration script + recording sheet
.venv\Scripts\python tests\verify_exercises.py
.venv\Scripts\python tests\verify_audio.py h
.venv\Scripts\manim.exe -c manim.cfg -pql manim\p1_intro.py P1_01_Hook  # direct Manim run
```

## This PC (setup done 2026-12-04)

- Windows 11; Python 3.12.10 in `.venv` (Manim CE 0.22.1, same as the cloud render); FFmpeg 9.1;
  MiKTeX 25.12 with **auto-install of missing packages on**. All installed per-user via winget.
- **Use `-j 1`**: this is a low-end machine (2 cores, often little free memory), and each scene
  render needs ~520 MB. A new MiKTeX package triggers a one-off slow format rebuild (minutes).
- **Network stalls for 60 s+ at times**, and the antivirus scans heavily: plain `pip install` fails
  mid-download. Working method: resolve with PyPI's JSON API, download with resumable
  `curl.exe -C -`, check SHA-256, then `pip install --no-index --find-links <dir>`.
- The cloud ran Python 3.13+ on Linux. Windows fixes already in the code: UTF-8 file I/O in
  `build.py` / `common.py` / `verify_audio.py`, Manim run via `sys.executable -m manim`, TTS model
  dir `%USERPROFILE%\.tts-models`, `inspect.cleandoc` for scene docstrings. Generated text files are
  written with CRLF line endings here (the cloud used LF) — content is identical.
- DejaVu Sans (section numbers) is **not installed** here; Pango substitutes a font. On 2026-12-04
  the "01" card measured the same as the cloud render (SSIM 0.997), so no visible difference.
  Install DejaVu fonts if a future video depends on that font's own glyphs.
- If `latex` or `ffmpeg` isn't found from a session, the app was started before they were
  installed: restart the Claude app.
- **The antivirus intercepts all HTTPS.** Every site presents the antivirus's own root certificate,
  which is in the Windows trust store. Tools with their own certificate list fail with `UnknownIssuer`:
  give them the system store (uv: `UV_SYSTEM_CERTS=1`).
- **uv 0.13.12** is installed per-user via `winget install --id astral-sh.uv -e --source winget --scope user`
  (`--source winget` avoids the msstore agreement prompt). `uvx.exe` is in
  `%LOCALAPPDATA%\Microsoft\WinGet\Packages\astral-sh.uv_Microsoft.Winget.Source_8wekyb3d8bbwe\`,
  not `WinGet\Links`. Git and Node.js are **not** installed.
- **MCP startup timeout is 2 min** (`MCP_TIMEOUT=120000` in `~/.claude/settings.json` `env` and as a
  Windows user variable), because stdio servers start slowly on this PC.
- **Always use `.venv\Scripts\python`.** A system Python 3.12.10 is installed at
  `%LOCALAPPDATA%\Programs\Python\Python312` (the `.venv` was built from it), but it has **no Manim**.
  Depending on PATH order, plain `python` is either that or the Store stub. From this folder, plain
  `python -c "import manim"` picks up the scenes folder `manim/` (a namespace package) and fails with
  "no attribute `__version__`". `manim checkhealth` reports "not on PATH" unless `.venv\Scripts` is
  prepended. That's expected.
- The `claude` CLI isn't on PATH. The desktop app's copy is at
  `%LOCALAPPDATA%\Claude-Data\claude_<id>\claude-code\<version>\<hash>\claude.exe`; the path
  changes on update, so find it from the running `claude.exe` process. Use it for `claude mcp list`.
