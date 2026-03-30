"""
scene4_antenna_panel.py — From Ports to the Antenna Panel (~3 min)

Narrative:
  Ports are logical abstractions.  Show how they map to a physical 8×8
  dual-polarisation panel.  The CSI-RS doesn't "know" about the physical
  array — it probes logical ports; the precoder maps them.

Render independently:
  manim -pql scenes/scene4_antenna_panel.py AntennaPanelScene
"""

from manim import (
    Scene, VGroup, Text, MathTex, Arrow, Rectangle, Dot,
    FadeIn, FadeOut, Create, Write, LaggedStart, Indicate,
    SurroundingRectangle, RoundedRectangle,
    BLUE, RED, WHITE, YELLOW, GREY, GREEN, ORANGE, PURPLE, BLACK,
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


class AntennaPanelScene(Scene):

    def construct(self):
        self.camera.background_color = BG_COLOR

        # ------------------------------------------------------------------
        # BEAT 1: Show the 8×8 dual-pol panel
        # ------------------------------------------------------------------
        # NARRATION: "Let's look at the physical antenna array — an 8×8 panel
        #             of dual-polarised elements."

        title = Text("From Logical Ports to Physical Antennas",
                     font_size=28, color=TEXT_COLOR)
        title.to_edge(UP, buff=0.4)
        self.play(Write(title), run_time=T_WRITE)

        panel = AntennaPanel(rows=8, cols=8, spacing=0.62)
        panel.shift(LEFT * 0.5 + DOWN * 0.1)

        all_elems = [panel._elements[r][c]
                     for r in range(panel.rows)
                     for c in range(panel.cols)]
        for e in all_elems:
            e.set_opacity(0)
        self.add(panel)

        self.play(
            LaggedStart(*[e.animate.set_opacity(1) for e in all_elems],
                        lag_ratio=0.012),
            run_time=1.8,
        )
        self.wait(0.4)

        # ------------------------------------------------------------------
        # BEAT 2: Explain polarisation colours
        # ------------------------------------------------------------------
        # NARRATION: "Each '×' element has two strokes.  Blue is the +45° port,
        #             red is the −45° port — dual polarisation."

        pol_title = Text("Dual polarisation per element", font_size=20, color=TEXT_COLOR)
        pol_title.to_edge(RIGHT, buff=0.3).shift(UP * 2.8)

        fwd_line_demo = self._demo_line(slope=+1, color=ACCENT_BLUE)
        bwd_line_demo = self._demo_line(slope=-1, color=ACCENT_RED)
        fwd_lbl = Text("+45°  (blue /)", font_size=16, color=ACCENT_BLUE)
        bwd_lbl = Text("−45°  (red \\)", font_size=16, color=ACCENT_RED)

        fwd_line_demo.to_edge(RIGHT, buff=1.8).shift(UP * 1.8)
        bwd_line_demo.next_to(fwd_line_demo, DOWN, buff=0.45)
        fwd_lbl.next_to(fwd_line_demo, RIGHT, buff=0.25)
        bwd_lbl.next_to(bwd_line_demo, RIGHT, buff=0.25)

        legend = VGroup(pol_title, fwd_line_demo, bwd_line_demo, fwd_lbl, bwd_lbl)

        self.play(Write(pol_title), run_time=0.5)
        self.play(
            Create(fwd_line_demo), FadeIn(fwd_lbl),
            Create(bwd_line_demo), FadeIn(bwd_lbl),
            run_time=0.7,
        )
        self.wait(T_HOLD)

        # ------------------------------------------------------------------
        # BEAT 3: Count elements → ports
        # ------------------------------------------------------------------
        # NARRATION: "64 elements, 2 polarisations each — 128 physical antenna ports."

        count_lines = [
            "64 elements  ×  2 polarisations  =  128 ports",
        ]
        count_txt = Text(count_lines[0], font_size=20, color=HIGHLIGHT)
        count_txt.to_edge(RIGHT, buff=0.3).shift(DOWN * 0.2)
        self.play(Write(count_txt), run_time=0.9)
        self.wait(T_HOLD)

        # Highlight one element and show its two ports
        sample_elem = panel._elements[4][4]
        fwd_s, bwd_s = sample_elem[0], sample_elem[1]
        self.play(Indicate(fwd_s, color=ACCENT_BLUE, scale_factor=2.5), run_time=0.6)
        self.play(Indicate(bwd_s, color=ACCENT_RED,  scale_factor=2.5), run_time=0.6)
        self.wait(0.5)

        # ------------------------------------------------------------------
        # BEAT 4: 32-port subsampling (every other element)
        # ------------------------------------------------------------------
        # NARRATION: "For the 32-port CSI-RS, we use every other element —
        #             a subsampled panel."

        self.play(FadeOut(count_txt), FadeOut(legend), run_time=0.4)

        sub_title = Text("32-port example: every other element",
                         font_size=20, color=CDM_COLORS[0])
        sub_title.to_edge(RIGHT, buff=0.3).shift(UP * 2.5)
        self.play(Write(sub_title), run_time=0.6)

        # Dim all elements, then light up the even-indexed subset
        self.play(
            *[e.animate.set_opacity(0.18) for e in all_elems],
            run_time=0.7,
        )

        active_ports = []
        port_num = 0
        for r in range(panel.rows):
            for c in range(panel.cols):
                if (r + c) % 2 == 0:   # checkerboard subsampling
                    active_ports.append((r, c, port_num))
                    port_num += 1

        # Light up active elements with their CDM group colour
        for r, c, p in active_ports:
            grp_color = CDM_COLORS[(p // 8) % 8]
            panel._elements[r][c].set_opacity(0)
            self.add(panel._elements[r][c])

        self.play(
            LaggedStart(
                *[panel._elements[r][c].animate.set_opacity(1.0).set_color(CDM_COLORS[(p // 8) % 8])
                  for r, c, p in active_ports],
                lag_ratio=0.04,
            ),
            run_time=1.2,
        )

        count_32 = Text("32 active elements  ×  1 pol  =  32 CSI-RS ports",
                        font_size=18, color=HIGHLIGHT)
        count_32.to_edge(RIGHT, buff=0.3).shift(UP * 1.6)
        self.play(FadeIn(count_32), run_time=T_FAST)
        self.wait(T_HOLD * 1.5)

        # ------------------------------------------------------------------
        # BEAT 5: Key callout — ports are logical
        # ------------------------------------------------------------------
        # NARRATION: "Important: CSI-RS ports are logical.  The physical mapping
        #             is done by the precoder — not by CSI-RS itself."

        self.play(FadeOut(VGroup(*self.mobjects)), run_time=0.6)

        callout_box = RoundedRectangle(
            width=10.0, height=1.8,
            corner_radius=0.22,
            fill_color="#232340", fill_opacity=1.0,
            stroke_color=HIGHLIGHT, stroke_width=2.5,
        )
        callout_text = Text(
            "CSI-RS doesn't 'know' about the physical array.\n"
            "It probes logical ports — the precoder maps them.",
            font_size=24, color=TEXT_COLOR, line_spacing=1.3,
        )
        callout_text.move_to(callout_box.get_center())
        callout_group = VGroup(callout_box, callout_text)
        callout_group.shift(UP * 1.0)

        self.play(Create(callout_box), run_time=0.5)
        self.play(Write(callout_text), run_time=1.1)
        self.wait(T_HOLD)

        # ------------------------------------------------------------------
        # BEAT 6: Block diagram  CSI-RS → Precoder → Antennas
        # ------------------------------------------------------------------
        # NARRATION: "The signal chain: CSI-RS ports flow into the precoding
        #             matrix, then fan out to physical antennas."

        blocks = self._block_diagram()
        blocks.next_to(callout_group, DOWN, buff=0.55)
        self.play(FadeIn(blocks), run_time=0.8)
        self.wait(T_HOLD * 2)

        self.play(FadeOut(VGroup(*self.mobjects)), run_time=0.7)

    # ------------------------------------------------------------------
    def _demo_line(self, slope: int, color):
        """Return a short diagonal Line for the legend."""
        from manim import Line
        half = 0.22
        dx = half
        dy = slope * half
        return Line(
            np.array([-dx, -dy, 0]),
            np.array([+dx, +dy, 0]),
            color=color,
            stroke_width=3,
        )

    def _block_diagram(self) -> VGroup:
        """CSI-RS ports → Precoding matrix → Physical antennas."""
        node_cfg = [
            ("CSI-RS ports\np0 … p31", ACCENT_BLUE),
            ("Precoding\nmatrix W", HIGHLIGHT),
            ("Physical\nantennas ×128", ACCENT_RED),
        ]
        grp = VGroup()
        nodes = []
        for label, color in node_cfg:
            box = RoundedRectangle(
                width=2.2, height=1.0,
                corner_radius=0.15,
                fill_color=color, fill_opacity=0.2,
                stroke_color=color, stroke_width=1.8,
            )
            txt = Text(label, font_size=16, color=color, line_spacing=1.1)
            txt.move_to(box.get_center())
            node = VGroup(box, txt)
            nodes.append(node)

        # Arrange horizontally
        nodes[0].move_to(LEFT * 3.8)
        nodes[1].move_to(ORIGIN)
        nodes[2].move_to(RIGHT * 3.8)

        for n in nodes:
            grp.add(n)

        # Arrows
        for i in range(len(nodes) - 1):
            arr = Arrow(
                nodes[i].get_right(),
                nodes[i + 1].get_left(),
                color=GREY,
                stroke_width=2.5,
                max_tip_length_to_length_ratio=0.15,
            )
            grp.add(arr)

        return grp
