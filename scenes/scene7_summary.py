"""
scene7_summary.py — Summary (~1 min)

Narrative:
  Return to the cold-open panel shot — now fully annotated.
  Walk through the 5-step chain, then land on the closing thesis line.

Render independently:
  manim -pql scenes/scene7_summary.py SummaryScene
"""

from manim import (
    Scene, VGroup, Text, Arrow, Dot,
    FadeIn, FadeOut, Create, Write, LaggedStart, Flash,
    RoundedRectangle,
    WHITE, GREY, YELLOW,
    UP, DOWN, LEFT, RIGHT,
    config,
)
import numpy as np

from components import (
    AntennaPanel,
    BG_COLOR, TEXT_COLOR, HIGHLIGHT,
    ACCENT_BLUE, ACCENT_RED, CDM_COLORS,
)

T_HOLD   = 0.9
T_FAST   = 0.3
T_WRITE  = 0.75
T_FINAL  = 3.0   # hold time for the closing thesis line

STEP_COLORS = [ACCENT_BLUE, HIGHLIGHT, CDM_COLORS[2], ACCENT_RED, CDM_COLORS[6]]


class SummaryScene(Scene):

    def construct(self):
        self.camera.background_color = BG_COLOR

        # ------------------------------------------------------------------
        # BEAT 1: Replay the opening panel — now annotated
        # ------------------------------------------------------------------
        # NARRATION: "Let's replay the opening shot — but now everything is labelled."

        panel = AntennaPanel(rows=8, cols=8, spacing=0.54)
        panel.to_edge(LEFT, buff=1.0).shift(DOWN * 0.1)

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

        panel_lbl = Text("128-port\nantenna panel", font_size=16,
                         color=ACCENT_BLUE, line_spacing=1.1)
        panel_lbl.next_to(panel, DOWN, buff=0.25)
        self.play(FadeIn(panel_lbl), run_time=T_FAST)
        self.wait(0.4)

        # ------------------------------------------------------------------
        # BEAT 2: 5 numbered steps appear one by one
        # ------------------------------------------------------------------
        # NARRATION: Walk through the five steps.

        steps = [
            "① gNB configures CSI-RS via RRC\n"
            "   (row, bitmap, symbol, density)",

            "② CSI-RS placed on specific REs\n"
            "   per Table 7.4.1.5.3-1",

            "③ CDM (Walsh codes) multiplexes\n"
            "   multiple ports onto shared REs",

            "④ UE measures all ports,\n"
            "   reports PMI / CQI / RI",

            "⑤ gNB beamforms using codebook\n"
            "   → spatial gain",
        ]

        step_mobs = VGroup()
        for i, (step_text, color) in enumerate(zip(steps, STEP_COLORS)):
            txt = Text(step_text, font_size=19, color=color, line_spacing=1.2)
            step_mobs.add(txt)

        step_mobs.arrange(DOWN, buff=0.28, aligned_edge=LEFT)
        step_mobs.to_edge(RIGHT, buff=0.4).shift(DOWN * 0.15)

        for step_mob in step_mobs:
            self.play(FadeIn(step_mob, shift=RIGHT * 0.2), run_time=0.55)
            self.wait(T_HOLD)

        self.wait(0.5)

        # Quick flash across the panel for emphasis
        self.play(
            LaggedStart(
                *[Flash(e, color=HIGHLIGHT, line_length=0.1, flash_radius=0.2)
                  for e in all_elems[::8]],   # every 8th element to keep it snappy
                lag_ratio=0.05,
            ),
            run_time=1.0,
        )

        # ------------------------------------------------------------------
        # BEAT 3: Closing thesis line
        # ------------------------------------------------------------------
        # NARRATION: (read the closing line aloud, then hold)

        self.play(
            FadeOut(step_mobs),
            FadeOut(panel_lbl),
            panel.animate.scale(0.7).move_to(UP * 1.3),
            run_time=0.8,
        )

        thesis = Text(
            "CSI-RS is how a 128-antenna base station\n"
            "learns to listen before it speaks.",
            font_size=34,
            color=TEXT_COLOR,
            line_spacing=1.35,
        )
        thesis.move_to(DOWN * 1.0)

        self.play(Write(thesis), run_time=1.6)
        self.wait(T_FINAL)

        # Gentle fade out
        self.play(FadeOut(VGroup(*self.mobjects)), run_time=1.2)
