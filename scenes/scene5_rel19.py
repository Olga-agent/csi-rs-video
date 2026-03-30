"""
scene5_rel19.py — Release 19: 128 Ports in One Resource (~2 min)

Narrative:
  Rel-15/16/17 needed 4 separate 32-port CSI-RS resources to cover a
  128-antenna panel.  Release 19 introduces a single 128-port row in
  Table 7.4.1.5.3-1, plus compressed codebook feedback to manage overhead.

Render independently:
  manim -pql scenes/scene5_rel19.py Rel19Scene
"""

from manim import (
    Scene, VGroup, Text, Rectangle, Arrow,
    FadeIn, FadeOut, Create, Write, LaggedStart, Transform, ReplacementTransform,
    SurroundingRectangle, RoundedRectangle,
    BLUE, RED, WHITE, YELLOW, GREY, GREEN, ORANGE, PURPLE, BLACK, TEAL,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    PI, config,
)
import numpy as np

from components import (
    AntennaPanel,
    BG_COLOR, TEXT_COLOR, HIGHLIGHT,
    ACCENT_BLUE, ACCENT_RED, CDM_COLORS,
)

T_HOLD  = 1.0
T_FAST  = 0.35
T_WRITE = 0.8

# Quadrant colours for the 4×32-port resources
Q_COLORS = [CDM_COLORS[0], CDM_COLORS[2], CDM_COLORS[4], CDM_COLORS[6]]


class Rel19Scene(Scene):

    def construct(self):
        self.camera.background_color = BG_COLOR

        # ------------------------------------------------------------------
        # BEAT 1: Panel divided into 4 quadrants — Rel-15 approach
        # ------------------------------------------------------------------
        # NARRATION: "Before Release 19, covering a 128-antenna panel meant
        #             using four separate 32-port CSI-RS resources."

        title = Text("Release 19: 128-Port CSI-RS Resource",
                     font_size=28, color=TEXT_COLOR)
        title.to_edge(UP, buff=0.4)
        self.play(Write(title), run_time=T_WRITE)

        panel = AntennaPanel(rows=8, cols=8, spacing=0.60)
        panel.shift(LEFT * 0.4 + DOWN * 0.15)

        all_elems = [panel._elements[r][c]
                     for r in range(panel.rows)
                     for c in range(panel.cols)]
        for e in all_elems:
            e.set_opacity(0)
        self.add(panel)

        self.play(
            LaggedStart(*[e.animate.set_opacity(1) for e in all_elems],
                        lag_ratio=0.012),
            run_time=1.5,
        )

        # Four coloured overlays — one per 32-port resource
        quadrant_rects = []
        quadrant_labels = []
        for qi, (r_start, c_start) in enumerate([(0,0),(0,4),(4,0),(4,4)]):
            tl = panel._elements[r_start][c_start].get_corner(UP + LEFT)
            br = panel._elements[r_start + 3][c_start + 3].get_corner(DOWN + RIGHT)
            rect = Rectangle(
                width=abs(br[0] - tl[0]),
                height=abs(br[1] - tl[1]),
                fill_color=Q_COLORS[qi],
                fill_opacity=0.35,
                stroke_color=Q_COLORS[qi],
                stroke_width=2,
            )
            rect.move_to((tl + br) / 2)
            lbl = Text(f"32p\nRes {qi+1}", font_size=12, color=Q_COLORS[qi],
                       line_spacing=1.0)
            lbl.move_to(rect.get_center())
            quadrant_rects.append(rect)
            quadrant_labels.append(lbl)

        self.play(
            LaggedStart(*[FadeIn(r) for r in quadrant_rects], lag_ratio=0.2),
            run_time=0.8,
        )
        self.play(
            LaggedStart(*[FadeIn(l) for l in quadrant_labels], lag_ratio=0.2),
            run_time=0.6,
        )

        rel15_txt = Text(
            "Rel-15/16/17: max 32 ports per NZP CSI-RS resource\n"
            "→  4 resources needed for 128-port coverage",
            font_size=18, color=GREY, line_spacing=1.2,
        )
        rel15_txt.to_edge(RIGHT, buff=0.35).shift(UP * 1.5)
        self.play(FadeIn(rel15_txt), run_time=T_FAST)
        self.wait(T_HOLD * 1.5)

        # ------------------------------------------------------------------
        # BEAT 2: All four overlays merge into one — Rel-19
        # ------------------------------------------------------------------
        # NARRATION: "Release 19 adds a new row to Table 7.4.1.5.3-1: p128.
        #             One resource, one configuration, full panel."

        self.play(
            FadeOut(rel15_txt),
            *[FadeOut(l) for l in quadrant_labels],
            run_time=0.4,
        )

        # Merge: shrink all quads to centre, then expand one big overlay
        centre = panel.get_center()
        self.play(
            *[r.animate.move_to(centre).scale(0.05) for r in quadrant_rects],
            run_time=0.7,
        )
        self.play(*[FadeOut(r) for r in quadrant_rects], run_time=0.2)

        # Single big overlay
        big_rect = SurroundingRectangle(panel, color=HIGHLIGHT,
                                        stroke_width=3, buff=0.1)
        big_fill = Rectangle(
            width=big_rect.width, height=big_rect.height,
            fill_color=HIGHLIGHT, fill_opacity=0.22,
            stroke_color=HIGHLIGHT, stroke_width=3,
        )
        big_fill.move_to(big_rect.get_center())

        self.play(Create(big_fill), run_time=0.6)

        # Light up all elements in highlight colour
        self.play(
            LaggedStart(
                *[e.animate.set_color(HIGHLIGHT) for e in all_elems],
                lag_ratio=0.008,
            ),
            run_time=1.0,
        )

        rel19_txt = Text(
            "Rel-19: p128 row added to Table 7.4.1.5.3-1\n"
            "→  one resource, full 128-port panel",
            font_size=20, color=HIGHLIGHT, line_spacing=1.2,
        )
        rel19_txt.to_edge(RIGHT, buff=0.35).shift(UP * 1.5)
        self.play(Write(rel19_txt), run_time=1.0)
        self.wait(T_HOLD * 1.5)

        # ------------------------------------------------------------------
        # BEAT 3: Tradeoff — feedback overhead
        # ------------------------------------------------------------------
        # NARRATION: "Of course, 128 ports means massive feedback overhead.
        #             Rel-19 also introduces compressed codebook feedback
        #             to make this practical."

        self.play(FadeOut(big_fill), FadeOut(rel19_txt), run_time=0.5)

        tradeoff_box = RoundedRectangle(
            width=9.5, height=2.4,
            corner_radius=0.22,
            fill_color="#232340", fill_opacity=1.0,
            stroke_color=ACCENT_RED, stroke_width=2.5,
        )
        tradeoff_box.to_edge(RIGHT, buff=0.3).shift(DOWN * 0.5)
        tradeoff_text = Text(
            "Tradeoff:\n"
            "128-port feedback overhead is significant.\n"
            "Rel-19 also introduces compressed codebook\n"
            "feedback to keep uplink cost manageable.",
            font_size=19, color=TEXT_COLOR, line_spacing=1.25,
        )
        tradeoff_text.move_to(tradeoff_box.get_center())

        self.play(Create(tradeoff_box), run_time=0.5)
        self.play(Write(tradeoff_text), run_time=1.2)
        self.wait(T_HOLD * 2)

        self.play(FadeOut(VGroup(*self.mobjects)), run_time=0.7)
