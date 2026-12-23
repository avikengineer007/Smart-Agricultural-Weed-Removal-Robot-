"""Phase 4 tests: ground-plane homography and p95 localization error."""

import numpy as np
import pytest

from weed_robot.vision.calibration import (
    GroundPlaneCalibrator,
    evaluate_marker_error_mm,
)


def test_homography_and_p95_error() -> None:
    # 400x300 px -> 400x300 mm (1 px = 1 mm) with slight noise
    px_pts = np.array([[0, 0], [400, 0], [400, 300], [0, 300]], dtype=np.float32)
    mm_pts = np.array([[0, 0], [400, 0], [400, 300], [0, 300]], dtype=np.float32)
    cal = GroundPlaneCalibrator.from_point_pairs(px_pts, mm_pts)

    rng = np.random.default_rng(0)
    true_mm = [(float(x), float(y)) for x in range(50, 351, 50) for y in range(50, 251, 50)]
    measured_px = [(x + float(rng.normal(0, 1.5)), y + float(rng.normal(0, 1.5))) for x, y in true_mm]

    metrics = evaluate_marker_error_mm(cal, measured_px, true_mm)
    assert metrics["p95_mm"] < 10.0
    assert cal.pixel_to_mm(200.0, 150.0) == pytest.approx((200.0, 150.0), abs=1e-3)
