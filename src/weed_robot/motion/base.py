"""Abstract motion controller interface and state types."""

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class Pose:
    x_mm: float = 0.0
    y_mm: float = 0.0
    z_mm: float = 0.0


@dataclass
class ControllerStatus:
    homed: bool = False
    estop_active: bool = False
    z_at_top: bool = True
    pose: Pose = None  # type: ignore[assignment]

    def __post_init__(self) -> None:
        if self.pose is None:
            self.pose = Pose()


class MotionError(RuntimeError):
    """Raised when a motion safety rule or hardware limit is violated."""


class MotionController(ABC):
    """Base interface for mock and ESP32 serial motion controllers."""

    @abstractmethod
    def home(self) -> ControllerStatus:
        """Home all axes (Z first, then X/Y)."""

    @abstractmethod
    def move_xy(self, x_mm: float, y_mm: float) -> ControllerStatus:
        """Move XY gantry. Requires Z at top and homed."""

    @abstractmethod
    def actuate_z(self, z_mm: float, dry_run: bool = True) -> ControllerStatus:
        """Lower tool to z_mm and retract, unless dry_run is True."""

    @abstractmethod
    def move_base(self, distance_mm: float) -> ControllerStatus:
        """Move wheeled base forward/backward. Requires Z at top."""

    @abstractmethod
    def heartbeat(self) -> None:
        """Send host heartbeat to keep firmware watchdog alive."""

    @abstractmethod
    def estop(self) -> None:
        """Trigger software E-stop."""

    @abstractmethod
    def status(self) -> ControllerStatus:
        """Return current controller status."""
