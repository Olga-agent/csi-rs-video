# CSI-RS in 5G NR Release 19 — Manim Explainer Video

An "easy but academic" explainer video in the style of 3Blue1Brown, covering how
CSI-RS works in 5G NR Release 19 with 128 antenna ports.

**Target audience:** Telecom engineers new to 5G NR.

---

## Setup

### Prerequisites

- Python 3.10+
- System dependencies for Manim: LaTeX, Cairo, FFmpeg.
  See the [Manim installation guide](https://docs.manim.community/en/stable/installation.html).

### Install

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

---

## Render

### Render a single scene (quick low-quality preview)

```bash
manim -pql scenes/scene0_hook.py ColdOpenScene
manim -pql scenes/scene1_problem.py ProblemScene
manim -pql scenes/scene2_resource_grid.py ResourceGridScene
manim -pql scenes/scene3_row18_example.py Row18Scene
manim -pql scenes/scene4_antenna_panel.py AntennaPanelScene
manim -pql scenes/scene4b_cdm_walsh.py CDMWalshScene
manim -pql scenes/scene5_rel19.py Rel19Scene
manim -pql scenes/scene6_feedback.py FeedbackScene
manim -pql scenes/scene7_summary.py SummaryScene
```

### Render all scenes (high quality)

```bash
python main.py
```

This calls `manim -pqh` on every scene file in order and places rendered
`.mp4` files under `media/videos/`.

### Quality flags

| Flag | Resolution | Use |
|------|-----------|-----|
| `-ql` | 480p 15fps | Fast preview |
| `-qm` | 720p 30fps | Review |
| `-qh` | 1080p 60fps | Final |
| `-qk` | 4K 60fps   | Archive |

---

## Project Structure

```
csi-rs-video/
├── main.py                    # Renders all scenes in sequence
├── scenes/
│   ├── components.py          # Reusable Manim classes
│   ├── scene0_hook.py         # Cold open (~45 s)
│   ├── scene1_problem.py      # What problem does CSI-RS solve? (~2 min)
│   ├── scene2_resource_grid.py# The resource grid (~3 min)
│   ├── scene3_row18_example.py# Concrete example: Row 18, 32 ports (~3 min)
│   ├── scene4_antenna_panel.py# Ports → physical antenna panel (~3 min)
│   ├── scene4b_cdm_walsh.py   # CDM Walsh codes deep-dive (~3 min)
│   ├── scene5_rel19.py        # Release 19: 128-port resource (~2 min)
│   ├── scene6_feedback.py     # Measurement & feedback loop (~1.5 min)
│   └── scene7_summary.py      # Summary (~1 min)
├── assets/                    # Static images / SVGs
├── requirements.txt
└── README.md
```

---

## References

- 3GPP TS 38.211, Section 7.4.1.5, Table 7.4.1.5.3-1
- [ShareTechNote — 5G CSI-RS](https://www.sharetechnote.com/html/5G/5G_CSI_RS.html)
- Manim Community Edition: https://docs.manim.community/
