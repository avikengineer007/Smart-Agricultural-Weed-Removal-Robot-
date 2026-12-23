"""Dataset management with strict plant/session splitting to prevent leakage."""

from dataclasses import dataclass
from pathlib import Path
import random


CLASSES = ("crop", "weed", "unknown")


@dataclass(frozen=True)
class SampleRecord:
    image_path: Path
    mask_path: Path
    session_id: str
    plant_id: str


def split_by_session_and_plant(
    samples: list[SampleRecord],
    val_ratio: float = 0.2,
    test_ratio: float = 0.1,
    seed: int = 42,
) -> tuple[list[SampleRecord], list[SampleRecord], list[SampleRecord]]:
    """Split samples into train/val/test grouped by (session_id, plant_id) so
    no plant or session appears in more than one split.
    """
    groups: dict[tuple[str, str], list[SampleRecord]] = {}
    for s in samples:
        groups.setdefault((s.session_id, s.plant_id), []).append(s)

    keys = sorted(groups.keys())
    rng = random.Random(seed)
    rng.shuffle(keys)

    n = len(keys)
    n_test = max(1, int(round(n * test_ratio))) if n >= 3 and test_ratio > 0 else 0
    n_val = max(1, int(round(n * val_ratio))) if n >= 2 and val_ratio > 0 else 0
    if n_test + n_val >= n:
        n_val = max(0, n - n_test - 1)

    test_keys = set(keys[:n_test])
    val_keys = set(keys[n_test : n_test + n_val])

    train, val, test = [], [], []
    for k, items in groups.items():
        if k in test_keys:
            test.extend(items)
        elif k in val_keys:
            val.extend(items)
        else:
            train.extend(items)
    return train, val, test
