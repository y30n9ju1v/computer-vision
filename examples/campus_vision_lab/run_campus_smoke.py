#!/usr/bin/env python3
"""
Campus Vision Lab — End-to-End CPU-only NumPy Smoke Pipeline (CMU 16-385).

Demonstrates all 7 stages of the unified Campus Vision Lab journey in one fast run:
  [1] Image Filtering & Hough
  [2] Planar Homography AR Warp
  [3] 8-Point F & Triangulation
  [4] BoW Histogram
  [5] NumPy MLP Backprop
  [6] Lucas-Kanade Tracking
  [7] Photometric Stereo Normals
"""

from __future__ import annotations

import sys
from pathlib import Path
import numpy as np

# Reuse tested primitives from sibling verify_all_drills.py
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import verify_all_drills as drills


def main() -> int:
    print("=== Campus Vision Lab: End-to-End Smoke Pipeline (CPU-only NumPy) ===")

    # [1] Image Filtering & Hough
    m1 = drills.drill_pa1()
    print(f"[1] Image Filtering & Hough        : OK ({m1})")

    # [2] Planar Homography AR Warp
    m2 = drills.drill_pa2()
    # Quick synthetic poster AR inverse-warp check
    poster = np.linspace(0.0, 1.0, 32 * 32).reshape(32, 32)
    yy, xx = np.mgrid[0:32, 0:32].astype(np.float64)
    warped = drills.bilinear_sample(poster, np.clip(xx * 0.9 + 1.0, 0, 30.9), np.clip(yy * 0.9 + 1.0, 0, 30.9))
    assert np.isfinite(warped).all()
    print(f"[2] Planar Homography AR Warp      : OK ({m2}, warp_mean={warped.mean():.3f})")

    # [3] 8-Point F & Triangulation
    m3 = drills.drill_pa3()
    print(f"[3] 8-Point F & Triangulation      : OK ({m3})")

    # [4] BoW Histogram
    m4 = drills.drill_pa4()
    print(f"[4] BoW Histogram                  : OK ({m4})")

    # [5] NumPy MLP Backprop
    m5 = drills.drill_pa5()
    print(f"[5] NumPy MLP Backprop             : OK ({m5})")

    # [6] Lucas-Kanade Tracking
    m6 = drills.drill_pa6()
    print(f"[6] Lucas-Kanade Tracking          : OK ({m6})")

    # [7] Photometric Stereo Normals
    m7 = drills.drill_ch12()
    print(f"[7] Photometric Stereo Normals     : OK ({m7})")

    print("=== Campus Vision Lab Smoke Pipeline COMPLETED (7/7 stages passed) ===")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
