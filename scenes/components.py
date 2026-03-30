"""
components.py — Reusable Manim building blocks for the CSI-RS video.

All classes are designed to be imported by scene files.
"""

from manim import (
    VGroup, Rectangle, Line, Text, MathTex, Dot, Arrow,
    AnimationGroup, FadeIn, FadeOut, Create, Write, Indicate,
    color_gradient, always_redraw,
    BLUE, RED, GREEN, YELLOW, WHITE, GREY, BLACK, PURPLE,
    PINK, TEAL, GOLD, ORANGE,
    UP, DOWN, LEFT, RIGHT, ORIGIN,
    DR, DL, UR, UL,
    PI, TAU,
    config,
)
import numpy as np

# ---------------------------------------------------------------------------
# Palette (3Blue1Brown-inspired)
# ---------------------------------------------------------------------------
BG_COLOR       = "#1C1C2E"   # scene background
TEXT_COLOR     = "#FFFFFF"
ACCENT_BLUE    = "#58A4B0"   # "/" polarisation
ACCENT_RED     = "#E07A5F"   # "\" polarisation
HIGHLIGHT      = "#FFD166"   # active element
GRID_DEFAULT   = "#2E2E4A"   # inactive RE cell
GRID_OUTLINE   = "#4A4A6A"   # cell border

CDM_COLORS = color_gradient(
    [BLUE, GREEN, YELLOW, RED, PINK, TEAL, GOLD, PURPLE], 8
)


# ===========================================================================
# AntennaPanel
# ===========================================================================
class AntennaPanel(VGroup):
    """8×8 dual-polarisation antenna panel.

    Each element is rendered as an "×" built from two Line objects:
      - "/" stroke in ACCENT_BLUE
      - "\\" stroke in ACCENT_RED

    Parameters
    ----------
    rows, cols : int
        Panel dimensions (default 8×8).
    spacing : float
        Distance between element centres (default 0.6).
    """

    def __init__(self, rows: int = 8, cols: int = 8, spacing: float = 0.6, **kwargs):
        super().__init__(**kwargs)
        self.rows = rows
        self.cols = cols
        self.spacing = spacing
        self._elements: list[list[VGroup]] = []  # [row][col]

        half_arm = spacing * 0.32   # half-length of each diagonal stroke

        for r in range(rows):
            row_list = []
            for c in range(cols):
                cx = (c - (cols - 1) / 2) * spacing
                cy = (r - (rows - 1) / 2) * spacing
                centre = np.array([cx, cy, 0])

                # "/" stroke
                fwd = Line(
                    centre + np.array([-half_arm, -half_arm, 0]),
                    centre + np.array([+half_arm, +half_arm, 0]),
                    color=ACCENT_BLUE,
                    stroke_width=2.5,
                )
                # "\" stroke
                bwd = Line(
                    centre + np.array([-half_arm, +half_arm, 0]),
                    centre + np.array([+half_arm, -half_arm, 0]),
                    color=ACCENT_RED,
                    stroke_width=2.5,
                )
                elem = VGroup(fwd, bwd)
                row_list.append(elem)
                self.add(elem)
            self._elements.append(row_list)

    # ------------------------------------------------------------------
    def get_element(self, row: int, col: int) -> VGroup:
        return self._elements[row][col]

    def highlight_port(self, port_index: int, color=HIGHLIGHT):
        """Return an Indicate animation for port *port_index* (0-based, row-major)."""
        r, c = divmod(port_index, self.cols)
        elem = self._elements[r][c]
        return Indicate(elem, color=color, scale_factor=1.6)

    def label_ports(self, start: int = 0, end: int | None = None):
        """Add small port-number labels beneath each element in [start, end)."""
        if end is None:
            end = self.rows * self.cols
        labels = VGroup()
        for idx in range(start, end):
            r, c = divmod(idx, self.cols)
            elem = self._elements[r][c]
            lbl = Text(str(idx), font_size=8, color=TEXT_COLOR)
            lbl.next_to(elem, DOWN, buff=0.05)
            labels.add(lbl)
        return labels


# ===========================================================================
# ResourceGrid
# ===========================================================================
class ResourceGrid(VGroup):
    """One PRB of an OFDM resource grid: 12 subcarriers × 14 OFDM symbols.

    Axes:
      - Horizontal: OFDM symbol index l (0–13)
      - Vertical:   Subcarrier index k (0–11, bottom = k=0)

    Parameters
    ----------
    cell_size : float
        Side length of each RE cell (default 0.35).
    """

    N_SC   = 12   # subcarriers per PRB
    N_SYM  = 14   # OFDM symbols per slot

    def __init__(self, cell_size: float = 0.35, **kwargs):
        super().__init__(**kwargs)
        self.cell_size = cell_size
        self._cells: dict[tuple[int, int], Rectangle] = {}

        cs = cell_size
        for k in range(self.N_SC):
            for l in range(self.N_SYM):
                cell = Rectangle(
                    width=cs, height=cs,
                    fill_color=GRID_DEFAULT,
                    fill_opacity=0.85,
                    stroke_color=GRID_OUTLINE,
                    stroke_width=1,
                )
                cell.move_to(np.array([l * cs, k * cs, 0]))
                self._cells[(k, l)] = cell
                self.add(cell)

        # Centre the grid
        self.center()

    # ------------------------------------------------------------------
    def get_cell(self, k: int, l: int) -> Rectangle:
        return self._cells[(k, l)]

    def highlight_re(self, k: int, l: int, color=HIGHLIGHT, label: str = ""):
        """Return animations that fill cell (k,l) and optionally add a label."""
        cell = self._cells[(k, l)]
        anims = [cell.animate.set_fill(color, opacity=1.0)]
        mobs = VGroup()
        if label:
            lbl = Text(label, font_size=7, color=BLACK)
            lbl.move_to(cell.get_center())
            mobs.add(lbl)
        return anims, mobs

    def highlight_row(self, l: int, color=HIGHLIGHT):
        """Return animations that fill all subcarriers for symbol column l."""
        anims = []
        for k in range(self.N_SC):
            anims.append(self._cells[(k, l)].animate.set_fill(color, opacity=0.9))
        return anims

    def reset_cell(self, k: int, l: int):
        return self._cells[(k, l)].animate.set_fill(GRID_DEFAULT, opacity=0.85)


# ===========================================================================
# BitmapDecoder
# ===========================================================================
class BitmapDecoder(VGroup):
    """Displays a bitmap string and animates the mapping to subcarrier offsets.

    For Row 18 the bitmap is 6 bits; bit i set means subcarrier k = 2*i.

    Parameters
    ----------
    bitmap : str
        Binary string, e.g. ``"010101"``.
    bit_spacing : float
        Horizontal space between bit boxes (default 0.55).
    """

    def __init__(self, bitmap: str, bit_spacing: float = 0.55, **kwargs):
        super().__init__(**kwargs)
        self.bitmap = bitmap
        self.bit_spacing = bit_spacing
        self._bit_boxes: list[VGroup] = []

        for i, bit in enumerate(bitmap):
            box = Rectangle(
                width=bit_spacing * 0.85, height=bit_spacing * 0.85,
                fill_color=GRID_DEFAULT,
                fill_opacity=0.9,
                stroke_color=GRID_OUTLINE,
                stroke_width=1.5,
            )
            box.move_to(np.array([i * bit_spacing, 0, 0]))
            lbl = Text(bit, font_size=22, color=TEXT_COLOR)
            lbl.move_to(box.get_center())
            grp = VGroup(box, lbl)
            self._bit_boxes.append(grp)
            self.add(grp)

        self.center()

    # ------------------------------------------------------------------
    def animate_decode(self, scene, resource_grid: ResourceGrid | None = None):
        """Step through each '1' bit, highlighting the box and drawing an arrow
        to the subcarrier offset on *resource_grid* (if provided)."""
        arrows = VGroup()
        labels = VGroup()

        for i, bit in enumerate(self.bitmap):
            box, lbl = self._bit_boxes[i]
            if bit == "1":
                k_offset = 2 * i  # Row-18 formula: k = 2*i
                # Highlight the bit box
                scene.play(
                    box.animate.set_fill(HIGHLIGHT, opacity=1.0),
                    run_time=0.4,
                )
                # Show subcarrier label below
                sc_lbl = Text(f"k={k_offset}", font_size=14, color=HIGHLIGHT)
                sc_lbl.next_to(self._bit_boxes[i], DOWN, buff=0.25)
                scene.play(FadeIn(sc_lbl), run_time=0.3)
                labels.add(sc_lbl)

                # Optionally draw arrow into grid
                if resource_grid is not None:
                    target_cell = resource_grid.get_cell(k_offset, 0)
                    arrow = Arrow(
                        sc_lbl.get_bottom(),
                        target_cell.get_top(),
                        buff=0.05,
                        color=HIGHLIGHT,
                        stroke_width=2,
                        max_tip_length_to_length_ratio=0.15,
                    )
                    scene.play(Create(arrow), run_time=0.4)
                    arrows.add(arrow)
            else:
                scene.play(
                    lbl.animate.set_color(GREY),
                    run_time=0.25,
                )

        return arrows, labels


# ===========================================================================
# CDMGroupBox
# ===========================================================================
class CDMGroupBox(VGroup):
    """Visualises a CDM8 cluster: 2 subcarriers (FD) × 4 symbols (TD).

    Each of the 8 REs is coloured by CDM group index and labelled with
    the Walsh factor ``w_f · w_t``.

    Parameters
    ----------
    group_index : int
        0–7 index that selects the cluster colour from CDM_COLORS.
    cell_size : float
        Side length of each mini-RE (default 0.45).
    """

    # Walsh codes for CDM8 (FD-CDM2 × TD-CDM4)
    # w_f ∈ {+1, -1}, w_t ∈ {+1,+1,+1,+1 / ...} — simplified labels
    _WF_LABELS = ["+", "+", "+", "+", "−", "−", "−", "−"]
    _WT_LABELS = ["+", "+", "−", "−", "+", "+", "−", "−"]

    def __init__(self, group_index: int = 0, cell_size: float = 0.45, **kwargs):
        super().__init__(**kwargs)
        self.group_index = group_index
        self.cell_size = cell_size
        color = CDM_COLORS[group_index % 8]

        port_base = group_index * 8  # first port in this CDM group

        for port_in_group in range(8):
            kp = port_in_group % 2    # k' ∈ {0, 1}  (FD)
            lp = port_in_group // 2   # l' ∈ {0,1,2,3}  (TD)

            cell = Rectangle(
                width=cell_size, height=cell_size,
                fill_color=color,
                fill_opacity=0.75,
                stroke_color=WHITE,
                stroke_width=1,
            )
            cell.move_to(np.array([kp * cell_size, lp * cell_size, 0]))

            wf = self._WF_LABELS[port_in_group]
            wt = self._WT_LABELS[port_in_group]
            lbl = Text(f"p{port_base + port_in_group}", font_size=9, color=WHITE)
            lbl.move_to(cell.get_center())

            self.add(VGroup(cell, lbl))

        self.center()

    # ------------------------------------------------------------------
    def get_walsh_label(self) -> MathTex:
        return MathTex(
            r"w_f \cdot w_t",
            font_size=24,
            color=TEXT_COLOR,
        )


# ===========================================================================
# Helper: axis_label
# ===========================================================================
def axis_labels_for_grid(grid: ResourceGrid) -> VGroup:
    """Return axis label text objects for a ResourceGrid."""
    cs = grid.cell_size
    # k axis (vertical, left side)
    k_lbl = Text("Subcarrier k", font_size=18, color=TEXT_COLOR).rotate(PI / 2)
    k_lbl.next_to(grid, LEFT, buff=0.35)
    # l axis (horizontal, bottom)
    l_lbl = Text("OFDM symbol l", font_size=18, color=TEXT_COLOR)
    l_lbl.next_to(grid, DOWN, buff=0.35)
    return VGroup(k_lbl, l_lbl)
