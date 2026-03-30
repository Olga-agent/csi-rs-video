"""
scene0_hook.py — Cold Open (~45 s)

Narrative:
  Hook the viewer with the core question: 128 antennas, how does the base
  station know where to point?

Render independently:
  manim -pql scenes/scene0_hook.py ColdOpenScene
"""

from manim import (
    Scene, VGroup, Text, Dot, Circle, Arc, Arrow,
    AnimationGroup, FadeIn, FadeOut, Create, Write,
    LaggedStart, GrowArrow, Flash,
    BLUE, RED, WHITE, YELLOW, GREY,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    PI, TAU,
    config,
)
import numpy as np

from components import AntennaPanel, BG_COLOR, HIGHLIGHT, TEXT_COLOR, ACCENT_BLUE, ACCENT_RED

# Timing constants — adjust without touching animation logic
T_ELEM_LAG   = 0.015   # lag between each element appearing
T_BEAM_SWEEP = 1.8     # time for beam arc to sweep
T_SIGNAL     = 0.9     # signal pulse travel time
T_HOLD       = 1.2     # general pause duration
T_TITLE_HOLD = 2.5     # hold on final title card


class ColdOpenScene(Scene):

    def construct(self):
        self.camera.background_color = BG_COLOR

        # ------------------------------------------------------------------
        # BEAT 1: Antenna panel materialises element by element
        # ------------------------------------------------------------------
        # NARRATION: "Imagine a base station with 128 antennas."

        panel = AntennaPanel(rows=8, cols=8, spacing=0.55)
        panel.scale(0.95).to_edge(LEFT, buff=1.2)

        all_elems = [panel._elements[r][c]
                     for r in range(panel.rows)
                     for c in range(panel.cols)]

        # Start invisible
        for e in all_elems:
            e.set_opacity(0)

        self.add(panel)

        self.play(
            LaggedStart(
                *[e.animate.set_opacity(1) for e in all_elems],
                lag_ratio=T_ELEM_LAG,
            ),
            run_time=2.0,
        )
        self.wait(0.4)

        # ------------------------------------------------------------------
        # BEAT 2: Beam arc sweeps across the panel (left → right)
        # ------------------------------------------------------------------
        # NARRATION: "Each one can be steered independently."

        beam_arcs = VGroup()
        panel_right = panel.get_right()
        for angle_frac in np.linspace(-0.35, 0.35, 7):
            angle = angle_frac * PI
            arc = Arc(
                radius=2.4,
                start_angle=PI - 0.18,
                angle=0.36,
                color=HIGHLIGHT,
                stroke_width=2.5,
                stroke_opacity=0.0,
            )
            arc.move_arc_center_to(panel_right + LEFT * 0.15)
            arc.rotate(angle, about_point=panel_right + LEFT * 0.15)
            beam_arcs.add(arc)

        self.play(
            LaggedStart(
                *[arc.animate(run_time=T_BEAM_SWEEP / 7).set_stroke(opacity=0.9)
                  for arc in beam_arcs],
                lag_ratio=0.25,
            ),
            run_time=T_BEAM_SWEEP,
        )
        self.play(FadeOut(beam_arcs), run_time=0.4)

        # ------------------------------------------------------------------
        # BEAT 3: The big question appears
        # ------------------------------------------------------------------
        # NARRATION: "128 antennas. How does the base station know where to point?"

        question = Text(
            "128 antennas.\nHow does the base station\nknow where to point?",
            font_size=34,
            color=TEXT_COLOR,
            line_spacing=1.3,
        )
        question.to_edge(RIGHT, buff=0.9).shift(UP * 0.5)

        self.play(Write(question), run_time=2.0)
        self.wait(T_HOLD)

        # ------------------------------------------------------------------
        # BEAT 4: Signal fires from panel, bounces off UE, returns
        # ------------------------------------------------------------------
        # NARRATION: "It listens first — using reference signals called CSI-RS."

        ue_icon = Circle(radius=0.28, color=ACCENT_BLUE, fill_opacity=0.3,
                         stroke_width=2)
        ue_label = Text("UE", font_size=18, color=ACCENT_BLUE)
        ue_label.move_to(ue_icon.get_center())
        ue = VGroup(ue_icon, ue_label)
        ue.move_to(np.array([3.0, -1.6, 0]))

        self.play(FadeIn(ue, scale=0.6), run_time=0.6)

        # Outgoing pulse
        pulse_out = Dot(color=HIGHLIGHT, radius=0.08)
        pulse_out.move_to(panel_right)
        self.play(
            pulse_out.animate(run_time=T_SIGNAL).move_to(ue.get_center()),
            rate_func=lambda t: t,
        )
        self.play(Flash(ue, color=HIGHLIGHT, line_length=0.2,
                        flash_radius=0.45), run_time=0.35)

        # Return pulse
        pulse_ret = Dot(color=ACCENT_RED, radius=0.08)
        pulse_ret.move_to(ue.get_center())
        self.play(
            pulse_ret.animate(run_time=T_SIGNAL).move_to(panel_right),
            rate_func=lambda t: t,
        )
        self.remove(pulse_out, pulse_ret)

        # Highlight the whole panel briefly
        self.play(
            *[e.animate(run_time=0.5).set_opacity(0.35) for e in all_elems],
        )
        self.play(
            *[e.animate(run_time=0.5).set_opacity(1.0) for e in all_elems],
        )

        # ------------------------------------------------------------------
        # BEAT 5: Fade to title card
        # ------------------------------------------------------------------
        # NARRATION: "This is CSI-RS in 5G NR Release 19."

        self.play(
            FadeOut(question),
            FadeOut(ue),
            run_time=0.7,
        )
        self.play(
            panel.animate.scale(0.65).move_to(UP * 0.5),
            run_time=0.9,
        )

        title = Text("CSI-RS in 5G NR\nRelease 19", font_size=52,
                     color=TEXT_COLOR, line_spacing=1.2)
        subtitle = Text("3GPP TS 38.211 § 7.4.1.5  ·  128-port deep-dive",
                        font_size=20, color=GREY)
        subtitle.next_to(title, DOWN, buff=0.4)

        title_group = VGroup(title, subtitle)
        title_group.next_to(panel, DOWN, buff=0.55)

        self.play(Write(title), run_time=1.4)
        self.play(FadeIn(subtitle, shift=UP * 0.15), run_time=0.8)
        self.wait(T_TITLE_HOLD)

        self.play(FadeOut(VGroup(panel, title_group)), run_time=0.8)
