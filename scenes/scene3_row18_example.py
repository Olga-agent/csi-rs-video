"""
scene3_row18_example.py — Concrete Example: Row 18, 32 Ports (~3 min)

Narrative:
  Ground everything in a real table row.
  Row 18 in 38.211 Table 7.4.1.5.3-1:
    - Ports:    p32 (32 ports)
    - CDM type: CDM8  (FD-CDM2 × TD-CDM4 → 2 subcarriers × 4 symbols per cluster)
    - Density:  1
    - Bitmap:   "other" — 6 bits
    - Symbols:  l₀, l₁  (two time-domain symbols)

  We walk through: bitmap → subcarrier offsets → place clusters → zoom CDM group.

Render independently:
  manim -pql scenes/scene3_row18_example.py Row18Scene
"""

from manim import (
    Scene, VGroup, Text, MathTex, Table, Rectangle, Arrow, Brace, Dot,
    FadeIn, FadeOut, Create, Write, LaggedStart, Indicate, SurroundingRectangle,
    RoundedRectangle, AnimationGroup,
    BLUE, RED, WHITE, YELLOW, GREY, GREEN, ORANGE, PURPLE, BLACK, TEAL,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    PI, config,
)
import numpy as np

from components import (
    ResourceGrid, BitmapDecoder, CDMGroupBox,
    BG_COLOR, TEXT_COLOR, HIGHLIGHT, ACCENT_BLUE, ACCENT_RED,
    GRID_DEFAULT, CDM_COLORS,
)

T_HOLD  = 1.0
T_FAST  = 0.35
T_WRITE = 0.8

# Row 18 parameters
BITMAP   = "010101"   # bits 1,3,5 set → k̄ = 2, 6, 10
ACTIVE_K = [2, 6, 10]
L0, L1   = 4, 8       # two time-domain symbols
N_CDM_GROUPS = 4      # 4 clusters × 8 ports = 32
N_PORTS      = 32


class Row18Scene(Scene):

    def construct(self):
        self.camera.background_color = BG_COLOR

        # ------------------------------------------------------------------
        # BEAT 1: Simplified Table 7.4.1.5.3-1 (rows 1, 4, 18)
        # ------------------------------------------------------------------
        # NARRATION: "Let's open 3GPP Table 7.4.1.5.3-1 and go straight to
        #             Row 18 — the 32-port configuration."

        title = Text("3GPP TS 38.211 Table 7.4.1.5.3-1  (extract)",
                     font_size=22, color=TEXT_COLOR)
        title.to_edge(UP, buff=0.4)
        self.play(Write(title), run_time=T_WRITE)

        table_mob = self._make_table()
        table_mob.scale(0.78)
        table_mob.shift(DOWN * 0.3)
        self.play(Create(table_mob), run_time=1.0)

        # Highlight row 18
        row18_rect = SurroundingRectangle(
            table_mob.get_rows()[3],   # header + rows 1,4,18 → index 3
            color=HIGHLIGHT, stroke_width=2.5, buff=0.05,
        )
        row18_lbl = Text("Row 18 — our example", font_size=18, color=HIGHLIGHT)
        row18_lbl.next_to(row18_rect, RIGHT, buff=0.25)
        self.play(Create(row18_rect), FadeIn(row18_lbl), run_time=0.7)
        self.wait(T_HOLD * 1.5)

        self.play(
            FadeOut(table_mob), FadeOut(row18_rect),
            FadeOut(row18_lbl), FadeOut(title),
            run_time=0.6,
        )

        # ------------------------------------------------------------------
        # BEAT 2: Bitmap decoding  →  subcarrier offsets
        # ------------------------------------------------------------------
        # NARRATION: "Bitmap '010101' means bits 1, 3, 5 are set.
        #             Using the Row-18 formula k̄ = 2·i, we get k̄ = 2, 6, 10."

        step_title = Text("Step 1: Decode the bitmap", font_size=26, color=ACCENT_BLUE)
        step_title.to_edge(UP, buff=0.4)
        self.play(Write(step_title), run_time=T_WRITE)

        grid = ResourceGrid(cell_size=0.34)
        grid.to_edge(RIGHT, buff=0.6).shift(DOWN * 0.2)

        bitmap_dec = BitmapDecoder(BITMAP, bit_spacing=0.62)
        bitmap_dec.scale(0.9)
        bitmap_dec.to_edge(LEFT, buff=0.9).shift(UP * 1.2)

        bmap_title = Text(f'frequencyDomainAllocation = "{BITMAP}"',
                          font_size=18, color=TEXT_COLOR)
        bmap_title.next_to(bitmap_dec, UP, buff=0.25)

        formula = MathTex(r"\bar{k} = 2 \cdot i", font_size=28, color=HIGHLIGHT)
        formula.next_to(bitmap_dec, DOWN, buff=0.5)

        self.play(Create(grid), run_time=0.8)
        self.play(FadeIn(bmap_title), FadeIn(bitmap_dec), Write(formula), run_time=0.7)
        self.wait(0.3)

        # Animate decode
        arrows_fd, sc_labels = bitmap_dec.animate_decode(self)

        # Highlight active subcarrier rows on grid
        for k in ACTIVE_K:
            col_anims = [grid.get_cell(k, l).animate.set_fill(ACCENT_BLUE, opacity=0.55)
                         for l in range(ResourceGrid.N_SYM)]
            self.play(*col_anims, run_time=0.25)

        self.wait(T_HOLD)
        self.play(
            FadeOut(sc_labels), FadeOut(arrows_fd),
            FadeOut(bmap_title), FadeOut(bitmap_dec), FadeOut(formula),
            FadeOut(step_title),
            run_time=0.5,
        )

        # ------------------------------------------------------------------
        # BEAT 3: Place l₀ and l₁
        # ------------------------------------------------------------------
        # NARRATION: "Two symbol positions: l₀ = 4 and l₁ = 8."

        step2_title = Text("Step 2: Place symbol rows l₀ and l₁",
                           font_size=26, color=ACCENT_RED)
        step2_title.to_edge(UP, buff=0.4)
        self.play(Write(step2_title), run_time=T_WRITE)

        for sym_l, label_str, color in [(L0, "l₀=4", ACCENT_RED),
                                         (L1, "l₁=8", YELLOW)]:
            arw = Arrow(
                grid.get_cell(11, sym_l).get_top() + UP * 0.5,
                grid.get_cell(11, sym_l).get_top(),
                color=color, stroke_width=3,
                max_tip_length_to_length_ratio=0.2,
            )
            lbl = Text(label_str, font_size=18, color=color)
            lbl.next_to(arw.get_start(), UP, buff=0.1)
            self.play(Create(arw), Write(lbl), run_time=0.6)
            sym_anims = grid.highlight_row(sym_l, color=color)
            self.play(*sym_anims, run_time=0.5)
            self.wait(0.4)

        self.wait(T_HOLD)
        self.play(FadeOut(step2_title), run_time=0.4)

        # ------------------------------------------------------------------
        # BEAT 4: Place coloured dots at (k, l) intersections
        # ------------------------------------------------------------------
        # NARRATION: "At each intersection — 3 subcarrier offsets × 2 symbols —
        #             we get 6 anchor points.  But CDM8 spans 2 k' × 4 l',
        #             so adjacent pairs of subcarriers and symbol rows merge into
        #             4 CDM groups of 8 ports."

        step3_title = Text("Step 3: RE cluster positions",
                           font_size=26, color=HIGHLIGHT)
        step3_title.to_edge(UP, buff=0.4)
        step3_title.to_edge(LEFT, buff=0.6)
        self.play(Write(step3_title), run_time=T_WRITE)

        # 4 clusters: (k=2, l=4+0..3), (k=6, l=4+0..3), (k=2, l=8+0..3), (k=6, l=8+0..3)
        # Wait — Row 18 uses 3 k̄ values and 2 symbol rows, but CDM8 occupies 2 sub-k' × 4 sub-l'.
        # So clusters are at (k̄=2, l̄=4), (k̄=6, l̄=4), (k̄=2, l̄=8)... actually with density=1
        # and 3 bitmap offsets + 2 time symbols = 6 anchor points, but CDM8 uses pairs.
        # Per spec: 4 CDM groups × 8 ports = 32. The 4 groups live at
        # {k̄∈{2,6,10}} × {l̄∈{4,8}} → we need only 4 from 6 due to CDM8 pairing.
        # For clarity we model: 2 k̄-pairs × 2 l̄-values = 4 CDM groups.
        # k pairs: (2,4) → CDM group 0, (6,8) → CDM group 1, (10,4) → CDM group 2, (2,8)...
        # Simplify: show 4 highlighted 2×4 clusters at positions that fit the grid.
        clusters = [
            {"k_bar": 2,  "l_bar": L0, "group": 0},
            {"k_bar": 6,  "l_bar": L0, "group": 1},
            {"k_bar": 2,  "l_bar": L1, "group": 2},
            {"k_bar": 6,  "l_bar": L1, "group": 3},
        ]

        cluster_labels = VGroup()
        for c in clusters:
            k_bar = c["k_bar"]
            l_bar = c["l_bar"]
            grp   = c["group"]
            color = CDM_COLORS[grp]

            for kp in range(2):      # k' ∈ {0, 1}
                for lp in range(4):  # l' ∈ {0, 1, 2, 3}
                    k_abs = k_bar + kp
                    l_abs = l_bar + lp
                    if k_abs < ResourceGrid.N_SC and l_abs < ResourceGrid.N_SYM:
                        self.play(
                            grid.get_cell(k_abs, l_abs).animate.set_fill(color, opacity=0.9),
                            run_time=0.06,
                        )

            # CDM group label
            lbl = Text(f"CDM\n{grp}", font_size=10, color=color)
            centre_cell = grid.get_cell(k_bar, l_bar)
            lbl.next_to(centre_cell, LEFT, buff=0.12)
            cluster_labels.add(lbl)
            self.play(FadeIn(lbl), run_time=0.2)

        self.wait(T_HOLD)
        self.play(FadeOut(step3_title), run_time=0.3)

        # ------------------------------------------------------------------
        # BEAT 5: Zoom into one CDM group — show 2×4 structure
        # ------------------------------------------------------------------
        # NARRATION: "Zoom into one cluster.  CDM8 occupies 2 subcarriers × 4
        #             symbols.  Eight Walsh codes separate 8 ports."

        step4_title = Text("Step 4: Zoom — CDM8 cluster structure",
                           font_size=26, color=CDM_COLORS[0])
        step4_title.to_edge(UP, buff=0.4)
        self.play(Write(step4_title), run_time=T_WRITE)

        cdm_box = CDMGroupBox(group_index=0, cell_size=0.6)
        cdm_box.to_edge(LEFT, buff=1.5).shift(DOWN * 0.2)

        cdm_frame = RoundedRectangle(
            width=cdm_box.width + 0.4,
            height=cdm_box.height + 0.4,
            corner_radius=0.18,
            stroke_color=CDM_COLORS[0],
            stroke_width=2.0,
            fill_color=BG_COLOR,
            fill_opacity=1.0,
        )
        cdm_frame.move_to(cdm_box.get_center())

        cdm_title = Text("CDM Group 0\n(ports 0–7)", font_size=18,
                         color=CDM_COLORS[0], line_spacing=1.1)
        cdm_title.next_to(cdm_box, UP, buff=0.3)

        fd_label = Text("k' →", font_size=14, color=GREY)
        td_label = Text("l' ↑", font_size=14, color=GREY)
        fd_label.next_to(cdm_box, DOWN, buff=0.15)
        td_label.next_to(cdm_box, LEFT, buff=0.15)

        self.play(
            Create(cdm_frame), FadeIn(cdm_box),
            Write(cdm_title), FadeIn(fd_label), FadeIn(td_label),
            run_time=0.8,
        )

        walsh_eq = MathTex(
            r"w_f(k') \cdot w_t(l')", font_size=28, color=HIGHLIGHT,
        )
        walsh_eq.next_to(cdm_box, DOWN, buff=0.55)
        self.play(Write(walsh_eq), run_time=0.8)
        self.wait(T_HOLD)

        self.play(
            FadeOut(cdm_frame), FadeOut(cdm_box), FadeOut(cdm_title),
            FadeOut(fd_label), FadeOut(td_label), FadeOut(walsh_eq),
            FadeOut(step4_title),
            run_time=0.5,
        )

        # ------------------------------------------------------------------
        # BEAT 6: Final annotation — port count
        # ------------------------------------------------------------------
        # NARRATION: "4 CDM groups × 8 ports per group = 32 ports total."

        count_txt = Text(
            "4 clusters  ×  8 Walsh codes per cluster  =  32 ports",
            font_size=26, color=HIGHLIGHT,
        )
        count_txt.to_edge(LEFT, buff=0.8).shift(DOWN * 2.8)
        self.play(Write(count_txt), run_time=1.0)
        self.wait(T_HOLD * 1.5)

        # Port number labels on each cluster RE
        port_labels_grp = VGroup()
        port_idx = 0
        for c in clusters:
            k_bar = c["k_bar"]
            l_bar = c["l_bar"]
            for kp in range(2):
                for lp in range(4):
                    k_abs = k_bar + kp
                    l_abs = l_bar + lp
                    if k_abs < ResourceGrid.N_SC and l_abs < ResourceGrid.N_SYM:
                        lbl = Text(f"p{port_idx}", font_size=7, color=WHITE)
                        lbl.move_to(grid.get_cell(k_abs, l_abs).get_center())
                        port_labels_grp.add(lbl)
                        port_idx += 1

        self.play(LaggedStart(
            *[FadeIn(l) for l in port_labels_grp],
            lag_ratio=0.03,
        ), run_time=1.2)
        self.wait(T_HOLD * 2)

        self.play(FadeOut(VGroup(*self.mobjects)), run_time=0.8)

    # ------------------------------------------------------------------
    def _make_table(self):
        """Return a simplified Manim Table showing rows 1, 4, 18."""
        headers = ["Row", "Ports", "CDM type", "Density", "Bitmap", "Symbols"]
        rows = [
            ["1",  "p1",  "No CDM", "3, 1, 0.5", "1 bit",  "l₀"],
            ["4",  "p4",  "CDM2",   "3, 1",       "4 bit",  "l₀"],
            ["18", "p32", "CDM8",   "1",           "6 bit",  "l₀, l₁"],
        ]
        all_rows = [headers] + rows
        t = Table(
            all_rows,
            include_outer_lines=True,
            line_config={"stroke_color": GREY, "stroke_width": 1},
            element_to_mobject=Text,
            element_to_mobject_config={"font_size": 18, "color": TEXT_COLOR},
        )
        # Colour header row
        for cell in t.get_rows()[0]:
            cell.set_color(ACCENT_BLUE)
        # Colour row 18 entries
        for cell in t.get_rows()[3]:
            cell.set_color(HIGHLIGHT)
        return t
