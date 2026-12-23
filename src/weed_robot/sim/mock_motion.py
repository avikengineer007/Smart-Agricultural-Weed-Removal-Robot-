"""Mock motion controller enforcing all safety invariants."""

from weed_robot.config import TrayConfig
from weed_robot.motion.base import ControllerStatus, MotionController, MotionError, Pose


class MockMotionController(MotionController):
    """In-memory mock of the ESP32 gantry + base controller."""

    def __init__(self, tray: TrayConfig | None = None) -> None:
        self.tray = tray or TrayConfig()
        self._status = ControllerStatus(
            homed=False, estop_active=False, z_at_top=True, pose=Pose(0.0, 0.0, 0.0)
        )
        self.history: list[str] = []

    def _require_ready(self) -> None:
        if self._status.estop_active:
            raise MotionError("E-stop is active; motion blocked.")
        if not self._status.homed:
            raise MotionError("Controller is not homed.")
        if not self._status.z_at_top:
            raise MotionError("Tool must be raised (Z at top) before XY or base move.")

    def home(self) -> ControllerStatus:
        if self._status.estop_active:
            raise MotionError("Cannot home while E-stop is active.")
        self._status.pose = Pose(0.0, 0.0, self.tray.z_top_mm)
        self._status.z_at_top = True
        self._status.homed = True
        self.history.append("HOME")
        return self.status()

    def move_xy(self, x_mm: float, y_mm: float) -> ControllerStatus:
        self._require_ready()
        if not (self.tray.gantry_x_min_mm <= x_mm <= self.tray.gantry_x_max_mm):
            raise MotionError(f"X={x_mm} out of soft limits.")
        if not (self.tray.gantry_y_min_mm <= y_mm <= self.tray.gantry_y_max_mm):
            raise MotionError(f"Y={y_mm} out of soft limits.")
        self._status.pose.x_mm = x_mm
        self._status.pose.y_mm = y_mm
        self.history.append(f"MOVE_XY({x_mm:.1f},{y_mm:.1f})")
        return self.status()

    def actuate_z(self, z_mm: float, dry_run: bool = True) -> ControllerStatus:
        self._require_ready()
        if z_mm < self.tray.z_top_mm or z_mm > self.tray.z_actuate_mm + 5.0:
            raise MotionError(f"Z={z_mm} out of soft limits.")
        if dry_run:
            self.history.append(f"ACTUATE_Z_DRY({z_mm:.1f})")
            return self.status()
        # Simulate lowering and immediately retracting
        self._status.z_at_top = False
        self._status.pose.z_mm = z_mm
        self._status.pose.z_mm = self.tray.z_top_mm
        self._status.z_at_top = True
        self.history.append(f"ACTUATE_Z_LIVE({z_mm:.1f})")
        return self.status()

    def move_base(self, distance_mm: float) -> ControllerStatus:
        self._require_ready()
        self.history.append(f"MOVE_BASE({distance_mm:.1f})")
        return self.status()

    def heartbeat(self) -> None:
        self.history.append("HEARTBEAT")

    def estop(self) -> None:
        self._status.estop_active = True
        self.history.append("ESTOP")

    def status(self) -> ControllerStatus:
        return ControllerStatus(
            homed=self._status.homed,
            estop_active=self._status.estop_active,
            z_at_top=self._status.z_at_top,
            pose=Pose(
                self._status.pose.x_mm,
                self._status.pose.y_mm,
                self._status.pose.z_mm,
            ),
        )
