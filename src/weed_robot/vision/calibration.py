"""Camera ground-plane homography calibration and localization error measurement."""

import cv2
import numpy as np


class GroundPlaneCalibrator:
    """Maps image pixel coordinates (u, v) to tray coordinates (x_mm, y_mm)."""

    def __init__(self, homography: np.ndarray) -> None:
        if homography.shape != (3, 3):
            raise ValueError("Homography must be a 3x3 matrix.")
        self.H = homography.astype(np.float64)

    @classmethod
    def from_point_pairs(
        cls,
        pixel_pts: np.ndarray,
        world_mm_pts: np.ndarray,
    ) -> "GroundPlaneCalibrator":
        """Fit homography from Nx2 pixel points and Nx2 world mm points."""
        if len(pixel_pts) < 4 or len(pixel_pts) != len(world_mm_pts):
            raise ValueError("Need at least 4 matching point pairs.")
        H, _ = cv2.findHomography(
            np.asarray(pixel_pts, dtype=np.float32),
            np.asarray(world_mm_pts, dtype=np.float32),
            method=cv2.RANSAC,
        )
        if H is None:
            raise RuntimeError("Failed to compute homography.")
        return cls(H)

    def pixel_to_mm(self, u: float, v: float) -> tuple[float, float]:
        """Project a single (u, v) pixel point to (x_mm, y_mm)."""
        pt = np.array([[[u, v]]], dtype=np.float64)
        out = cv2.perspectiveTransform(pt, self.H)
        return float(out[0, 0, 0]), float(out[0, 0, 1])


def evaluate_marker_error_mm(
    calibrator: GroundPlaneCalibrator,
    measured_px: list[tuple[float, float]],
    true_mm: list[tuple[float, float]],
) -> dict[str, float]:
    """Compute mean, max, and p95 Euclidean localization error in mm."""
    errors = []
    for (u, v), (tx, ty) in zip(measured_px, true_mm):
        px, py = calibrator.pixel_to_mm(u, v)
        errors.append(float(np.hypot(px - tx, py - ty)))
    arr = np.asarray(errors, dtype=np.float64)
    return {
        "mean_mm": float(arr.mean()),
        "p95_mm": float(np.percentile(arr, 95)),
        "max_mm": float(arr.max()),
    }
