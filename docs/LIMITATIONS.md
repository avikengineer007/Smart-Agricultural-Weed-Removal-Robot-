# System Limitations & Unverified Hardware Tests

## Known Limitations
1. **Planar Ground Assumption**: Homography assumes a flat soil surface; >10 mm soil height variation introduces parallax error.
2. **Open-Loop Base Odometry**: `CoverageTracker` relies on commanded base distance; wheel slip on loose soil will cause drift without visual odometry or fiducials.
3. **Simulated Vision/Motion**: All automated tests in this repo run against `MockMotionController` and synthetic/folder images.

## Exact Tests to Run on Physical Hardware (UNVERIFIED)
- **E-Stop Test**: Command `XY` move, press physical E-Stop → verify 12V rail drops to 0V immediately and ESP32 emits `V1|0|ERR|ESTOP:HW_ESTOP`.
- **Unplugged Serial Test**: Disconnect USB during idle/move → verify ESP32 stops all axes within `500 ms` (`WATCHDOG_TIMEOUT`).
- **Unplugged Camera Test**: Disconnect USB camera → verify host software fails closed and does not actuate.
- **200-Plant Crop Trial**: Present 200 young spinach plants + weeds in 60 × 40 cm tray; verify 0 crop strikes and ≥80% weed removal.
