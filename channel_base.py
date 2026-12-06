r"""
channel_base.py: the SaM ("Science and Maths") visual identity as a reusable Manim base scene.
===============================================================================================

Every value in this file comes from the 1D Kinematics video: colours, LaTeX set-up, font sizes,
animation timings, logo placement, the subscribe card, and the music level and fades.
See docs/channel_style_guide.md for the reasoning behind each value.

Requires Manim Community Edition (pip install manim) and a LaTeX installation with the siunitx
package (TeX Live or MiKTeX). Tested with Manim CE 0.22.1.


QUICK START
-----------
1. Keep this layout in every new video project (copy the assets folder across):

       my_new_video/
       ├── channel_base.py                  <- this file
       ├── assets/
       │   ├── logo_emblem.png              <- the circular SaM emblem (transparent outside the circle)
       │   └── music/sam_ambient_study_loop.flac
       └── galileo.py                       <- your scenes

2. In galileo.py:

       from manim import *
       from channel_base import BrandScene

       class FreeFall(BrandScene):
           def construct(self):
               self.add_background_music()            # optional: SaM music bed under the whole scene
               self.play_intro("Galileo's Laws of Free Fall",
                               subtitle="Why every body falls the same way")

               self.section_card(1, "Falling bodies", "What Galileo actually measured")
               h = self.heading("Distances in successive seconds")
               eq = self.math(r"s_n \propto (2n - 1)")
               self.play(FadeIn(h), run_time=0.5)
               self.play(Write(eq), run_time=self.TIMING["write_key"])
               self.pause_prompt(6)                   # yellow PAUSE & TRY badge with countdown
               self.clear()                           # the standard 0.7 s fade to background

               self.play_outro(next_title="Projectile Motion")

3. Render:

       manim -pql galileo.py FreeFall     (fast 480p draft)
       manim -qh  galileo.py FreeFall     (final 1080p30)

   Preview the whole style with:  manim -pql channel_base.py BrandDemo


WHAT YOU GET (all on self, inside any BrandScene)
-------------------------------------------------
  Colours      self.BG, self.INK, self.BRAND, self.DIST, self.POS, self.VEL, self.ACC, ...
  Text         self.text(), self.bold(), self.para(), self.bullets(), self.display_text()
  Equations    self.math(), self.quantity()  (italic quantities, upright siunitx units)
  Layout       self.heading(), self.card(), self.tag(), self.dim_tag(), self.logo()
  Graphs       self.axes(), self.plot(), self.label_axes()
  Animations   self.rise(), self.slide_in(), self.TIMING, self.section_card(), self.pause_prompt(),
               self.clear(), self.play_intro(), self.play_outro()
  Audio        self.narration() (syncs animations to a recorded line), self.add_background_music()

Plain Manim calls are styled too: after setup(), a bare MathTex("v = u + at") or Tex("Hello")
already uses the brand LaTeX template, size and ink colour.
"""
from __future__ import annotations

import math
import os
from contextlib import contextmanager
from pathlib import Path

import numpy as np
from manim import *  # noqa: F401,F403
from pydub import AudioSegment  # installed with Manim

__all__ = ["BrandScene", "BrandThreeDScene", "BRAND_TEMPLATE"]

HERE = Path(__file__).resolve().parent

# ---------------------------------------------------------------------------------------------
# LaTeX template: Computer Modern throughout; italic quantities, upright units (siunitx),
# upright differential d, sans-serif upright dimension symbols (ISO 80000).
# ---------------------------------------------------------------------------------------------
BRAND_TEMPLATE = TexTemplate()
BRAND_TEMPLATE.add_to_preamble(r"""
\usepackage{siunitx}
\sisetup{per-mode=power, inter-unit-product=\,, retain-explicit-plus}
\usepackage{bm}
\usepackage{cancel}
\usepackage{xcolor}
\newcommand{\dd}{\mathrm{d}}
\newcommand{\dL}{\mathsf{L}}
\newcommand{\dT}{\mathsf{T}}
\newcommand{\dM}{\mathsf{M}}
\newcommand{\avg}[1]{\left\langle #1 \right\rangle}
\newcommand{\abs}[1]{\left\lvert #1 \right\rvert}
\newcommand{\dimof}[1]{\left[ #1 \right]}
""")
# Cheat sheet for equations written with this template:
#   \qty{20}{m.s^{-1}}  ->  20 m s^-1 (upright units, thin spaces, negative powers)
#   \si{km.h^{-1}}      ->  a unit on its own
#   \dd x / \dd t       ->  upright d in derivatives
#   \dimof{v} = \dL\,\dT^{-1}  ->  [v] = L T^-1 (sans-serif dimensions)
#   \avg{v}             ->  <v> for averages (never a bar)
#   \vec{v}, \abs{x}    ->  vectors and absolute values


class BrandScene(Scene):
    """Base class for every SaM video scene. Subclass it instead of Scene.

    The Kinematics video was entirely 2D, so this inherits from Scene. For 3D work, use
    BrandThreeDScene (defined at the bottom of this file), which has the same tools.
    """

    # =========================================================================================
    # 1. COLOURS (exact hex codes from the Kinematics video)
    # =========================================================================================
    # Base colours
    BG = "#0D1322"        # background of every frame (deep navy)
    PANEL = "#16203A"     # fill of cards, boxes and pills (opacity 0.92)
    INK = "#EEF1F6"       # primary text and equations
    MUTED = "#93A0B8"     # secondary text: captions, axis labels, side notes
    FAINT = "#3A4766"     # structure only: graph axes, grids, dashed dividers
    BRAND = "#4C8DF6"     # SaM blue: heading underline, section numbers, subscribe button
    BRAND_DK = "#0B2E6B"  # SaM navy (logo ring); rarely used on screen

    # Highlights and feedback
    DIST = "#FFC83D"      # SaM yellow, the main highlight: key results, bullets, PAUSE badge
    GOOD = "#6BCB77"      # correct answers, ticks
    ACC = "#FC6255"       # wrong answers and crosses (also acceleration, below)
    WARN = "#FF9F43"      # cautions and traps

    # Meaning colours for physics quantities and graph lines. Keep these fixed in every video.
    POS = "#58C4DD"       # position, displacement, x-t graphs
    VEL = "#83C167"       # velocity, v-t graphs, velocity arrows
    # ACC (#FC6255)       # acceleration, a-t graphs, acceleration arrows
    # DIST (#FFC83D)      # distance, path, the particle
    TIM = "#C59BFF"       # time, clocks, the DIM dimension badge

    GRAPH_COLORS = {"x": POS, "v": VEL, "a": ACC, "s": DIST, "t": TIM}
    GRAPH_STROKE = 3.5    # width of plotted curves
    AXIS_CONFIG = dict(color=FAINT, include_tip=True, tip_width=0.12, tip_height=0.12,
                       include_ticks=False)

    # =========================================================================================
    # 2. TYPOGRAPHY
    # All prose and all maths are set in LaTeX (Computer Modern), so text and equations match.
    # Manim's Pango-based Text() is used for one thing only: the big section numbers.
    # =========================================================================================
    TEXT_STYLE = {"font_size": 30, "color": INK}       # body prose (Computer Modern Roman)
    BOLD_STYLE = {"font_size": 32, "color": INK}       # card titles, labels (CM Bold Extended)
    MATH_STYLE = {"font_size": 40, "color": INK}       # equations (key results: 44-48)
    DISPLAY_STYLE = {"font": "DejaVu Sans", "weight": BOLD, "font_size": 150, "color": BRAND}
    SIZES = {
        "title": 64,         # video title
        "section": 54,       # section-card title
        "heading": 40,       # scene heading (top-left)
        "card_title": 32,
        "body": 30,
        "math": 40,
        "key_math": 46,
        "label": 24,         # small labels: axes, ticks, notes (22-28)
        "phase_label": 22,
        "minimum": 18,       # never go smaller than this
    }

    # =========================================================================================
    # 3. ANIMATION TIMINGS (seconds; measured across all 64 Kinematics scenes)
    # =========================================================================================
    TIMING = {
        "heading": 0.5,      # FadeIn of the scene heading
        "fade": 1.0,         # FadeIn(shift=UP*0.2) of a card or text block (0.8-1.2)
        "fade_short": 0.8,
        "row": 0.7,          # one bullet row sliding in
        "write": 1.0,        # Write() of a short equation
        "write_key": 1.4,    # Write() of a key equation or derivation step (1.2-1.6)
        "create": 0.8,       # Create() of axes, lines and shapes (0.6-1.2)
        "arrow": 0.7,        # GrowArrow()
        "transform": 1.0,    # ReplacementTransform(old, new)
        "indicate": 1.2,     # Indicate(mob, color=DIST)
        "clear": 0.7,        # FadeOut of everything at the end of a sub-scene, then 0.2 s wait
    }
    RISE = UP * 0.2          # text rises into place
    SLIDE = RIGHT * 0.2      # list rows slide in from the left
    LAG = 0.4                # typical LaggedStart lag_ratio (0.3-0.6)

    # =========================================================================================
    # 4. AUDIO (from tools/build.py and tools/music.py)
    # =========================================================================================
    MUSIC_PATH = HERE / "assets" / "music" / "sam_ambient_study_loop.flac"
    # Brand music level is about -30 LUFS, 14 LU under the -16 LUFS narration. pydub measures RMS
    # dBFS, not LUFS. For the SaM loop, -32 dBFS RMS is about -30 LUFS (measured: the file is
    # -11.7 LUFS at -13.7 dBFS RMS). For other tracks the match is within about 2 dB; trim with
    # gain_db.
    MUSIC_TARGET_DBFS = -32.0
    MUSIC_FADE_IN = 4.0      # seconds
    MUSIC_FADE_OUT = 8.0     # seconds; ends exactly at the end of the scene
    DUCK_DB = -8.0           # music dip while someone speaks (what the 5:1 sidechain gave)
    DUCK_ATTACK = 0.03       # 30 ms
    DUCK_RELEASE = 0.8       # 800 ms
    VOICE_GATE_DBFS = -45.0  # louder than this counts as speech
    VOICE_PAD = 0.4          # silence after every narration line before the next one starts

    # Standard spoken lines, so recordings can be reused. The *_SECONDS values are their lengths in
    # the Kinematics video: without a recording, the scene holds for the same time.
    GREETING_LINE = ("Welcome to SaM, Science and Maths, where science and mathematics "
                     "are for everyone.")
    OUTRO_LINE = ("Subscribe for ongoing insights and analysis. This has been SaM, Science and "
                  "Maths, where science and mathematics are for everyone. Thank you for thinking "
                  "along with me.")
    GREETING_SECONDS = 5.74
    TITLE_SECONDS = 9.6
    NEXT_SECONDS = 8.0
    OUTRO_SECONDS = 11.76
    END_SCREEN_HOLD = 16.0   # right half stays empty for YouTube end-screen elements
    SUBSCRIBE_TEXT = "Subscribe for ongoing insights and analysis."

    # =========================================================================================
    # 5. LOGO
    # =========================================================================================
    LOGO_PATH = HERE / "assets" / "logo_emblem.png"

    _EM_CACHE: dict[float, float] = {}

    # -----------------------------------------------------------------------------------------
    # Scene life cycle
    # -----------------------------------------------------------------------------------------
    def setup(self):
        """Brand background and typography. Runs automatically before construct()."""
        super().setup()
        # Manim resets config between scenes, so re-apply these every time.
        config.tex_template = BRAND_TEMPLATE
        config.background_color = self.BG
        self.camera.background_color = self.BG
        texdir = os.environ.get("SAM_TEXDIR")      # per-process LaTeX cache for parallel renders
        if texdir:
            config.tex_dir = texdir
        # Make bare MathTex(...) / Tex(...) / Text(...) calls follow the brand automatically.
        MathTex.set_default(tex_template=BRAND_TEMPLATE, **self.MATH_STYLE)
        Tex.set_default(tex_template=BRAND_TEMPLATE, **self.TEXT_STYLE)
        Text.set_default(color=self.INK)
        self._music: dict | None = None

    def tear_down(self):
        """Lays the background music under the finished scene and restores Manim's defaults."""
        try:
            if self._music:
                self._mix_music()
        finally:
            MathTex.set_default()
            Tex.set_default()
            Text.set_default()
            super().tear_down()

    # -----------------------------------------------------------------------------------------
    # Text and equations
    # -----------------------------------------------------------------------------------------
    def text(self, s: str, size: float | None = None, color=None, **kw) -> Tex:
        """Prose in Computer Modern Roman (LaTeX text mode). Inline maths with $...$ is allowed."""
        return Tex(s, font_size=size or self.TEXT_STYLE["font_size"],
                   color=color or self.INK, tex_template=BRAND_TEMPLATE, **kw)

    def bold(self, s: str, size: float | None = None, color=None, **kw) -> Tex:
        """Bold prose (titles, card headings, button labels)."""
        return Tex(r"\textbf{" + s + "}", font_size=size or self.BOLD_STYLE["font_size"],
                   color=color or self.INK, tex_template=BRAND_TEMPLATE, **kw)

    def math(self, *parts: str, size: float | None = None, color=None, **kw) -> MathTex:
        """Display maths. Letters come out italic (quantities); use \\si / \\qty for units.

        Several string parts give separately addressable pieces, e.g.
        eq = self.math("v", "=", "u + at"); eq[0].set_color(self.VEL)
        """
        return MathTex(*parts, font_size=size or self.MATH_STYLE["font_size"],
                       color=color or self.INK, tex_template=BRAND_TEMPLATE, **kw)

    def quantity(self, value, unit: str, symbol: str | None = None,
                 size: float | None = None, color=None) -> MathTex:
        """A value with SI units, typeset correctly.

        self.quantity(20, "m.s^{-1}", symbol="u")  ->  u = 20 m s^-1
        (italic quantity symbol, upright unit, thin spaces between units)
        """
        body = rf"\qty{{{value}}}{{{unit}}}"
        if symbol:
            body = f"{symbol} = {body}"
        return self.math(body, size=size, color=color)

    def display_text(self, s: str, size: float | None = None, color=None) -> Text:
        """Heavy sans-serif display type (DejaVu Sans Bold), used for big section numbers."""
        style = dict(self.DISPLAY_STYLE)
        style["font_size"] = size or style["font_size"]
        style["color"] = color or style["color"]
        return Text(s, **style)

    def _em(self, size: float) -> float:
        """Scene units per LaTeX em at a font size (measured once, then cached)."""
        if size not in self._EM_CACHE:
            probe = Tex(r"\rule{10em}{0.4pt}", font_size=size, tex_template=BRAND_TEMPLATE)
            self._EM_CACHE[size] = probe.width / 10
        return self._EM_CACHE[size]

    def para(self, s: str, width: float = 11.0, size: float = 30, color=None,
             align: str = "raggedright") -> Tex:
        """A paragraph wrapped to `width` scene units (the full frame is 14.2 units wide)."""
        em = width / self._em(size)
        body = rf"\begin{{minipage}}{{{em:.2f}em}}\{align} {s}\end{{minipage}}"
        t = Tex(body, font_size=size, color=color or self.INK, tex_template=BRAND_TEMPLATE)
        if t.width > width:
            t.set_width(width)
        return t

    def bullets(self, items: list[str], size: float = 30, width: float = 11.0,
                color=None, bullet_color=None, buff: float = 0.28) -> VGroup:
        """Bulleted list with the yellow SaM dots. Reveal one row per sentence:
        for row in rows: self.play(self.slide_in(row), run_time=self.TIMING["row"])"""
        rows = VGroup()
        for it in items:
            dot = Dot(radius=0.055, color=bullet_color or self.DIST)
            txt = self.para(it, width=width - 0.5, size=size, color=color)
            dot.next_to(txt, LEFT, buff=0.22).align_to(txt, UP).shift(DOWN * 0.13)
            rows.add(VGroup(dot, txt))
        return rows.arrange(DOWN, aligned_edge=LEFT, buff=buff)

    # -----------------------------------------------------------------------------------------
    # Layout pieces
    # -----------------------------------------------------------------------------------------
    def heading(self, title: str, label: str | None = None) -> VGroup:
        """Scene heading: bold 40 at top-left with a blue underline. An optional grey label at
        top-right (e.g. "Phase 4 · Terminology"). A long title shrinks rather than collide."""
        t = self.bold(title, self.SIZES["heading"])
        t.to_corner(UL, buff=0.5)
        ul = Line(LEFT, RIGHT, color=self.BRAND, stroke_width=4)
        ul.set_width(t.width).next_to(t, DOWN, buff=0.12, aligned_edge=LEFT)
        grp = VGroup(t, ul)
        if label:
            p = self.text(label, self.SIZES["phase_label"], self.MUTED).to_corner(UR, buff=0.5)
            room = p.get_left()[0] - 0.4 - t.get_left()[0]
            if t.width > room:
                t.scale(room / t.width, about_edge=LEFT)
                ul.set_width(t.width).next_to(t, DOWN, buff=0.12, aligned_edge=LEFT)
            grp.add(p)
        return grp

    def card(self, mob: Mobject, color=None, buff: float = 0.35) -> VGroup:
        """Rounded panel around `mob`: PANEL fill (0.92), coloured border (2.5), radius 0.18."""
        box = RoundedRectangle(corner_radius=0.18, width=mob.width + 2 * buff,
                               height=mob.height + 2 * buff, stroke_color=color or self.BRAND,
                               stroke_width=2.5, fill_color=self.PANEL,
                               fill_opacity=0.92).move_to(mob)
        return VGroup(box, mob)

    def tag(self, s: str, color=None, size: float = 26, math: bool = True) -> VGroup:
        """Solid pill label with dark text, e.g. self.tag("Method", self.BRAND, math=False)."""
        inner = (self.math(s, size=size, color=self.BG) if math
                 else self.bold(s, size, self.BG))
        pill = RoundedRectangle(corner_radius=0.16, width=inner.width + 0.4,
                                height=inner.height + 0.26, stroke_width=0,
                                fill_color=color or self.DIST, fill_opacity=1).move_to(inner)
        return VGroup(pill, inner)

    def dim_tag(self, expr: str, size: float = 28) -> VGroup:
        """Violet DIM badge, e.g. self.dim_tag(r"\\dimof{v} = \\dL\\,\\dT^{-1}")."""
        inner = self.math(expr, size=size)
        lab = self.bold("DIM", 18, self.BG)
        lab_bg = RoundedRectangle(corner_radius=0.1, width=lab.width + 0.2,
                                  height=lab.height + 0.14, stroke_width=0,
                                  fill_color=self.TIM, fill_opacity=1).move_to(lab)
        row = VGroup(VGroup(lab_bg, lab), inner).arrange(RIGHT, buff=0.18)
        frame = RoundedRectangle(corner_radius=0.14, width=row.width + 0.32,
                                 height=row.height + 0.24, stroke_color=self.TIM,
                                 stroke_width=2, fill_color=self.PANEL,
                                 fill_opacity=0.9).move_to(row)
        return VGroup(frame, row)

    def logo(self, height: float = 2.0) -> Mobject:
        """The circular SaM emblem, placed directly on the dark background.
        If the PNG is missing, a simple drawn stand-in keeps the render going."""
        path = Path(self.LOGO_PATH)
        if path.exists():
            return ImageMobject(str(path)).set_height(height)
        logger.warning(f"SaM logo not found at {path}; drawing a placeholder emblem.")
        disc = Circle(radius=1, fill_color="#BFE0FF", fill_opacity=1,
                      stroke_color=self.BRAND_DK, stroke_width=10)
        word = self._wordmark(72, color=self.BRAND_DK).move_to(disc)
        return VGroup(disc, word).set_height(height)

    def _wordmark(self, size: float, color=None) -> Tex:
        """'SaM' with the 'a' in SaM blue."""
        name = self.bold("SaM", size, color or self.INK)
        name[0][1].set_color(self.BRAND)
        return name

    def _science_and_maths(self, size: float) -> Tex:
        """'Science and Maths' with S, a and M in SaM blue."""
        full = Tex(r"\textbf{S}", r"\textbf{cience }", r"\textbf{a}", r"\textbf{nd }",
                   r"\textbf{M}", r"\textbf{aths}", arg_separator="", font_size=size,
                   color=self.INK, tex_template=BRAND_TEMPLATE)
        for k in (0, 2, 4):
            full[k].set_color(self.BRAND)
        return full

    # -----------------------------------------------------------------------------------------
    # Graphs
    # -----------------------------------------------------------------------------------------
    def axes(self, x_range, y_range, x_length: float = 3.8, y_length: float = 2.3,
             **kw) -> Axes:
        """Axes in the brand style: thin FAINT lines with small tips and no ticks.
        The default size is one of the three live-graph panels; use e.g. 8 x 4.5 for a big graph."""
        return Axes(x_range=x_range, y_range=y_range, x_length=x_length, y_length=y_length,
                    axis_config=dict(self.AXIS_CONFIG), **kw)

    def plot(self, ax: Axes, fn, color=None, x_range=None) -> ParametricFunction:
        """A curve in a meaning colour (self.POS for x-t, self.VEL for v-t, self.ACC for a-t)."""
        kw = {"x_range": x_range} if x_range else {}
        return ax.plot(fn, color=color or self.POS, stroke_width=self.GRAPH_STROKE, **kw)

    def label_axes(self, ax: Axes, y_label: str, color=None,
                   x_label: str = r"t\,/\,\si{s}") -> VGroup:
        """Quantity label above the y axis (in its colour), 't / s' under the x-axis tip."""
        yl = self.math(y_label, size=22, color=color or self.POS)
        yl.next_to(ax.y_axis.get_end(), UP, buff=0.1)
        xl = self.math(x_label, size=22, color=self.MUTED)
        xl.next_to(ax.x_axis.get_end(), DOWN, buff=0.12)
        return VGroup(yl, xl)

    # -----------------------------------------------------------------------------------------
    # Standard animations
    # -----------------------------------------------------------------------------------------
    def rise(self, mob: Mobject, **kw) -> Animation:
        """The house entrance: fade in while rising 0.2 units.
        self.play(self.rise(card), run_time=self.TIMING["fade"])"""
        return FadeIn(mob, shift=self.RISE, **kw)

    def slide_in(self, mob: Mobject, **kw) -> Animation:
        """Entrance for list rows: fade in while sliding 0.2 units from the left."""
        return FadeIn(mob, shift=self.SLIDE, **kw)

    def clear(self, run_time: float | None = None):
        """End of every sub-scene: fade everything to the empty background (0.7 s + 0.2 s).
        There are no hard cuts and no crossfades anywhere in a SaM video."""
        if self.mobjects:
            self.play(FadeOut(Group(*self.mobjects)), run_time=run_time or self.TIMING["clear"])
        self.wait(0.2)

    def phase_chain(self, names: list[str], current: int) -> VGroup:
        """The progress chain of a video's parts. current = 1-based index of the part shown now
        (yellow); earlier parts are blue, later parts are outlined."""
        nodes = VGroup()
        for i, name in enumerate(names, start=1):
            on, done = i == current, i < current
            col = self.DIST if on else (self.BRAND if done else self.FAINT)
            c = Circle(radius=0.2, stroke_width=3, stroke_color=col,
                       fill_color=self.DIST if on else (self.BRAND if done else self.BG),
                       fill_opacity=1)
            n = self.text(str(i), 20, self.BG if (on or done) else self.MUTED).move_to(c)
            lab = self.text(name, 19, self.INK if on else self.MUTED).next_to(c, DOWN, buff=0.14)
            nodes.add(VGroup(c, n, lab))
        nodes.arrange(RIGHT, buff=0.62)
        links = VGroup(*[
            Line(nodes[i][0].get_right(), nodes[i + 1][0].get_left(), stroke_width=2,
                 color=self.BRAND if i + 1 < current else self.FAINT)
            for i in range(len(nodes) - 1)
        ])
        g = VGroup(links, nodes)
        if g.width > 13:
            g.set_width(13)
        return g

    def section_card(self, number: int, title: str, subtitle: str = "",
                     chain: list[str] | None = None, audio: str | None = None,
                     hold: float = 3.0, clear: bool = True):
        """The card that opens each part of a video: big blue '0N', bold title, grey subtitle,
        and (optionally) the progress chain along the bottom.

        audio: a recording of the one-sentence introduction to this part. Without one, the card
        holds for `hold` seconds.
        """
        num = self.display_text(f"{number:02d}").set_opacity(0.9)
        ttl = self.bold(title, self.SIZES["section"])
        sub = self.text(subtitle, 30, self.MUTED) if subtitle else VGroup()
        block = VGroup(ttl, sub).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        Group(num, block).arrange(RIGHT, buff=0.6).move_to(UP * 0.5)
        self.play(FadeIn(num, shift=RIGHT * 0.4), Write(ttl), run_time=1.2)
        if subtitle:
            self.play(FadeIn(sub, shift=self.RISE), run_time=0.7)
        if chain:
            ch = self.phase_chain(chain, number).to_edge(DOWN, buff=0.8)
            self.play(LaggedStart(*[FadeIn(n, scale=0.7) for n in ch[1]], lag_ratio=0.08),
                      Create(ch[0]), run_time=1.4)
        with self.narration(audio, fallback=hold, pad=0.0 if audio is None else None):
            pass
        if clear:
            self.clear()

    def pause_prompt(self, seconds: int = 5, where=None, label: str = r"PAUSE \& TRY"):
        """The yellow PAUSE & TRY badge with a countdown ring, bottom-right.
        Use 5-8 s for normal questions, 4 s for quick checks, 10 s for long problems."""
        bars = VGroup(*[RoundedRectangle(corner_radius=0.03, width=0.09, height=0.32,
                                         fill_color=self.BG, fill_opacity=1, stroke_width=0)
                        for _ in range(2)]).arrange(RIGHT, buff=0.08)
        txt = self.bold(label, 26, self.BG)
        inner = VGroup(bars, txt).arrange(RIGHT, buff=0.2)
        pill = RoundedRectangle(corner_radius=0.3, width=inner.width + 0.6, height=0.66,
                                fill_color=self.DIST, fill_opacity=1,
                                stroke_width=0).move_to(inner)
        badge = VGroup(pill, inner)
        k = ValueTracker(1.0)
        ring_bg = Circle(radius=0.33, stroke_color=self.FAINT, stroke_width=6)
        ring = always_redraw(lambda: Arc(radius=0.33, start_angle=PI / 2,
                                         angle=-TAU * max(k.get_value(), 1e-4),
                                         stroke_color=self.DIST, stroke_width=6)
                             .move_to(ring_bg))
        num = always_redraw(lambda: self.math(str(int(np.ceil(k.get_value() * seconds - 1e-6))),
                                              size=30, color=self.DIST).move_to(ring_bg))
        grp = VGroup(badge, VGroup(ring_bg, ring, num)).arrange(RIGHT, buff=0.3)
        if where is None:
            grp.to_corner(DR, buff=0.5)
        else:
            grp.move_to(where)
        self.play(FadeIn(badge, scale=0.8), FadeIn(ring_bg), run_time=0.5)
        self.add(ring, num)
        self.play(k.animate.set_value(0), run_time=seconds, rate_func=linear)
        self.play(FadeOut(VGroup(badge, ring_bg, ring, num)), run_time=0.4)

    # -----------------------------------------------------------------------------------------
    # Intro and outro
    # -----------------------------------------------------------------------------------------
    def play_intro(self, title_text: str, subtitle: str | None = None,
                   chips: list[tuple[str, str]] | None = None, greeting: bool = True,
                   greeting_audio: str | None = None, title_audio: str | None = None):
        """The standard opening, exactly as in Kinematics: logo greeting, then the title card.

        Put your cold-open puzzle (the 'hook') before this call; it is different in every video.

        title_text      bold 64 title (LaTeX: escape & % $ # _ as \\& \\% ...)
        subtitle        34, in POS cyan, fades up under the title
        chips           optional topic pills, e.g. [("definitions", self.POS), ("proofs", self.VEL)]
        greeting_audio  recording of GREETING_LINE (holds 5.74 s without one)
        title_audio     recording of your title sentence (holds 9.6 s without one)
        """
        if greeting:
            lg = self.logo(3.2).move_to(LEFT * 3.4)
            name = self._wordmark(96)
            full = self._science_and_maths(40)
            tagline = self.text("Science and Maths for everyone", 30, self.MUTED)
            VGroup(name, full, tagline).arrange(DOWN, buff=0.3).move_to(RIGHT * 2.6)
            with self.narration(greeting_audio, fallback=self.GREETING_SECONDS):
                self.play(FadeIn(lg, scale=0.8), run_time=1.0)
                self.play(Write(name), run_time=1.0)
                self.play(FadeIn(full, shift=self.RISE), FadeIn(tagline, shift=self.RISE),
                          run_time=1.0)
            self.clear()

        title = self.bold(title_text, self.SIZES["title"])
        if title.width > 13:
            title.set_width(13)
        sub = self.text(subtitle, 34, self.POS) if subtitle else VGroup()
        tb = VGroup(title, sub).arrange(DOWN, buff=0.35).move_to(UP * 0.8)
        with self.narration(title_audio, fallback=self.TITLE_SECONDS):
            self.play(Write(title), run_time=1.6)
            if subtitle:
                self.play(FadeIn(sub, shift=self.RISE), run_time=0.8)
            if chips:
                row = VGroup(*[self.tag(s, c, 24, math=False) for s, c in chips])
                row.arrange(RIGHT, buff=0.3).next_to(tb, DOWN, buff=0.9)
                self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.3) for c in row], lag_ratio=0.5),
                          run_time=0.6 * len(row) + 0.6)
        self.play(Indicate(title, color=self.DIST, scale_factor=1.04), run_time=1.5)
        self.clear()

    def play_outro(self, next_title: str | None = None, next_teaser: str | None = None,
                   next_audio: str | None = None, outro_audio: str | None = None,
                   hold: float | None = None):
        """The standard ending, exactly as in Kinematics.

        1. (optional) 'Next video' card: yellow border, title in yellow, a maths teaser.
        2. End card on the LEFT half (the right half stays empty for YouTube end-screen elements):
           logo FadeIn(scale=0.85) 1.0 s -> 'SaM' Write + 'Science and Maths' rise 1.0 s ->
           message rise + SUBSCRIBE button GrowFromCenter 1.0 s -> wait for the outro line ->
           yellow Indicate pulse on the button 1.0 s -> hold 16 s -> FadeOut 1.0 s.

        Audio cues:
          next_audio    recording of the next-video sentence (holds 8.0 s without one)
          outro_audio   recording of OUTRO_LINE; it starts with the logo (holds 11.76 s without)
          music         if add_background_music() was called, the bed fades out over the final
                        8 s, so it ends silently with the last frame, as in Kinematics.
        Call this last in the final scene of a video.
        """
        if next_title:
            items = [self.text("Next video", 28, self.MUTED), self.bold(next_title, 40, self.DIST)]
            if next_teaser:
                items.append(self.math(next_teaser, size=40))
            nxt = self.card(VGroup(*items).arrange(DOWN, buff=0.3), self.DIST, buff=0.45)
            with self.narration(next_audio, fallback=self.NEXT_SECONDS):
                self.play(FadeIn(nxt, scale=0.9), run_time=1.2)
            self.clear()

        lg = self.logo(3.4).move_to(LEFT * 3.6 + UP * 0.5)
        name = self._wordmark(72)
        full = self._science_and_maths(34)
        msg = self.bold(self.SUBSCRIBE_TEXT, 30)
        btn_t = self.bold("SUBSCRIBE", 28)
        btn = VGroup(RoundedRectangle(corner_radius=0.25, width=btn_t.width + 0.8, height=0.75,
                                      fill_color=self.BRAND, fill_opacity=1,
                                      stroke_width=0).move_to(btn_t), btn_t)
        blk = VGroup(name, full, msg, btn).arrange(DOWN, buff=0.32).next_to(lg, DOWN, buff=0.4)
        blk.set_x(lg.get_x())
        Group(lg, blk).move_to(LEFT * 3.4)   # logo centre lands at (501, 326) px in 1080p

        with self.narration(outro_audio, fallback=self.OUTRO_SECONDS):
            self.play(FadeIn(lg, scale=0.85), run_time=1.0)
            self.play(Write(name), FadeIn(full, shift=UP * 0.1), run_time=1.0)
            self.play(FadeIn(msg, shift=UP * 0.1), GrowFromCenter(btn), run_time=1.0)
        self.play(Indicate(btn, color=self.DIST, scale_factor=1.08), run_time=1.0)
        self.wait(self.END_SCREEN_HOLD if hold is None else hold)
        self.play(FadeOut(Group(*self.mobjects)), run_time=1.0)

    # -----------------------------------------------------------------------------------------
    # Audio
    # -----------------------------------------------------------------------------------------
    def _add_sound_at(self, path, time: float):
        # Scene.add_sound() silently drops a sound when the previous animation was reused from
        # Manim's partial-movie cache. That bug cost nine narration lines in Kinematics. Writing
        # through the file writer's add_sound with an explicit time always works.
        self.renderer.file_writer.add_sound(str(path), time)

    @contextmanager
    def narration(self, audio_path: str | None = None, fallback: float = 0.0,
                  pad: float | None = None):
        """Play a recorded line and run the block's animations while it plays. After the
        block, the scene waits until the line has finished, plus 0.4 s.

            with self.narration("recordings/galileo_01.wav") as seconds:
                self.play(Write(eq), run_time=1.2)

        Without a recording (or if the file is missing) it holds for `fallback` seconds instead,
        so you can lay out timing first and drop recordings in later.
        """
        start = self.renderer.time
        length = fallback
        if audio_path:
            p = Path(audio_path)
            if p.exists():
                self._add_sound_at(p, start)
                length = AudioSegment.from_file(p).duration_seconds
            else:
                logger.warning(f"Narration file not found: {p}; holding {fallback:.1f} s instead.")
        yield length
        left = start + length + (self.VOICE_PAD if pad is None else pad) - self.renderer.time
        if left > 1 / config.frame_rate:
            self.wait(left)

    def add_background_music(self, audio_file_path: str | None = None,
                             gain_db: float | None = None, duck: bool = True,
                             loop: bool = True):
        """Lay the SaM music bed under this scene, from now until the scene ends.

        Call it once, usually as the first line of construct(). The scene's length is only known
        at the end, so the track is prepared and attached (with Manim's add_sound) in
        tear_down():
          - looped to fill the scene (the SaM loop is seamless)
          - set to the brand level, about -30 LUFS, unless you pass gain_db (+/- dB on the file)
          - faded in over 4 s and out over the final 8 s
          - ducked by 8 dB under any narration added with self.narration() (30 ms / 800 ms)

        audio_file_path defaults to assets/music/sam_ambient_study_loop.flac.

        For a long video rendered as many scenes, leave this out and let tools/build.py stitch
        mix one continuous bed over the joined film. That is how Kinematics was made, and it
        avoids the music restarting at every scene.
        """
        path = Path(audio_file_path) if audio_file_path else Path(self.MUSIC_PATH)
        if not path.exists():
            logger.warning(f"Background music not found: {path}; continuing without music.")
            return
        self._music = dict(path=path, start=self.renderer.time, gain_db=gain_db,
                           duck=duck, loop=loop)

    def _mix_music(self):
        m = self._music
        writer = self.renderer.file_writer
        length = self.renderer.time - m["start"]
        if length < 0.1:
            return
        src = AudioSegment.from_file(m["path"]).set_frame_rate(48000).set_sample_width(2)
        if src.channels == 1:
            src = src.set_channels(2)
        gain = m["gain_db"] if m["gain_db"] is not None else self.MUSIC_TARGET_DBFS - src.dBFS
        need_ms = int(math.ceil(length * 1000))
        bed = src * (need_ms // len(src) + 1) if (m["loop"] and len(src) < need_ms) else src
        bed = bed[:need_ms].apply_gain(gain)
        if m["duck"] and getattr(writer, "includes_sound", False):
            bed = self._duck(bed, writer.audio_segment, m["start"])
        bed = bed.fade_in(int(min(self.MUSIC_FADE_IN, length / 2) * 1000))
        bed = bed.fade_out(int(min(self.MUSIC_FADE_OUT, length / 2) * 1000))
        out = Path(config.media_dir) / "music_beds" / f"{type(self).__name__}_music.wav"
        out.parent.mkdir(parents=True, exist_ok=True)
        bed.export(out, format="wav")
        self._add_sound_at(out, m["start"])

    def _duck(self, bed: AudioSegment, voice: AudioSegment, start: float) -> AudioSegment:
        """Lower the music wherever the narration track is active (a simple sidechain)."""
        hop_s = 0.01
        fr = bed.frame_rate
        hop = int(fr * hop_s)
        music = np.array(bed.get_array_of_samples(), dtype=np.float64).reshape(-1, bed.channels)
        n = len(music)
        frames = int(math.ceil(n / hop))
        v = voice[int(start * 1000):].set_frame_rate(fr).set_channels(1).set_sample_width(2)
        vs = np.array(v.get_array_of_samples(), dtype=np.float64) / 32768.0
        vs = np.pad(vs, (0, max(0, frames * hop - len(vs))))[: frames * hop]
        rms_db = 10 * np.log10(np.mean(vs.reshape(frames, hop) ** 2, axis=1) + 1e-12)
        target = np.where(rms_db > self.VOICE_GATE_DBFS, self.DUCK_DB, 0.0)
        att, rel = math.exp(-hop_s / self.DUCK_ATTACK), math.exp(-hop_s / self.DUCK_RELEASE)
        env, cur = np.empty(frames), 0.0
        for i, tgt in enumerate(target):
            a = att if tgt < cur else rel
            cur = a * cur + (1 - a) * tgt
            env[i] = cur
        g = np.repeat(10 ** (env / 20), hop)[:n]
        mixed = np.clip(music * g[:, None], -32768, 32767).astype(np.int16)
        return bed._spawn(mixed.tobytes())


class BrandThreeDScene(BrandScene, ThreeDScene):
    """The same brand tools for 3D scenes (Kinematics did not need one)."""


# =============================================================================================
# Demo: manim -pql channel_base.py BrandDemo
# Shows every piece of the style. Importing BrandScene does not pull this into your files.
# =============================================================================================
class BrandDemo(BrandScene):
    def construct(self):
        self.add_background_music()
        self.play_intro("One-Dimensional Kinematics",
                        subtitle="Translational motion along a straight line",
                        chips=[("definitions", self.POS), ("proofs", self.VEL),
                               ("dimensions", self.TIM), ("traps", self.ACC)])

        self.section_card(5, "Equations of Motion", "Three derivations, one result",
                          chain=["Intro", "Restrictions", "Maths", "Terms", "Equations",
                                 "Graphs", "Observations", "Exercises", "Conclusion"], hold=2.5)

        h = self.heading("Uniform acceleration", label=r"Phase 5 $\cdot$ Equations")
        eq = self.math("v", "=", "u + at", size=self.SIZES["key_math"])
        eq[0].set_color(self.VEL)
        q = self.quantity(20, "m.s^{-1}", symbol="u")
        d = self.dim_tag(r"\dimof{a} = \dL\,\dT^{-2}")
        left = self.card(VGroup(eq, q, d).arrange(DOWN, buff=0.4)).move_to(LEFT * 3.4 + DOWN * 0.3)
        ax = self.axes([0, 4, 1], [0, 10, 5], x_length=5.2, y_length=3.2)
        ax.move_to(RIGHT * 3.4 + DOWN * 0.3)
        curve = self.plot(ax, lambda t: 2 + 2 * t, self.VEL)
        labels = self.label_axes(ax, "v", self.VEL)
        self.play(FadeIn(h), run_time=self.TIMING["heading"])
        self.play(self.rise(left), run_time=self.TIMING["fade"])
        self.play(Create(ax), FadeIn(labels), run_time=self.TIMING["create"])
        self.play(Create(curve), run_time=self.TIMING["write_key"])
        self.play(Indicate(eq, color=self.DIST), run_time=self.TIMING["indicate"])
        self.pause_prompt(5)
        self.clear()

        self.play_outro(next_title="Galileo's Laws of Freely Falling Bodies",
                        next_teaser=r"1 : 3 : 5 : 7 : \cdots")
