"""
scene1_problem.py — What Problem Does CSI-RS Solve? (~2 min)

Narrative:
  LTE's always-on CRS was wasteful.  5G NR's CSI-RS is configurable
  and targeted — scheduled per-UE, not broadcast everywhere.

Render independently:
  manim -pql scenes/scene1_problem.py ProblemScene
"""

from manim import (
    Scene, VGroup, Rectangle, Text, MathTex, Arrow, Dot,
    FadeIn, FadeOut, Create, Write, Transform, LaggedStart,
    SurroundingRectangle, RoundedRectangle, AnimationGroup,
    BLUE, RED, WHITE, YELLOW, GREY, GREEN, ORANGE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    PI, config,
)
import numpy as np

from components import (
    ResourceGrid, BG_COLOR, TEXT_COLOR, HIGHLIGHT,
    ACCENT_BLUE, ACCENT_RED, GRID_DEFAULT, CDM_COLORS,
)

# Timing constants
T_HOLD   = 1.0
T_FAST   = 0.35
T_WRITE  = 0.9

# Colours for the two grid states
LTE_COLOR = "#E07A5F"    # warm red — "always on, expensive"
NR_COLOR  = "#58A4B0"    # cool blue — "targeted"


class ProblemScene(Scene):

    def construct(self):
        self.camera.background_color = BG_COLOR

        # ------------------------------------------------------------------
        # BEAT 1: LTE resource grid — ALL REs lit (CRS everywhere)
        # ------------------------------------------------------------------
        # NARRATION: "In LTE, Cell-Reference Signals were transmitted on every
        #             subframe, from every antenna port, across the whole band."

        title_lte = Text("LTE: CRS — always-on, every antenna",
                         font_size=26, color=LTE_COLOR)
        title_lte.to_edge(UP, buff=0.45)
        self.play(Write(title_lte), run_time=T_WRITE)

        grid_lte = ResourceGrid(cell_size=0.34)
        grid_lte.shift(DOWN * 0.3)

        # Draw the empty grid first
        self.play(Create(grid_lte), run_time=1.0)
        self.wait(0.3)

        # Light up every RE to represent CRS
        fill_anims = []
        for k in range(ResourceGrid.N_SC):
            for l in range(ResourceGrid.N_SYM):
                fill_anims.append(
                    grid_lte.get_cell(k, l).animate.set_fill(LTE_COLOR, opacity=0.85)
                )
        self.play(LaggedStart(*fill_anims, lag_ratio=0.01), run_time=1.8)
        self.wait(T_HOLD)

        # Annotation: always-on badge
        badge_lte = Text("Always-on  ·  every port  ·  every subframe",
                         font_size=18, color=LTE_COLOR)
        badge_lte.next_to(grid_lte, DOWN, buff=0.35)
        self.play(FadeIn(badge_lte, shift=UP * 0.1), run_time=T_FAST)
        self.wait(T_HOLD)

        # ------------------------------------------------------------------
        # BEAT 2: Morph to 5G NR grid — sparse CSI-RS pattern
        # ------------------------------------------------------------------
        # NARRATION: "5G NR replaced CRS with CSI-RS: configurable, sparse,
        #             targeted at specific UEs."

        self.play(
            FadeOut(title_lte),
            FadeOut(badge_lte),
            run_time=0.5,
        )

        title_nr = Text("5G NR: CSI-RS — configured, targeted",
                        font_size=26, color=NR_COLOR)
        title_nr.to_edge(UP, buff=0.45)
        self.play(Write(title_nr), run_time=T_WRITE)

        # Reset to dark
        reset_anims = []
        for k in range(ResourceGrid.N_SC):
            for l in range(ResourceGrid.N_SYM):
                reset_anims.append(
                    grid_lte.get_cell(k, l).animate.set_fill(GRID_DEFAULT, opacity=0.85)
        )
        self.play(LaggedStart(*reset_anims, lag_ratio=0.008), run_time=1.2)

        # Light only the CSI-RS REs (a realistic sparse pattern: a few symbols)
        # Example: k ∈ {0, 4, 8} at symbols l ∈ {4, 11}
        csi_positions = [(k, l) for k in [0, 4, 8] for l in [4, 11]]
        sparse_anims = []
        for (k, l) in csi_positions:
            sparse_anims.append(
                grid_lte.get_cell(k, l).animate.set_fill(NR_COLOR, opacity=1.0)
            )
        self.play(LaggedStart(*sparse_anims, lag_ratio=0.06), run_time=0.9)

        badge_nr = Text("Configured via RRC  ·  per-UE  ·  sparse",
                        font_size=18, color=NR_COLOR)
        badge_nr.next_to(grid_lte, DOWN, buff=0.35)
        self.play(FadeIn(badge_nr, shift=UP * 0.1), run_time=T_FAST)
        self.wait(T_HOLD * 1.4)

        # ------------------------------------------------------------------
        # BEAT 3: 3-step feedback loop
        # ------------------------------------------------------------------
        # NARRATION: "The gNB transmits CSI-RS pilots.  The UE measures the
        #             channel and reports back.  The gNB uses that report to
        #             beamform."

        self.play(
            FadeOut(grid_lte),
            FadeOut(badge_nr),
            FadeOut(title_nr),
            run_time=0.6,
        )

        loop_title = Text("The CSI-RS Feedback Loop", font_size=30, color=TEXT_COLOR)
        loop_title.to_edge(UP, buff=0.5)
        self.play(Write(loop_title), run_time=T_WRITE)

        # Nodes
        gnb = self._node_box("gNB\n(128 ports)", ACCENT_BLUE, LEFT * 4.2)
        ue  = self._node_box("UE", ACCENT_RED,  RIGHT * 4.2)
        self.play(FadeIn(gnb), FadeIn(ue), run_time=0.6)

        # Step labels and arrows
        steps = [
            ("① CSI-RS pilots", HIGHLIGHT,     gnb.get_right(), ue.get_left(), DOWN * 0.5),
            ("② Channel measurement", NR_COLOR, ue.get_center(),  ue.get_center(), DOWN * 0.0),
            ("③ PMI / CQI / RI report", ACCENT_RED, ue.get_left(),  gnb.get_right(), UP * 0.5),
        ]

        for label_text, color, start, end, offset in steps:
            if label_text.startswith("②"):
                # Local annotation at UE
                meas = Text("Channel\nestimation", font_size=18, color=color,
                            line_spacing=1.1)
                meas.next_to(ue, DOWN, buff=0.45)
                self.play(Write(meas), run_time=0.7)
                self.wait(0.5)
                self.play(FadeOut(meas), run_time=0.3)
            else:
                arrow = Arrow(start + offset, end + offset,
                              color=color, stroke_width=3,
                              max_tip_length_to_length_ratio=0.12)
                lbl = Text(label_text, font_size=18, color=color)
                lbl.next_to(arrow, UP if offset[1] >= 0 else DOWN, buff=0.12)
                self.play(Create(arrow), Write(lbl), run_time=0.8)
                self.wait(0.5)

        self.wait(T_HOLD)

        # Beamform step
        beam_txt = Text("gNB beamforms → spatial gain",
                        font_size=22, color=HIGHLIGHT)
        beam_txt.next_to(gnb, DOWN, buff=0.7)
        self.play(Write(beam_txt), run_time=0.8)
        self.wait(T_HOLD)

        # ------------------------------------------------------------------
        # BEAT 4: Key callout box
        # ------------------------------------------------------------------
        # NARRATION: "CSI-RS is configured per-UE via RRC — it is not mandatory."

        self.play(
            FadeOut(VGroup(*self.mobjects)),
            run_time=0.6,
        )

        callout = RoundedRectangle(
            width=9.5, height=2.2,
            corner_radius=0.25,
            fill_color="#232340",
            fill_opacity=1.0,
            stroke_color=HIGHLIGHT,
            stroke_width=2.5,
        )
        callout_text = Text(
            "CSI-RS is configured per-UE via RRC\n"
            "— not mandatory, not always-on.",
            font_size=28,
            color=TEXT_COLOR,
            line_spacing=1.3,
        )
        callout_text.move_to(callout.get_center())
        callout_group = VGroup(callout, callout_text)

        self.play(Create(callout), run_time=0.6)
        self.play(Write(callout_text), run_time=1.2)
        self.wait(T_HOLD * 2)

        self.play(FadeOut(callout_group), run_time=0.7)

    # ------------------------------------------------------------------
    def _node_box(self, label: str, color, position) -> VGroup:
        box = RoundedRectangle(
            width=1.9, height=1.0,
            corner_radius=0.18,
            fill_color=color,
            fill_opacity=0.25,
            stroke_color=color,
            stroke_width=2,
        )
        txt = Text(label, font_size=20, color=color, line_spacing=1.1)
        txt.move_to(box.get_center())
        grp = VGroup(box, txt)
        grp.move_to(position)
        return grp
