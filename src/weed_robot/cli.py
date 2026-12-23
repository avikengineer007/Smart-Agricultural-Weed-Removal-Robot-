"""Rich terminal dashboard CLI for the weed removal robot."""

import argparse
from rich.console import Console
from rich.table import Table

from weed_robot.config import load_config
from weed_robot.sim.mock_motion import MockMotionController


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Smart Weed Removal Robot CLI")
    parser.add_argument("--config", default="config/default.yaml", help="Path to YAML config")
    parser.add_argument("--status", action="store_true", help="Print controller status")
    args = parser.parse_args(argv)

    cfg = load_config(args.config)
    ctrl = MockMotionController(cfg.tray)
    ctrl.home()
    st = ctrl.status()

    console = Console()
    table = Table(title="Smart Weed Removal Robot — Status")
    table.add_column("Parameter", style="cyan")
    table.add_column("Value", style="green")
    table.add_row("Dry Run (Default)", str(cfg.system.dry_run))
    table.add_row("Homed", str(st.homed))
    table.add_row("Z At Top", str(st.z_at_top))
    table.add_row("E-Stop Active", str(st.estop_active))
    table.add_row("Pose (mm)", f"({st.pose.x_mm:.1f}, {st.pose.y_mm:.1f}, {st.pose.z_mm:.1f})")
    table.add_row("Total Exclusion Radius", f"{cfg.safety.total_exclusion_radius_mm:.1f} mm")
    console.print(table)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
