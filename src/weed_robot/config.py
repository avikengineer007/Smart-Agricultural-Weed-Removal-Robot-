"""YAML configuration loader and validation."""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
import yaml


@dataclass
class SystemConfig:
    dry_run: bool = True
    cycle_delay_s: float = 0.2
    db_path: str = "data/robot_logs.sqlite"


@dataclass
class TrayConfig:
    width_mm: float = 600.0
    height_mm: float = 400.0
    gantry_x_min_mm: float = 0.0
    gantry_x_max_mm: float = 450.0
    gantry_y_min_mm: float = 0.0
    gantry_y_max_mm: float = 350.0
    z_top_mm: float = 0.0
    z_actuate_mm: float = 25.0


@dataclass
class CameraConfig:
    source: str = "folder"
    folder_path: str = "data/sim_frames"
    device_index: int = 0
    width_px: int = 1280
    height_px: int = 720
    min_laplacian_var: float = 60.0


@dataclass
class SafetyConfig:
    min_confidence: float = 0.65
    crop_exclusion_radius_mm: float = 25.0
    tool_radius_mm: float = 6.0
    localization_error_margin_mm: float = 10.0
    heartbeat_timeout_ms: int = 500
    motion_timeout_ms: int = 5000

    @property
    def total_exclusion_radius_mm(self) -> float:
        """Total exclusion radius = crop + tool + localization error margin."""
        return (
            self.crop_exclusion_radius_mm
            + self.tool_radius_mm
            + self.localization_error_margin_mm
        )


@dataclass
class SerialConfig:
    port: str = "COM3"
    baudrate: int = 115200
    protocol_version: int = 1


@dataclass
class RobotConfig:
    system: SystemConfig = field(default_factory=SystemConfig)
    tray: TrayConfig = field(default_factory=TrayConfig)
    camera: CameraConfig = field(default_factory=CameraConfig)
    safety: SafetyConfig = field(default_factory=SafetyConfig)
    serial: SerialConfig = field(default_factory=SerialConfig)


def _merge_dataclass(cls: type, data: dict[str, Any] | None) -> Any:
    if not data:
        return cls()
    valid_keys = {f.name for f in cls.__dataclass_fields__.values()}
    filtered = {k: v for k, v in data.items() if k in valid_keys}
    return cls(**filtered)


def load_config(path: str | Path) -> RobotConfig:
    """Load RobotConfig from a YAML file."""
    cfg_path = Path(path)
    with cfg_path.open("r", encoding="utf-8") as f:
        raw = yaml.safe_load(f) or {}
    return RobotConfig(
        system=_merge_dataclass(SystemConfig, raw.get("system")),
        tray=_merge_dataclass(TrayConfig, raw.get("tray")),
        camera=_merge_dataclass(CameraConfig, raw.get("camera")),
        safety=_merge_dataclass(SafetyConfig, raw.get("safety")),
        serial=_merge_dataclass(SerialConfig, raw.get("serial")),
    )
