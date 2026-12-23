"""Deterministic safety gate: the model proposes, deterministic code approves."""

from dataclasses import dataclass
import math

from weed_robot.config import CameraConfig, SafetyConfig, TrayConfig


@dataclass(frozen=True)
class WorldDetection:
    label: str  # "crop", "weed", "unknown"
    confidence: float
    x_mm: float
    y_mm: float


@dataclass(frozen=True)
class GateDecision:
    approved: bool
    reason: str


class SafetyGate:
    """Fail-closed deterministic gate for weed actuation."""

    def __init__(
        self,
        safety: SafetyConfig,
        tray: TrayConfig,
        camera: CameraConfig,
    ) -> None:
        self.safety = safety
        self.tray = tray
        self.camera = camera

    def evaluate_target(
        self,
        target: WorldDetection,
        crops: list[WorldDetection],
        laplacian_var: float,
        link_alive: bool = True,
    ) -> GateDecision:
        if not link_alive:
            return GateDecision(False, "FAIL_CLOSED:serial_link_lost")
        if laplacian_var < self.camera.min_laplacian_var:
            return GateDecision(False, "FAIL_CLOSED:blurred_frame")
        if target.label != "weed":
            return GateDecision(False, f"FAIL_CLOSED:non_weed_class:{target.label}")
        if target.confidence < self.safety.min_confidence:
            return GateDecision(False, "FAIL_CLOSED:low_confidence")
        if not (
            self.tray.gantry_x_min_mm <= target.x_mm <= self.tray.gantry_x_max_mm
            and self.tray.gantry_y_min_mm <= target.y_mm <= self.tray.gantry_y_max_mm
        ):
            return GateDecision(False, "FAIL_CLOSED:out_of_soft_limits")

        excl = self.safety.total_exclusion_radius_mm
        for crop in crops:
            dist = math.hypot(target.x_mm - crop.x_mm, target.y_mm - crop.y_mm)
            if dist < excl:
                return GateDecision(
                    False,
                    f"REJECTED:within_crop_exclusion({dist:.1f}mm<{excl:.1f}mm)",
                )

        return GateDecision(True, "APPROVED")
