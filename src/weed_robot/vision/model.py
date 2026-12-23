"""Lightweight PyTorch segmentation model, blur check, and stem-center extraction."""

from dataclasses import dataclass
import cv2
import numpy as np
import torch
import torch.nn as nn


@dataclass
class Detection:
    label: str  # "crop", "weed", or "unknown"
    confidence: float
    stem_px: tuple[float, float]  # (x, y) in image pixels
    area_px: int


def compute_laplacian_variance(bgr_image: np.ndarray) -> float:
    """Measure image sharpness; low values indicate motion/focus blur."""
    gray = cv2.cvtColor(bgr_image, cv2.COLOR_BGR2GRAY)
    return float(cv2.Laplacian(gray, cv2.CV_64F).var())


def extract_stem_center(mask: np.ndarray) -> tuple[float, float] | None:
    """Compute the centroid (x, y) of a binary mask, not the bounding-box corner."""
    ys, xs = np.nonzero(mask > 0)
    if len(xs) == 0:
        return None
    return float(xs.mean()), float(ys.mean())


class TinyWeedSegNet(nn.Module):
    """Lightweight 4-class (bg, crop, weed, unknown) UNet-style encoder-decoder.

    Licensed BSD-3-Clause (custom PyTorch module, no AGPL dependencies).
    """

    def __init__(self, num_classes: int = 4) -> None:
        super().__init__()
        self.enc = nn.Sequential(
            nn.Conv2d(3, 16, 3, padding=1),
            nn.BatchNorm2d(16),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2),
            nn.Conv2d(16, 32, 3, padding=1),
            nn.BatchNorm2d(32),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2),
        )
        self.dec = nn.Sequential(
            nn.ConvTranspose2d(32, 16, 2, stride=2),
            nn.ReLU(inplace=True),
            nn.ConvTranspose2d(16, num_classes, 2, stride=2),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.dec(self.enc(x))


def train_one_epoch(
    model: nn.Module,
    images: torch.Tensor,
    masks: torch.Tensor,
    optimizer: torch.optim.Optimizer,
    device: torch.device,
) -> float:
    """Run one training step/epoch on a batch and return cross-entropy loss."""
    model.train()
    images = images.to(device)
    masks = masks.to(device)
    optimizer.zero_grad()
    logits = model(images)
    loss = nn.functional.cross_entropy(logits, masks)
    loss.backward()
    optimizer.step()
    return float(loss.item())
