"""
scene4b_cdm_walsh.py — CDM Walsh Codes: How Ports Share REs (~3 min)

Narrative:
  CDM (Code Division Multiplexing) lets multiple ports occupy the SAME
  resource elements without interfering — via orthogonal Walsh-Hadamard
  spreading codes.

  Walk from FD-CDM2 (2×2) → CDM4 (2×2 FD × 2×2 TD Kronecker) → CDM8.

Render independently:
  manim -pql scenes/scene4b_cdm_walsh.py CDMWalshScene
"""

from manim import (
    Scene, VGroup, Text, MathTex, Matrix, Rectangle, Arrow, Brace,
    FadeIn, FadeOut, Create, Write, LaggedStart, Indicate,
    SurroundingRectangle, RoundedRectangle, TransformMatchingShapes,
    BLUE, RED, WHITE, YELLOW, GREY, GREEN, ORANGE, PURPLE, BLACK, TEAL,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    PI, config,
)
import numpy as np

from components import (
    CDMGroupBox, BG_COLOR, TEXT_COLOR, HIGHLIGHT,
    ACCENT_BLUE, ACCENT_RED, CDM_COLORS,
)

T_HOLD  = 1.0
T_FAST  = 0.35
T_WRITE = 0.8


class CDMWalshScene(Scene):

    def construct(self):
        self.camera.background_color = BG_COLOR

        # ------------------------------------------------------------------
        # BEAT 1: The collision problem
        # ------------------------------------------------------------------
        # NARRATION: "Two ports, same RE.  Collision?  Not if they use
        #             orthogonal codes."

        title = Text("CDM Walsh Codes — How Ports Share REs",
                     font_size=28, color=TEXT_COLOR)
        title.to_edge(UP, buff=0.4)
        self.play(Write(title), run_time=T_WRITE)

        re_left  = self._re_box(ACCENT_BLUE, "Port 0")
        re_right = self._re_box(ACCENT_RED,  "Port 1")
        re_left.shift(LEFT * 2.5 + DOWN * 0.5)
        re_right.shift(RIGHT * 2.5 + DOWN * 0.5)

        collision_lbl = Text("Same RE?", font_size=22, color=YELLOW)
        collision_lbl.move_to(DOWN * 0.5)

        self.play(FadeIn(re_left), FadeIn(re_right), run_time=0.6)
        self.play(
            re_left.animate.move_to(DOWN * 0.5),
            re_right.animate.move_to(DOWN * 0.5),
            run_time=0.7,
        )
        self.play(Write(collision_lbl), run_time=0.5)
        self.wait(0.5)

        solve_lbl = Text("Orthogonal spreading codes!",
                         font_size=22, color=HIGHLIGHT)
        solve_lbl.next_to(collision_lbl, DOWN, buff=0.4)
        self.play(
            FadeOut(collision_lbl),
            FadeIn(solve_lbl),
            re_left.animate.set_opacity(0.3),
            re_right.animate.set_opacity(0.3),
            run_time=0.6,
        )
        self.wait(T_HOLD)
        self.play(FadeOut(VGroup(re_left, re_right, solve_lbl, title)),
                  run_time=0.5)

        # ------------------------------------------------------------------
        # BEAT 2: FD-CDM2 — the 2×2 Walsh matrix
        # ------------------------------------------------------------------
        # NARRATION: "Start with FD-CDM2: two subcarriers, two ports, 2×2 Walsh."

        sec2_title = Text("FD-CDM2: two ports, two subcarriers",
                          font_size=26, color=ACCENT_BLUE)
        sec2_title.to_edge(UP, buff=0.4)
        self.play(Write(sec2_title), run_time=T_WRITE)

        # 2×2 Walsh (Hadamard) matrix
        H2 = MathTex(
            r"H_2 = \begin{pmatrix} +1 & +1 \\ +1 & -1 \end{pmatrix}",
            font_size=38, color=TEXT_COLOR,
        )
        H2.shift(LEFT * 2.5)

        self.play(Write(H2), run_time=1.0)

        # Row annotations
        p0_lbl = Text("Port 0: [+1, +1]", font_size=20, color=ACCENT_BLUE)
        p1_lbl = Text("Port 1: [+1, −1]", font_size=20, color=ACCENT_RED)
        p0_lbl.next_to(H2, RIGHT, buff=0.8).shift(UP * 0.45)
        p1_lbl.next_to(H2, RIGHT, buff=0.8).shift(DOWN * 0.45)
        self.play(FadeIn(p0_lbl), FadeIn(p1_lbl), run_time=0.6)

        # Visualise spreading on two sub-REs
        re0a = self._mini_re("+1", ACCENT_BLUE)
        re0b = self._mini_re("+1", ACCENT_BLUE)
        re1a = self._mini_re("+1", ACCENT_RED)
        re1b = self._mini_re("−1", ACCENT_RED)

        re0a.shift(LEFT * 2.5 + DOWN * 2.2)
        re0b.next_to(re0a, RIGHT, buff=0.1)
        re1a.next_to(re0a, DOWN, buff=0.1)
        re1b.next_to(re1a, RIGHT, buff=0.1)

        k0_lbl = Text("k'=0", font_size=12, color=GREY)
        k1_lbl = Text("k'=1", font_size=12, color=GREY)
        k0_lbl.next_to(re0a, DOWN, buff=0.1)
        k1_lbl.next_to(re0b, DOWN, buff=0.1)

        self.play(
            FadeIn(re0a), FadeIn(re0b),
            FadeIn(re1a), FadeIn(re1b),
            FadeIn(k0_lbl), FadeIn(k1_lbl),
            run_time=0.6,
        )

        orth_txt = MathTex(
            r"\langle \mathbf{w}_0, \mathbf{w}_1 \rangle = 0 \quad \text{(orthogonal)}",
            font_size=26, color=HIGHLIGHT,
        )
        orth_txt.next_to(re0a, DOWN, buff=0.55)
        self.play(Write(orth_txt), run_time=0.8)
        self.wait(T_HOLD)

        self.play(FadeOut(VGroup(
            sec2_title, H2, p0_lbl, p1_lbl,
            re0a, re0b, re1a, re1b, k0_lbl, k1_lbl, orth_txt,
        )), run_time=0.5)

        # ------------------------------------------------------------------
        # BEAT 3: CDM4 — Kronecker product
        # ------------------------------------------------------------------
        # NARRATION: "CDM4 combines FD-CDM2 with TD-CDM2 via a Kronecker product,
        #             giving four orthogonal codes across 2 subcarriers × 2 symbols."

        sec3_title = Text("CDM4: FD-CDM2 ⊗ TD-CDM2  →  4 ports",
                          font_size=26, color=GREEN)
        sec3_title.to_edge(UP, buff=0.4)
        self.play(Write(sec3_title), run_time=T_WRITE)

        kron_eq = MathTex(
            r"H_4 = H_2^{(\text{FD})} \otimes H_2^{(\text{TD})}",
            r"= \begin{pmatrix}+1&+1&+1&+1\\+1&-1&+1&-1\\+1&+1&-1&-1\\+1&-1&-1&+1\end{pmatrix}",
            font_size=28, color=TEXT_COLOR,
        )
        kron_eq.shift(DOWN * 0.3)
        self.play(Write(kron_eq[0]), run_time=0.8)
        self.wait(0.5)
        self.play(Write(kron_eq[1]), run_time=1.2)
        self.wait(T_HOLD)
        self.play(FadeOut(VGroup(sec3_title, kron_eq)), run_time=0.5)

        # ------------------------------------------------------------------
        # BEAT 4: CDM8 — 2×4 structure
        # ------------------------------------------------------------------
        # NARRATION: "CDM8 extends to FD-CDM2 × TD-CDM4: 2 subcarriers × 4 symbols,
        #             8 orthogonal codes."

        sec4_title = Text("CDM8: FD-CDM2 × TD-CDM4  →  8 ports per cluster",
                          font_size=24, color=CDM_COLORS[0])
        sec4_title.to_edge(UP, buff=0.4)
        self.play(Write(sec4_title), run_time=T_WRITE)

        # Show the 4 CDM groups side by side
        groups = VGroup()
        for g in range(4):
            box = CDMGroupBox(group_index=g, cell_size=0.5)
            groups.add(box)

        groups.arrange(RIGHT, buff=0.45)
        groups.shift(DOWN * 0.4)
        self.play(
            LaggedStart(*[FadeIn(b) for b in groups], lag_ratio=0.2),
            run_time=1.0,
        )

        # Walsh equation
        walsh_eq = MathTex(
            r"a_p(k,l) = \beta \cdot w_f(k') \cdot w_t(l') \cdot r(2n+k')",
            font_size=24, color=HIGHLIGHT,
        )
        walsh_kl = MathTex(
            r"k' \in \{0,1\}, \quad l' \in \{0,1,2,3\}",
            font_size=22, color=TEXT_COLOR,
        )
        walsh_eq.next_to(groups, UP, buff=0.45)
        walsh_kl.next_to(walsh_eq, DOWN, buff=0.2)

        self.play(Write(walsh_eq), run_time=1.0)
        self.play(Write(walsh_kl), run_time=0.8)
        self.wait(T_HOLD)

        # ------------------------------------------------------------------
        # BEAT 5: Reference table for CDM types (38.211 Tables 7.4.1.5.3-3 to -5)
        # ------------------------------------------------------------------
        # NARRATION: "The exact Walsh code values are tabulated in 38.211,
        #             Tables 7.4.1.5.3-3 through -5."

        ref_tbl = self._ref_table()
        ref_tbl.scale(0.75)
        ref_tbl.to_edge(RIGHT, buff=0.4)

        self.play(
            FadeOut(walsh_eq), FadeOut(walsh_kl),
            FadeIn(ref_tbl),
            run_time=0.7,
        )
        self.wait(T_HOLD)

        # ------------------------------------------------------------------
        # BEAT 6: Key insight callout
        # ------------------------------------------------------------------
        # NARRATION: "Key insight: CDM8 is exactly what makes 32 ports possible
        #             in a single-density resource — 4 RE groups × 8 Walsh codes."

        self.play(FadeOut(VGroup(sec4_title, groups, ref_tbl)), run_time=0.5)

        callout = RoundedRectangle(
            width=10.2, height=2.0,
            corner_radius=0.22,
            fill_color="#232340", fill_opacity=1.0,
            stroke_color=HIGHLIGHT, stroke_width=2.5,
        )
        callout_text = Text(
            "CDM8 is what makes 32 ports possible\n"
            "in a single-density resource:\n"
            "4 RE groups  ×  8 Walsh codes  =  32 ports",
            font_size=24, color=TEXT_COLOR, line_spacing=1.3,
        )
        callout_text.move_to(callout.get_center())
        self.play(Create(callout), run_time=0.5)
        self.play(Write(callout_text), run_time=1.2)
        self.wait(T_HOLD * 2.5)

        self.play(FadeOut(VGroup(callout, callout_text)), run_time=0.7)

    # ------------------------------------------------------------------
    def _re_box(self, color, label: str) -> VGroup:
        box = Rectangle(width=1.5, height=1.0,
                        fill_color=color, fill_opacity=0.3,
                        stroke_color=color, stroke_width=2)
        txt = Text(label, font_size=18, color=color)
        txt.move_to(box.get_center())
        return VGroup(box, txt)

    def _mini_re(self, sign: str, color) -> VGroup:
        box = Rectangle(width=0.55, height=0.55,
                        fill_color=color, fill_opacity=0.4,
                        stroke_color=color, stroke_width=1.5)
        lbl = Text(sign, font_size=16, color=WHITE)
        lbl.move_to(box.get_center())
        return VGroup(box, lbl)

    def _ref_table(self) -> VGroup:
        """Compact reference table for CDM type vs wf/wt dimensions."""
        rows = [
            ["CDM type", "FD spread", "TD spread", "Ports"],
            ["No CDM",   "k'=0",      "l'=0",      "1"],
            ["CDM2",     "k'∈{0,1}",  "l'=0",      "2"],
            ["CDM4",     "k'∈{0,1}",  "l'∈{0,1}",  "4"],
            ["CDM8",     "k'∈{0,1}",  "l'∈{0..3}", "8"],
        ]
        grp = VGroup()
        cell_w, cell_h = 2.0, 0.45
        for r_idx, row in enumerate(rows):
            for c_idx, cell_txt in enumerate(row):
                color = ACCENT_BLUE if r_idx == 0 else (
                    HIGHLIGHT if r_idx == 4 else TEXT_COLOR)
                txt = Text(cell_txt, font_size=14, color=color)
                rect = Rectangle(width=cell_w, height=cell_h,
                                  fill_color="#232340", fill_opacity=0.9,
                                  stroke_color=GREY, stroke_width=0.8)
                rect.move_to(np.array([c_idx * cell_w, -r_idx * cell_h, 0]))
                txt.move_to(rect.get_center())
                grp.add(VGroup(rect, txt))

        tbl_title = Text("38.211 Table 7.4.1.5.3-3/4/5 (summary)",
                         font_size=14, color=GREY)
        tbl_title.next_to(grp, UP, buff=0.2)
        grp.add(tbl_title)
        return grp.center()
