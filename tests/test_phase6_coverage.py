"""Phase 6 tests: base movement without treating the same area twice."""

from weed_robot.motion.coverage import CoverageTracker


def test_coverage_prevents_re_treatment_after_base_move() -> None:
    tracker = CoverageTracker(cell_size_mm=15.0)
    # Treat (200, 100) at base_offset=0 -> world (200, 100)
    assert not tracker.is_treated(200.0, 100.0)
    tracker.mark_treated(200.0, 100.0)
    assert tracker.is_treated(200.0, 100.0)

    # Advance base by +150 mm; same world spot is now at gantry_x = 50 mm
    tracker.advance_base(150.0)
    assert tracker.is_treated(50.0, 100.0)
    # New spot at gantry_x = 200 mm (world 350 mm) is untreated
    assert not tracker.is_treated(200.0, 100.0)
