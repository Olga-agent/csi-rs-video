"""
scene2_resource_grid.py — The Resource Grid: Where CSI-RS Lives (~3 min)

Narrative:
  Establish the OFDM canvas, then show how 3GPP Table 7.4.1.5.3-1 maps
  to Resource Elements via three RRC knobs:
    - frequencyDomainAllocation (bitmap)
    - firstOFDMSymbolInTimeDomain
    - density

Render independently:
  manim -pql scenes/scene2_resource_grid.py ResourceGridScene
"""

from manim import (
    Scene, VGroup, Text, MathTex, Arrow, Brace, Rectangle,
    FadeIn, FadeOut, Create, Write, LaggedStart, Indicate,
    SurroundingRectangle, RoundedRectangle,
    BLUE, RED, WHITE, YELLOW, GREY, GREEN, ORANGE, PURPLE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    PI, config,
)
import numpy as np

from components import (
    ResourceGrid, BitmapDecoder, axis_labels_for_grid,
    BG_COLOR, TEXT_COLOR, HIGHLIGHT, ACCENT_BLUE, ACCENT_RED,
    GRID_DEFAULT, GRID_OUTLINE,
)

T_HOLD  = 1.0
T_FAST  = 0.35
T_WRITE = 0.9


class ResourceGridScene(Scene):

    def construct(self):
        self.camera.background_color = BG_COLOR

        # ------------------------------------------------------------------
        # BEAT 1: Draw the resource grid + axis labels
        # ------------------------------------------------------------------
        # NARRATION: "In 5G NR, data and reference signals live on an OFDM
        #             resource grid.  One PRB spans 12 subcarriers in frequency
        #             and 14 OFDM symbols in time."

        section = Text("The OFDM Resource Grid", font_size=30, color=TEXT_COLOR)
        section.to_edge(UP, buff=0.45)
        self.play(Write(section), run_time=T_WRITE)

        grid = ResourceGrid(cell_size=0.36)
        grid.shift(DOWN * 0.15)
        axes = axis_labels_for_grid(grid)

        self.play(Create(grid), run_time=1.2)
        self.play(FadeIn(axes), run_time=0.5)

        # Tick labels for k=0 and k=11
        k0_lbl  = Text("k=0",  font_size=14, color=GREY)
        k11_lbl = Text("k=11", font_size=14, color=GREY)
        l0_lbl  = Text("l=0",  font_size=14, color=GREY)
        l13_lbl = Text("l=13", font_size=14, color=GREY)

        k0_lbl.next_to(grid.get_cell(0, 0),   LEFT, buff=0.15)
        k11_lbl.next_to(grid.get_cell(11, 0),  LEFT, buff=0.15)
        l0_lbl.next_to(grid.get_cell(0, 0),   DOWN, buff=0.15)
        l13_lbl.next_to(grid.get_cell(0, 13), DOWN, buff=0.15)

        self.play(
            FadeIn(k0_lbl), FadeIn(k11_lbl),
            FadeIn(l0_lbl), FadeIn(l13_lbl),
            run_time=0.5,
        )
        self.wait(T_HOLD)

        # ------------------------------------------------------------------
        # BEAT 2: Highlight one full PRB
        # ------------------------------------------------------------------
        # NARRATION: "This entire grid is one PRB — 12 subcarriers wide."

        prb_box = SurroundingRectangle(
            grid, color=HIGHLIGHT, stroke_width=2.5, buff=0.04,
        )
        prb_lbl = Text("1 PRB = 12 subcarriers × 14 symbols",
                       font_size=18, color=HIGHLIGHT)
        prb_lbl.next_to(prb_box, DOWN, buff=0.35)
        self.play(Create(prb_box), run_time=0.5)
        self.play(FadeIn(prb_lbl), run_time=T_FAST)
        self.wait(T_HOLD)
        self.play(FadeOut(prb_box), FadeOut(prb_lbl), run_time=0.4)

        # ------------------------------------------------------------------
        # BEAT 3a: RRC knob 1 — frequencyDomainAllocation (bitmap)
        # ------------------------------------------------------------------
        # NARRATION: "The first knob — frequencyDomainAllocation — is a bitmap.
        #             Each '1' bit selects a subcarrier within the PRB."

        self.play(
            FadeOut(section), FadeOut(axes),
            FadeOut(k0_lbl), FadeOut(k11_lbl),
            FadeOut(l0_lbl), FadeOut(l13_lbl),
            run_time=0.4,
        )

        knob1_title = Text("RRC knob 1: frequencyDomainAllocation",
                           font_size=24, color=ACCENT_BLUE)
        knob1_title.to_edge(UP, buff=0.45)
        self.play(Write(knob1_title), run_time=T_WRITE)

        # Show the bitmap string
        bitmap_str = "010101"   # Row-18 example (6-bit, "other" type)
        bitmap = BitmapDecoder(bitmap_str, bit_spacing=0.6)
        bitmap.scale(0.9)
        bitmap.next_to(grid, UP, buff=0.5)

        bitmap_lbl = Text(f'frequencyDomainAllocation = "{bitmap_str}"',
                          font_size=18, color=TEXT_COLOR)
        bitmap_lbl.next_to(bitmap, UP, buff=0.25)

        self.play(FadeIn(bitmap_lbl), FadeIn(bitmap), run_time=0.6)
        self.wait(0.4)

        # Animate decoding
        formula_fd = MathTex(r"k = 2 \cdot i \quad (i = \text{bit index})",
                             font_size=24, color=HIGHLIGHT)
        formula_fd.to_edge(RIGHT, buff=0.5).shift(UP * 1.5)
        self.play(Write(formula_fd), run_time=0.8)

        arrows_fd, sc_labels = bitmap.animate_decode(self, resource_grid=None)

        # Light corresponding subcarriers in grid (k = 0, 4, 8 for bits 0,2,4 → but
        # bits 1,3,5 are set → k = 2,6,10)
        active_k = [2, 6, 10]
        for k in active_k:
            for l in range(ResourceGrid.N_SYM):
                self.play(
                    grid.get_cell(k, l).animate.set_fill(ACCENT_BLUE, opacity=0.6),
                    run_time=0.04,
                )
        self.wait(T_HOLD)

        # Reset and clean up
        reset = [grid.get_cell(k, l).animate.set_fill(GRID_DEFAULT, opacity=0.85)
                 for k in active_k for l in range(ResourceGrid.N_SYM)]
        self.play(*reset, FadeOut(sc_labels),
                  FadeOut(formula_fd), FadeOut(bitmap_lbl), FadeOut(bitmap),
                  FadeOut(knob1_title), run_time=0.6)

        # ------------------------------------------------------------------
        # BEAT 3b: RRC knob 2 — firstOFDMSymbolInTimeDomain
        # ------------------------------------------------------------------
        # NARRATION: "The second knob selects which OFDM symbol column to use."

        knob2_title = Text("RRC knob 2: firstOFDMSymbolInTimeDomain",
                           font_size=24, color=ACCENT_RED)
        knob2_title.to_edge(UP, buff=0.45)
        self.play(Write(knob2_title), run_time=T_WRITE)

        l0 = 4   # example
        arrow_l0 = Arrow(
            grid.get_cell(11, l0).get_top() + UP * 0.55,
            grid.get_cell(11, l0).get_top(),
            color=ACCENT_RED,
            stroke_width=3,
            max_tip_length_to_length_ratio=0.2,
        )
        lbl_l0 = Text(f"l₀ = {l0}", font_size=20, color=ACCENT_RED)
        lbl_l0.next_to(arrow_l0.get_start(), UP, buff=0.1)

        self.play(Create(arrow_l0), Write(lbl_l0), run_time=0.7)

        highlight_col = grid.highlight_row(l0, color=ACCENT_RED)
        self.play(*highlight_col, run_time=0.6)
        self.wait(T_HOLD)

        # Reset
        reset2 = grid.highlight_row(l0, color=GRID_DEFAULT)
        self.play(*reset2, FadeOut(arrow_l0), FadeOut(lbl_l0),
                  FadeOut(knob2_title), run_time=0.5)

        # ------------------------------------------------------------------
        # BEAT 3c: RRC knob 3 — density
        # ------------------------------------------------------------------
        # NARRATION: "The third knob is density — how many RE clusters per PRB."

        knob3_title = Text("RRC knob 3: density",
                           font_size=24, color=YELLOW)
        knob3_title.to_edge(UP, buff=0.45)
        self.play(Write(knob3_title), run_time=T_WRITE)

        # density = 1: one RE per PRB (at k = 6, centre)
        d1_label = Text("density = 1: one cluster per PRB", font_size=18, color=YELLOW)
        d1_label.to_edge(RIGHT, buff=0.5).shift(UP * 2.0)
        self.play(FadeIn(d1_label), run_time=T_FAST)

        d1_cells = []
        for k in [6]:  # 1 subcarrier position
            for l in [4]:
                d1_cells.append((k, l))
                self.play(
                    grid.get_cell(k, l).animate.set_fill(YELLOW, opacity=0.9),
                    run_time=0.3,
                )
        self.wait(0.5)

        # Reset density=1
        self.play(*[grid.get_cell(k, l).animate.set_fill(GRID_DEFAULT, opacity=0.85)
                    for k, l in d1_cells], run_time=0.3)

        # density = 3: three RE positions per PRB
        d3_label = Text("density = 3: three clusters per PRB", font_size=18, color=ORANGE)
        d3_label.next_to(d1_label, DOWN, buff=0.3)
        self.play(FadeIn(d3_label), run_time=T_FAST)

        d3_cells = [(2, 4), (6, 4), (10, 4)]
        for k, l in d3_cells:
            self.play(
                grid.get_cell(k, l).animate.set_fill(ORANGE, opacity=0.9),
                run_time=0.25,
            )
        self.wait(T_HOLD)

        # Reset density=3
        self.play(*[grid.get_cell(k, l).animate.set_fill(GRID_DEFAULT, opacity=0.85)
                    for k, l in d3_cells],
                  FadeOut(d1_label), FadeOut(d3_label), FadeOut(knob3_title),
                  run_time=0.5)

        # ------------------------------------------------------------------
        # BEAT 4: General formula
        # ------------------------------------------------------------------
        # NARRATION: "Putting it together: subcarrier k is determined by the
        #             bitmap offset k-bar, plus the CDM spreading index k',
        #             plus a PRB offset 12n."

        formula_title = Text("General RE position formula (38.211 §7.4.1.5.3)",
                             font_size=22, color=TEXT_COLOR)
        formula_title.to_edge(UP, buff=0.45)
        self.play(Write(formula_title), run_time=T_WRITE)

        # Step 1: words
        word_k = Text(
            "k  =  k̄ (from bitmap)  +  k' (CDM spread)  +  12n (PRB offset)",
            font_size=20, color=ACCENT_BLUE,
        )
        word_l = Text(
            "l  =  l̄ (symbol index)  +  l' (CDM spread)",
            font_size=20, color=ACCENT_RED,
        )
        word_k.next_to(grid, UP, buff=0.55)
        word_l.next_to(word_k, UP, buff=0.3)

        self.play(Write(word_l), run_time=0.8)
        self.play(Write(word_k), run_time=0.8)
        self.wait(T_HOLD)

        # Step 2: LaTeX symbols
        eq_k = MathTex(
            r"k = \bar{k} + k' + 12n",
            font_size=36, color=ACCENT_BLUE,
        )
        eq_l = MathTex(
            r"l = \bar{l} + l'",
            font_size=36, color=ACCENT_RED,
        )
        eq_k.next_to(grid, UP, buff=0.55)
        eq_l.next_to(eq_k, UP, buff=0.3)

        self.play(
            FadeOut(word_k), FadeOut(word_l), run_time=0.4,
        )
        self.play(Write(eq_l), Write(eq_k), run_time=1.0)
        self.wait(T_HOLD * 1.5)

        self.play(FadeOut(VGroup(*self.mobjects)), run_time=0.8)
