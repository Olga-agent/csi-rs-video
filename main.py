"""
main.py — Render all CSI-RS video scenes in sequence.

Usage:
    python main.py [--quality {l,m,h,k}] [--scene SCENE_NAME]

Defaults to high quality (-qh).  Each scene is rendered independently
and the output .mp4 files land in media/videos/<scene_file>/<quality>/.

To render just one scene by class name:
    python main.py --scene ColdOpenScene
"""

import argparse
import subprocess
import sys
from pathlib import Path

# Ordered scene list: (file_path, class_name)
SCENES = [
    ("scenes/scene0_hook.py",          "ColdOpenScene"),
    ("scenes/scene1_problem.py",       "ProblemScene"),
    ("scenes/scene2_resource_grid.py", "ResourceGridScene"),
    ("scenes/scene3_row18_example.py", "Row18Scene"),
    ("scenes/scene4_antenna_panel.py", "AntennaPanelScene"),
    ("scenes/scene4b_cdm_walsh.py",    "CDMWalshScene"),
    ("scenes/scene5_rel19.py",         "Rel19Scene"),
    ("scenes/scene6_feedback.py",      "FeedbackScene"),
    ("scenes/scene7_summary.py",       "SummaryScene"),
]

QUALITY_FLAGS = {
    "l": "-ql",   # 480p 15fps  — fast preview
    "m": "-qm",   # 720p 30fps  — review
    "h": "-qh",   # 1080p 60fps — final
    "k": "-qk",   # 4K 60fps    — archive
}


def render(scene_file: str, scene_class: str, quality_flag: str) -> bool:
    cmd = ["manim", quality_flag, "-p", scene_file, scene_class]
    print(f"\n{'='*60}")
    print(f"  Rendering: {scene_class}  ({scene_file})")
    print(f"  Command:   {' '.join(cmd)}")
    print(f"{'='*60}")
    result = subprocess.run(cmd)
    success = result.returncode == 0
    if not success:
        print(f"[ERROR] {scene_class} failed with return code {result.returncode}",
              file=sys.stderr)
    return success


def main():
    parser = argparse.ArgumentParser(
        description="Render all CSI-RS Manim scenes."
    )
    parser.add_argument(
        "--quality", choices=list(QUALITY_FLAGS), default="h",
        help="Render quality: l=480p, m=720p, h=1080p (default), k=4K",
    )
    parser.add_argument(
        "--scene", default=None,
        help="Render only the named scene class (e.g. ColdOpenScene).",
    )
    args = parser.parse_args()

    quality_flag = QUALITY_FLAGS[args.quality]
    scenes_to_render = SCENES

    if args.scene:
        scenes_to_render = [(f, c) for f, c in SCENES if c == args.scene]
        if not scenes_to_render:
            print(f"[ERROR] No scene named '{args.scene}' found.", file=sys.stderr)
            print("Available scenes:")
            for _, cls in SCENES:
                print(f"  {cls}")
            sys.exit(1)

    failed = []
    for scene_file, scene_class in scenes_to_render:
        ok = render(scene_file, scene_class, quality_flag)
        if not ok:
            failed.append(scene_class)

    print(f"\n{'='*60}")
    if failed:
        print(f"[SUMMARY] {len(failed)} scene(s) failed: {', '.join(failed)}")
        sys.exit(1)
    else:
        total = len(scenes_to_render)
        print(f"[SUMMARY] All {total} scene(s) rendered successfully.")
        print("Output files are in: media/videos/")


if __name__ == "__main__":
    main()
