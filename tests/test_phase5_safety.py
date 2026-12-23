"""Phase 5 tests: deterministic safety gate & zero crop strikes in 200 trials."""

import random

from weed_robot.config import CameraConfig, SafetyConfig, TrayConfig
from weed_robot.safety.gate import SafetyGate, WorldDetection


def _make_gate() -> SafetyGate:
    return SafetyGate(SafetyConfig(), TrayConfig(), CameraConfig())


def test_fail_closed_conditions() -> None:
    gate = _make_gate()
    weed = WorldDetection("weed", 0.95, 200.0, 200.0)
    crops = [WorldDetection("crop", 0.95, 100.0, 100.0)]

    assert not gate.evaluate_target(weed, crops, laplacian_var=100.0, link_alive=False).approved
    assert not gate.evaluate_target(weed, crops, laplacian_var=10.0, link_alive=True).approved
    assert not gate.evaluate_target(
        WorldDetection("unknown", 0.99, 200.0, 200.0), crops, 100.0
    ).approved
    assert not gate.evaluate_target(
        WorldDetection("weed", 0.40, 200.0, 200.0), crops, 100.0
    ).approved
    assert not gate.evaluate_target(
        WorldDetection("weed", 0.95, 999.0, 200.0), crops, 100.0
    ).approved


def test_zero_crop_strikes_in_200_presentations() -> None:
    gate = _make_gate()
    rng = random.Random(42)
    excl = gate.safety.total_exclusion_radius_mm
    crop_strikes = 0

    for _ in range(200):
        crop = WorldDetection("crop", 0.95, rng.uniform(50, 400), rng.uniform(50, 300))
        # Place weed either inside or outside exclusion radius
        dx = rng.uniform(-60, 60)
        dy = rng.uniform(-60, 60)
        weed = WorldDetection("weed", 0.90, crop.x_mm + dx, crop.y_mm + dy)
        decision = gate.evaluate_target(weed, [crop], laplacian_var=120.0)
        if decision.approved and (dx * dx + dy * dy) ** 0.5 < excl:
            crop_strikes += 1

    assert crop_strikes == 0
