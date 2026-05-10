# Changelog

All notable changes to this project are documented here.  
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).

---

## [1.0.0] — 2025-11-25 · Sprint 3 final delivery

### Added
- Finalised squat detection algorithm with automatic rep counting
- Per-repetition metrics: depth, tempo, and regularity
- `Movesense_analyysi_versio_2.ipynb` — full signal processing pipeline
- Figma UI prototype for presenting results to end users
- Final project report and course presentation materials

### Changed
- Improved sensor fixation design to reduce motion artefacts
- Refined Butterworth low-pass filter parameters (fc = 5 Hz, order 4)
- Refactored orientation computation into reusable functions

---

## [0.2.0] — 2025-11-11 · Sprint 2

### Added
- Noise removal via Butterworth low-pass filter
- Roll and pitch angle computation from accelerometer + gyroscope
- Visual markers for each squat repetition in time-series plots
- Additional pilot measurements following the defined squat protocol

### Changed
- Consolidated physical prototype — improved strap and sensor fixation
- Structured notebooks with clear sections (Imports → Load → Preprocess → Analyse → Plot)

---

## [0.1.0] — 2025-10-27 · Sprint 1

### Added
- Repository created and initial backlog set up
- Development environment configured (Python 3.11+, Jupyter, BLE libraries)
- Movesense sensor paired, firmware updated to GATT SensorData
- First pilot measurement: 2 × 5 squats → IMU6 `.csv` data recorded
- `movesense_datastream_imu.ipynb` — BLE acquisition and CSV logging notebook
- Background study and intended-use documentation started
