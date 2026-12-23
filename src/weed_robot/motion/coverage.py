"""Base movement & coverage tracking to avoid treating the same area twice."""

import math


class CoverageTracker:
    """Tracks treated world-frame cells across base movements."""

    def __init__(self, cell_size_mm: float = 15.0) -> None:
        if cell_size_mm <= 0:
            raise ValueError("cell_size_mm must be positive.")
        self.cell_size_mm = cell_size_mm
        self.base_offset_x_mm = 0.0
        self._treated_cells: set[tuple[int, int]] = set()

    def advance_base(self, delta_x_mm: float) -> None:
        """Update global base X offset after a base move."""
        self.base_offset_x_mm += delta_x_mm

    def to_world_coords(self, gantry_x_mm: float, gantry_y_mm: float) -> tuple[float, float]:
        """Convert gantry-local (x, y) to global bed/tray (x, y)."""
        return self.base_offset_x_mm + gantry_x_mm, gantry_y_mm

    def _cell_key(self, world_x_mm: float, world_y_mm: float) -> tuple[int, int]:
        return (
            math.floor(world_x_mm / self.cell_size_mm),
            math.floor(world_y_mm / self.cell_size_mm),
        )

    def is_treated(self, gantry_x_mm: float, gantry_y_mm: float) -> bool:
        wx, wy = self.to_world_coords(gantry_x_mm, gantry_y_mm)
        return self._cell_key(wx, wy) in self._treated_cells

    def mark_treated(self, gantry_x_mm: float, gantry_y_mm: float) -> None:
        wx, wy = self.to_world_coords(gantry_x_mm, gantry_y_mm)
        self._treated_cells.add(self._cell_key(wx, wy))
