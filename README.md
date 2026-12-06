# SaM Channel Kit

The visual identity and working rules behind **SaM: Science and Maths** (*Science and Maths for
everyone*). SaM is a YouTube channel of long-form, 3Blue1Brown-style lessons for SSC and HSC students
preparing for competitive exams.

Both files in this repository come from the channel's first video, **One-Dimensional Kinematics**
(2 h 0 min, 64 scenes, 1080p30), and are meant to be reused for every video that follows.

| File | What it is |
|---|---|
| [`channel_base.py`](channel_base.py) | The SaM look as a reusable [Manim](https://www.manim.community/) base scene: colours, fonts, timings, section cards, the *Pause & Try* countdown, the logo greeting, the end card and the music bed. |
| [`CLAUDE.md`](CLAUDE.md) | The project instructions that Claude Code (Anthropic's coding assistant) read at the start of every session while making the Kinematics video: the lesson structure, typography and rigour rules, narration style, tools and machine setup. |

---

## `channel_base.py`: the brand as code

Subclass `BrandScene` instead of Manim's `Scene`, and every frame comes out in the SaM style. Every
value in the file (hex codes, font sizes, animation timings, logo position, music level) was read from
the Kinematics code or measured from its final render.

### Requirements

- **Python 3.10 or newer** and **Manim Community Edition** (tested with 0.22.1 on Python 3.12):
  `pip install manim`. Manim also installs `pydub`, which the narration and music features use.
- **A LaTeX distribution** (MiKTeX or TeX Live) with `siunitx` v3, `bm`, `cancel` and `xcolor`.
  On MiKTeX, turn on automatic installation of missing packages.
- **FFmpeg** on the PATH, so `pydub` can read the music file and any non-WAV recordings.
- *Optional:* the **DejaVu Sans** font for the big section numbers. Without it, another font is
  substituted.

### Quick start

Put `channel_base.py` next to your scene file. The logo and music are **not** in this repository. Add
them in an `assets/` folder if you have them:

```text
my_new_video/
├── channel_base.py
├── assets/                                  optional
│   ├── logo_emblem.png                      the circular SaM emblem
│   └── music/sam_ambient_study_loop.flac    the SaM music bed
└── galileo.py                               your scenes
```

Without `assets/`, scenes still render: the logo is replaced by a drawn stand-in emblem, the music is
skipped, and Manim logs a warning for each.

```python
from manim import *
from channel_base import BrandScene

class FreeFall(BrandScene):
    def construct(self):
        self.add_background_music()          # optional music bed under the whole scene
        self.play_intro("Galileo's Laws of Free Fall",
                        subtitle="Why every body falls the same way")

        self.section_card(1, "Falling bodies", "What Galileo actually measured")
        h = self.heading("Distances in successive seconds")
        eq = self.math(r"s_n \propto (2n - 1)")
        self.play(FadeIn(h), run_time=self.TIMING["heading"])
        self.play(Write(eq), run_time=self.TIMING["write_key"])
        self.pause_prompt(6)                 # yellow PAUSE & TRY badge with a 6 s countdown
        self.clear()                         # the standard 0.7 s fade to the background

        self.play_outro(next_title="Projectile Motion")
```

```bash
manim -pql galileo.py FreeFall     # fast 480p draft
manim -qh  galileo.py FreeFall     # final 1080p
```

To see the whole style in about 80 seconds, render the built-in demo:

```bash
manim -pql channel_base.py BrandDemo
```

### What you get

All of these are available on `self` inside any `BrandScene`. For 3D scenes, use `BrandThreeDScene`,
which has the same tools.

| Area | Tools |
|---|---|
| Colours | `self.BG`, `self.INK`, `self.MUTED`, `self.BRAND`, `self.DIST`, `self.POS`, `self.VEL`, `self.ACC`, `self.TIM`, … |
| Text | `text()`, `bold()`, `para()` (wrapped paragraph), `bullets()` (yellow dots), `display_text()` |
| Equations | `math()`, `quantity()`: italic quantities, upright `siunitx` units |
| Layout | `heading()` (top-left, blue underline, optional phase label), `card()`, `tag()`, `dim_tag()`, `logo()` |
| Graphs | `axes()`, `plot()`, `label_axes()` |
| Animations | `rise()`, `slide_in()`, `clear()`, `section_card()`, `phase_chain()`, `pause_prompt()`, `play_intro()`, `play_outro()` |
| Audio | `narration()` (syncs animations to a recorded line), `add_background_music()` |
| Settings | `SIZES`, `TIMING`, `RISE`, `SLIDE`, `LAG` |

Plain Manim calls are styled too: after `setup()`, a bare `MathTex("v = u + at")` or `Tex("Hello")`
already uses the brand LaTeX template, size and colour.

### The style in brief

**Colours.** Colour carries meaning, and the physics colours stay fixed across every video.

| Name | Hex | Used for |
|---|---|---|
| `BG` | `#0D1322` | Background of every frame (deep navy) |
| `PANEL` | `#16203A` | Cards, boxes and pills (opacity 0.92) |
| `INK` | `#EEF1F6` | Main text and equations |
| `MUTED` | `#93A0B8` | Secondary text: captions, labels, side notes |
| `FAINT` | `#3A4766` | Structure only: axes, grids, dividers |
| `BRAND` | `#4C8DF6` | SaM blue: heading underline, section numbers, subscribe button |
| `BRAND_DK` | `#0B2E6B` | SaM navy (logo ring); rarely on screen |
| `DIST` | `#FFC83D` | Main highlight (SaM yellow); also distance, path and the particle |
| `GOOD` | `#6BCB77` | Correct answers, ticks |
| `ACC` | `#FC6255` | Acceleration; also wrong answers and myths |
| `WARN` | `#FF9F43` | Cautions and traps |
| `POS` | `#58C4DD` | Position, displacement, x–t graphs |
| `VEL` | `#83C167` | Velocity, v–t graphs |
| `TIM` | `#C59BFF` | Time, clocks, the `DIM` dimension badge |

A new quantity gets its own colour, which is never reused for anything else in that video.

**Typography.** All prose and maths are set in LaTeX (Computer Modern), so text and equations match.
Following SI and ISO 80000:

- quantities are italic (*v*, *t*), unit symbols are upright (m, s, km h⁻¹), and the differential d
  is upright (`\dd`);
- dimensions are upright sans-serif: `\dimof{v} = \dL\,\dT^{-1}`;
- units go through `siunitx` with negative powers and thin spaces: `\qty{20}{m.s^{-1}}` gives
  20 m s⁻¹;
- vectors take an arrow (`\vec v`), and averages use angle brackets (`\avg{v}`), never an overbar.

Sizes: body 30, equations 40 (key results 46), scene heading 40 bold, section title 54, video title
64, small labels 22–28, and never below 18.

**Timing.** Text rises into place (`FadeIn` with a 0.2-unit upward shift), list rows slide in from the
left, and every sub-scene ends by fading fully to the background (`clear()`): no hard cuts, no
crossfades. Standard durations (`self.TIMING`, in seconds):

| heading | fade | row | write | write_key | create | arrow | transform | indicate | clear |
|---|---|---|---|---|---|---|---|---|---|
| 0.5 | 1.0 | 0.7 | 1.0 | 1.4 | 0.8 | 0.7 | 1.0 | 1.2 | 0.7 |

### Recurring pieces

- **`section_card(n, title, subtitle, chain=[...])`** opens each part of a video: a big blue "0N",
  a bold title, a grey subtitle and, optionally, the progress chain along the bottom. The current part
  is yellow, finished parts are blue, and later parts are outlined.
- **`pause_prompt(seconds)`** shows the yellow *PAUSE & TRY* badge with a countdown ring in the
  bottom-right corner. Use 5–8 s for normal questions, 4 s for quick checks and 10 s for long problems.
- **`play_intro(title, subtitle)`** plays the logo greeting ("Welcome to SaM, Science and Maths…"),
  then the title card. The cold-open puzzle goes before it and is different in every video.
- **`play_outro(next_title, next_teaser)`** shows an optional "Next video" card, then the end card on
  the **left half** of the frame. The right half stays empty for YouTube's end-screen elements, and
  the card holds for 16 s.

### Narration and music

```python
with self.narration("recordings/galileo_01.wav", fallback=4.0):
    self.play(Write(eq), run_time=1.2)
```

The recording plays while the block's animations run. Afterwards the scene waits until the line has
finished, plus 0.4 s. If the file doesn't exist yet, the scene holds for `fallback` seconds instead,
so you can lay out the timing first and drop recordings in later.

`add_background_music()` lays the music bed under the rest of the scene: looped, at about −30 LUFS
(14 LU under a −16 LUFS voice), faded in over 4 s and out over 8 s, and lowered by 8 dB whenever
narration is playing. For a long video rendered as many separate scenes, mix one continuous bed over
the joined film instead, so the music doesn't restart at every scene. That is how the Kinematics video
was made.

---

## `CLAUDE.md`: the project's working instructions

Claude Code automatically reads a file named `CLAUDE.md`
in the folder it is started in, at the start of every session, and follows it as the project's
instructions. It is how the assistant keeps the same context, rules and standards from one session
to the next.

This copy is the one used for the **One-Dimensional Kinematics** video. It is kept here as the
reference and starting point for the next videos.

### What's in it

| Section | What it covers |
|---|---|
| **Who you are working with** | The channel, its audience, and how the work is done: the author decides the content, Claude builds, verifies and reports step by step, and asks before heavy installs or before overwriting finished files. |
| **The project** | Facts about the final cut and a map of the project's files. |
| **The 9-phase structure** | The lesson template that every SaM video follows (below). |
| **Plugins / MCP servers** | Which tools are connected (ElevenLabs for voice, Chalkcast for drafting Manim scenes), which are parked, and the limits of each. |
| **Typography rules** | The SI and colour rules summarised above. |
| **Rigor rules** | Mathematical honesty, for example: *a* = *v* d*v*/d*x* is the chain rule, stated with its condition (*v* is a function of *x*), and nothing is "cancelled"; retardation means slowing down, not just negative *a*; average and instantaneous quantities stay separate; and every equation and number is checked by computer algebra before rendering. |
| **Narration conventions** | Formal, measured British English; numbers spoken as words; acronyms spelled out in speech but kept on screen; subtitle cues of at most 84 characters. |
| **Commands** | How to render a draft scene, the full video and the final stitch, and how to run the checks. |
| **This PC** | Setup notes and workarounds for the Windows machine the video was built on. |

### The 9-phase lesson structure

Every lesson opens with a **cold open** (a curiosity-gap puzzle with a *Pause & Try*, answer
withheld), then the **logo greeting**, then a **roadmap** showing the 9-phase chain.

1. **Introductory**
2. **Restrictions** (section card: *Foundational Core*)
3. **Math Preliminary** (section card: *Mathematical Preliminary*)
4. **Terminology** (section card: *Motion Terminology*)
5. **Equations** (section card: *Equations of Motion*)
6. **Graphs** (section card: *Describing Motion with Graphs*)
7. **Observations**
8. **Exercises**: original problems, from easy to hard
9. **Conclusion**: summary, "Next video" card and end card

Inside each phase, every concept follows the same order: definition card → properties (one bullet per
spoken sentence) → `DIM` dimension badge → proof → worked examples, from easy to hard →
*Pause & Try* → reveal (✓ in green, ✗ in red). The answer to the opening puzzle is given on screen
before the end card.

### Reusing it for a new video

Copy `CLAUDE.md` into the new video's project folder, then:

- **update** the project-specific parts: the title, the final-cut facts, the file map, the
  "Content in this video" column of the phase table, and the commands;
- **keep** the working style, the 9-phase structure, the typography, rigour and narration rules, so
  every video looks, sounds and reasons the same way;
- **check** the "This PC" section if you are working on a different computer.

`CLAUDE.md` refers to files of the Kinematics project (`manim/common.py`, `tools/build.py`,
`tests/verify_exercises.py` and others) that are not part of this repository.
