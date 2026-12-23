"""Image-folder camera simulator."""

from pathlib import Path
from typing import Iterator
import cv2
import numpy as np


class ImageFolderCamera:
    """Simulates a downward camera by reading images from a folder."""

    SUPPORTED_EXTS = {".png", ".jpg", ".jpeg", ".bmp"}

    def __init__(self, folder_path: str | Path) -> None:
        self.folder_path = Path(folder_path)
        if not self.folder_path.exists():
            raise FileNotFoundError(f"Image folder not found: {self.folder_path}")
        self._files = sorted(
            p
            for p in self.folder_path.iterdir()
            if p.is_file() and p.suffix.lower() in self.SUPPORTED_EXTS
        )

    def __len__(self) -> int:
        return len(self._files)

    def frames(self) -> Iterator[tuple[str, np.ndarray]]:
        """Yield (filename, BGR_image) for each valid image in the folder."""
        for path in self._files:
            img = cv2.imread(str(path))
            if img is not None:
                yield path.name, img
