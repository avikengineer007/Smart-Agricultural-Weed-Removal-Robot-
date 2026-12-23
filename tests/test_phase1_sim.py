"""Phase 1 tests: config, SQLite logger, image-folder camera, mock motion."""

from pathlib import Path
import cv2
import numpy as np
import pytest

from weed_robot.config import load_config
from weed_robot.motion.base import MotionError
from weed_robot.sim.camera import ImageFolderCamera
from weed_robot.sim.mock_motion import MockMotionController
from weed_robot.storage.db import RobotLogger


def test_load_default_config() -> None:
    cfg = load_config("config/default.yaml")
    assert cfg.system.dry_run is True
    assert cfg.tray.width_mm == 600.0
    assert cfg.safety.total_exclusion_radius_mm == pytest.approx(41.0)


def test_sqlite_logger(tmp_path: Path) -> None:
    db = RobotLogger(tmp_path / "test.sqlite")
    db.log_event("INFO", "SIM", "Started simulator")
    db.log_actuation(100.0, 120.0, 25.0, dry_run=True, approved=True, reason="ok")
    assert db.count_events("SIM") == 1
    db.close()


def test_image_folder_camera(tmp_path: Path) -> None:
    img = np.zeros((100, 100, 3), dtype=np.uint8)
    cv2.imwrite(str(tmp_path / "frame_01.png"), img)
    cv2.imwrite(str(tmp_path / "frame_02.jpg"), img)
    cam = ImageFolderCamera(tmp_path)
    assert len(cam) == 2
    frames = list(cam.frames())
    assert [name for name, _ in frames] == ["frame_01.png", "frame_02.jpg"]


def test_mock_motion_safety_invariants() -> None:
    ctrl = MockMotionController()
    # Must home first
    with pytest.raises(MotionError, match="not homed"):
        ctrl.move_xy(50.0, 50.0)

    ctrl.home()
    st = ctrl.move_xy(100.0, 150.0)
    assert st.pose.x_mm == 100.0
    assert st.pose.y_mm == 150.0

    # Soft limits enforced
    with pytest.raises(MotionError, match="soft limits"):
        ctrl.move_xy(999.0, 10.0)

    # Dry-run by default
    ctrl.actuate_z(20.0, dry_run=True)
    assert "ACTUATE_Z_DRY(20.0)" in ctrl.history

    # E-stop blocks all motion
    ctrl.estop()
    with pytest.raises(MotionError, match="E-stop"):
        ctrl.move_xy(10.0, 10.0)
