# Smart Agricultural Weed Removal Robot

Precision mechanical weed removal prototype with fail-closed deterministic safety, PyTorch CUDA vision, and ESP32 motion control.

## Quick Start (Simulator)
```bash
pip install -e .[dev]
pytest -v
python -m weed_robot.cli --status
```

## Hardware Verification (UNVERIFIED — Requires Physical Hardware)
1. Flash `firmware/` to ESP32 using PlatformIO (`pio run -t upload`).
2. Verify physical E-Stop cuts 12V actuator rail while ESP32 reports `ESTOP_ACTIVE`.
3. Run camera calibration on physical checkerboard/markers and verify `p95_mm < 10.0`.
4. Run dry-run (`dry_run: true`) over artificial plants before enabling live actuation.
