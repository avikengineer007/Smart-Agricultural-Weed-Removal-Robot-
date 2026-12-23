"""Phase 2 tests: dataset leakage-free split, blur check, stem centroid, CUDA training."""

from pathlib import Path
import numpy as np
import pytest
import torch

from weed_robot.vision.dataset import SampleRecord, split_by_session_and_plant
from weed_robot.vision.model import (
    TinyWeedSegNet,
    compute_laplacian_variance,
    extract_stem_center,
    train_one_epoch,
)


def test_split_no_leakage() -> None:
    samples = [
        SampleRecord(Path(f"img_{i}.png"), Path(f"m_{i}.png"), f"s{i // 2}", f"p{i // 2}")
        for i in range(10)
    ]
    train, val, test = split_by_session_and_plant(samples, val_ratio=0.2, test_ratio=0.2)
    train_keys = {(s.session_id, s.plant_id) for s in train}
    val_keys = {(s.session_id, s.plant_id) for s in val}
    test_keys = {(s.session_id, s.plant_id) for s in test}
    assert train_keys.isdisjoint(val_keys)
    assert train_keys.isdisjoint(test_keys)
    assert val_keys.isdisjoint(test_keys)
    assert len(train) + len(val) + len(test) == len(samples)


def test_blur_and_stem_center() -> None:
    flat = np.full((64, 64, 3), 128, dtype=np.uint8)
    assert compute_laplacian_variance(flat) < 1.0

    mask = np.zeros((64, 64), dtype=np.uint8)
    mask[20:30, 40:50] = 1
    cx, cy = extract_stem_center(mask)  # type: ignore[misc]
    assert cx == pytest.approx(44.5)
    assert cy == pytest.approx(24.5)


def test_tiny_segnet_cuda_step() -> None:
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = TinyWeedSegNet(num_classes=4).to(device)
    opt = torch.optim.Adam(model.parameters(), lr=1e-3)
    imgs = torch.randn(2, 3, 64, 64)
    masks = torch.randint(0, 4, (2, 64, 64))
    loss = train_one_epoch(model, imgs, masks, opt, device)
    assert np.isfinite(loss)
