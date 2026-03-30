"""
scene6_feedback.py — Measurement & Feedback Loop (~1.5 min)

Narrative:
  Close the loop — the UE measures the CSI-RS and reports CQI, PMI, RI.
  The gNB uses the report to narrow its beam.
  Also show aperiodic / periodic / semi-persistent transmission patterns.

Render independently:
  manim -pql scenes/scene6_feedback.py FeedbackScene
"""

from manim import (
    Scene, VGroup, Text, MathTex, Arrow, Rectangle, Dot, Line,
    FadeIn, FadeOut, Create, Write, LaggedStart, Flash,
    RoundedRectangle, SurroundingRectangle,
    BLUE, RED, WHITE, YELLOW, GREY, GREEN, ORANGE, PURPLE, BLACK, TEAL,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    PI, TAU, config,
)
import numpy as np

from components import (
    AntennaPanel,
    BG_COLOR, TEXT_COLOR, HIGHLIGHT, ACCENT_BLUE, ACCENT_RED, CDM_COLORS,
)

T_HOLD  = 1.0
T_FAST  = 0.35
T_WRITE = 0.8


class FeedbackScene(Scene):

    def construct(self):
        self.camera.background_color = BG_COLOR

        # ------------------------------------------------------------------
        # BEAT 1: gNB ↔ UE diagram
        # ------------------------------------------------------------------
        # NARRATION: "Let's close the loop.  The gNB transmits CSI-RS pilots;
        #             the UE measures the channel; the UE reports back."

        title = Text("Measurement & Feedback Loop", font_size=28, color=TEXT_COLOR)
        title.to_edge(UP, buff=0.4)
        self.play(Write(title), run_time=T_WRITE)

        # gNB node (left)
        gnb_panel = AntennaPanel(rows=4, cols=4, spacing=0.38)
        gnb_panel.shift(LEFT * 4.8 + DOWN * 0.3)
        gnb_label = Text("gNB\n(128 ports)", font_size=18, color=ACCENT_BLUE,
                         line_spacing=1.1)
        gnb_label.next_to(gnb_panel, DOWN, buff=0.2)

        all_gnb = [gnb_panel._elements[r][c]
                   for r in range(gnb_panel.rows)
                   for c in range(gnb_panel.cols)]
        for e in all_gnb:
            e.set_opacity(0)
        self.add(gnb_panel)
        self.play(
            LaggedStart(*[e.animate.set_opacity(1) for e in all_gnb], lag_ratio=0.025),
            FadeIn(gnb_label),
            run_time=1.0,
        )

        # UE node (right)
        ue_box = RoundedRectangle(
            width=1.6, height=1.0, corner_radius=0.18,
            fill_color=ACCENT_RED, fill_opacity=0.2,
            stroke_color=ACCENT_RED, stroke_width=2,
        )
        ue_box.shift(RIGHT * 4.2 + DOWN * 0.3)
        ue_label = Text("UE", font_size=22, color=ACCENT_RED)
        ue_label.move_to(ue_box.get_center())
        ue = VGroup(ue_box, ue_label)
        self.play(FadeIn(ue, scale=0.7), run_time=0.5)

        gnb_right = gnb_panel.get_right()
        ue_left   = ue_box.get_left()
        mid_y     = (gnb_panel.get_center() + ue_box.get_center()) / 2

        # ------------------------------------------------------------------
        # BEAT 2: CSI-RS downlink arrow with animated wave
        # ------------------------------------------------------------------
        # NARRATION: "The gNB transmits reference signals as a pilot wave."

        dl_arrow = Arrow(
            gnb_right + DOWN * 0.3,
            ue_left   + DOWN * 0.3,
            color=HIGHLIGHT,
            stroke_width=3,
            max_tip_length_to_length_ratio=0.1,
        )
        dl_label = Text("CSI-RS pilots", font_size=16, color=HIGHLIGHT)
        dl_label.next_to(dl_arrow, UP, buff=0.1)

        self.play(Create(dl_arrow), Write(dl_label), run_time=0.8)

        # Animated pulse along the arrow
        pulse = Dot(color=HIGHLIGHT, radius=0.09)
        pulse.move_to(gnb_right + DOWN * 0.3)
        self.play(pulse.animate.move_to(ue_left + DOWN * 0.3), run_time=0.9)
        self.play(Flash(ue_box, color=HIGHLIGHT, line_length=0.18,
                        flash_radius=0.55), run_time=0.35)
        self.remove(pulse)

        # ------------------------------------------------------------------
        # BEAT 3: Channel estimation inside UE
        # ------------------------------------------------------------------
        # NARRATION: "The UE estimates the channel from the received pilots."

        est_txt = Text("Channel\nestimation", font_size=16, color=YELLOW,
                       line_spacing=1.1)
        est_txt.next_to(ue, DOWN, buff=0.35)
        self.play(Write(est_txt), run_time=0.7)
        self.wait(0.6)
        self.play(FadeOut(est_txt), run_time=0.3)

        # ------------------------------------------------------------------
        # BEAT 4: Feedback arrow — PMI/CQI/RI
        # ------------------------------------------------------------------
        # NARRATION: "It then sends back a compact report: CQI, PMI, RI."

        ul_arrow = Arrow(
            ue_left   + UP * 0.3,
            gnb_right + UP * 0.3,
            color=ACCENT_RED,
            stroke_width=3,
            max_tip_length_to_length_ratio=0.1,
        )
        ul_label = Text("{CQI, PMI, RI}", font_size=16, color=ACCENT_RED)
        ul_label.next_to(ul_arrow, UP, buff=0.1)

        self.play(Create(ul_arrow), Write(ul_label), run_time=0.8)
        self.wait(0.5)

        # ------------------------------------------------------------------
        # BEAT 5: Beam narrows toward UE
        # ------------------------------------------------------------------
        # NARRATION: "The gNB applies the precoder and the beam points
        #             directly at the UE."

        from manim import Arc
        beam = Arc(
            radius=2.5, start_angle=-0.12, angle=0.24,
            color=HIGHLIGHT, stroke_width=3.5, stroke_opacity=0.9,
        )
        beam.move_arc_center_to(gnb_right + LEFT * 0.1)
        self.play(Create(beam), run_time=0.7)
        self.wait(T_HOLD)

        # ------------------------------------------------------------------
        # BEAT 6: Bullet definitions — CQI, PMI, RI
        # ------------------------------------------------------------------
        # NARRATION: "Three numbers drive everything."

        self.play(
            FadeOut(VGroup(dl_arrow, dl_label, ul_arrow, ul_label, beam,
                           title, gnb_label)),
            gnb_panel.animate.scale(0.6).to_edge(LEFT, buff=0.5).shift(UP * 1.0),
            ue.animate.scale(0.8).to_edge(RIGHT, buff=0.9).shift(UP * 1.0),
            run_time=0.8,
        )

        bullets = [
            ("CQI", "Channel Quality Indicator →  "What MCS can I decode?"",   HIGHLIGHT),
            ("PMI", "Precoding Matrix Indicator →  "Which precoding vector?"",  ACCENT_BLUE),
            ("RI",  "Rank Indicator            →  "How many spatial layers?"",  ACCENT_RED),
        ]

        bullet_grp = VGroup()
        for acronym, description, color in bullets:
            acr_txt  = Text(acronym, font_size=26, color=color)
            desc_txt = Text(description, font_size=18, color=TEXT_COLOR)
            desc_txt.next_to(acr_txt, RIGHT, buff=0.35)
            line = VGroup(acr_txt, desc_txt)
            bullet_grp.add(line)

        bullet_grp.arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        bullet_grp.move_to(DOWN * 0.6)

        for line in bullet_grp:
            self.play(FadeIn(line, shift=RIGHT * 0.15), run_time=0.55)
            self.wait(0.4)

        self.wait(T_HOLD)

        # ------------------------------------------------------------------
        # BEAT 7: Transmission periodicity timeline
        # ------------------------------------------------------------------
        # NARRATION: "CSI-RS can be aperiodic, periodic, or semi-persistent —
        #             a timeline shows the difference."

        self.play(FadeOut(bullet_grp), run_time=0.4)

        period_title = Text("CSI-RS Transmission Periodicity",
                            font_size=22, color=TEXT_COLOR)
        period_title.to_edge(UP, buff=0.45)
        self.play(Write(period_title), run_time=T_WRITE)

        timeline = self._periodicity_diagram()
        timeline.shift(DOWN * 0.5)
        self.play(FadeIn(timeline), run_time=0.8)
        self.wait(T_HOLD * 2)

        self.play(FadeOut(VGroup(*self.mobjects)), run_time=0.7)

    # ------------------------------------------------------------------
    def _periodicity_diagram(self) -> VGroup:
        """Three rows showing slot-level patterns for the three periodicity types."""
        n_slots = 20
        slot_w  = 0.38
        slot_h  = 0.32
        grp     = VGroup()

        configs = [
            ("Aperiodic",       [3, 9, 16],            HIGHLIGHT),
            ("Periodic (T=5)",  list(range(0,n_slots,5)), ACCENT_BLUE),
            ("Semi-Persistent", [2, 7, 12],             ACCENT_RED),
        ]

        for row_idx, (label, active_slots, color) in enumerate(configs):
            y = -row_idx * (slot_h + 0.25)

            row_lbl = Text(label, font_size=14, color=color)
            row_lbl.move_to(np.array([-n_slots * slot_w / 2 - 1.5, y, 0]))
            grp.add(row_lbl)

            for s in range(n_slots):
                x = (s - n_slots / 2 + 0.5) * slot_w
                is_active = s in active_slots
                cell = Rectangle(
                    width=slot_w * 0.88, height=slot_h,
                    fill_color=color if is_active else "#2E2E4A",
                    fill_opacity=0.9 if is_active else 0.5,
                    stroke_color=GREY,
                    stroke_width=0.6,
                )
                cell.move_to(np.array([x, y, 0]))
                grp.add(cell)

        # Slot axis label
        axis_lbl = Text("Slot index →", font_size=12, color=GREY)
        axis_lbl.next_to(grp, DOWN, buff=0.25)
        grp.add(axis_lbl)

        return grp.center()
