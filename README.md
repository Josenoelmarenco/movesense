# Dynamic Knee Alignment Evaluation with Movesense IMU

[![Python](https://img.shields.io/badge/Python-3.11%2B-blue?logo=python&logoColor=white)](https://www.python.org/)
[![Jupyter](https://img.shields.io/badge/Jupyter-Notebook-orange?logo=jupyter&logoColor=white)](https://jupyter.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-macOS%20%7C%20Linux-lightgrey?logo=apple)](https://www.apple.com/macos/)
[![Domain](https://img.shields.io/badge/Domain-Health%20Technology-red)](https://en.wikipedia.org/wiki/Health_technology)

> Academic prototype developed at **Metropolia University of Applied Sciences** (Health Technology specialisation)  
> Course: *Mittaustiedon käsittely ja visualisointi* — TX00EY09-3003 · Group 5

A prototype system for **real-time biomechanical analysis of squat mechanics** using a wearable Movesense IMU sensor. The system streams 6-axis inertial data over BLE, runs it through a full signal processing pipeline to compute joint angles in the sagittal and frontal planes, automatically detects and counts squat repetitions, and flags patterns consistent with **dynamic knee valgus** — all from a single low-cost sensor placed on the tibia.

---

## Results

The pipeline extracts orientation angles from raw IMU data and segments each squat cycle automatically.

| Squat Cycle Detection | Velocity Profile | Micro-Stability Analysis |
|---|---|---|
| ![output](figures/Mar_output.png) | ![velocity](figures/velociti.png) | ![stability](figures/micro_stability.png) |

---

## Tech Stack

| Layer | Technology | Purpose |
|---|---|---|
| Sensor firmware | Movesense GATT SensorData (C++) | IMU data acquisition |
| BLE communication | `bleak` (Python async) | Wireless data streaming |
| Signal processing | `numpy`, `scipy` | Filtering, peak detection |
| Orientation | Complementary filter | Roll / pitch angle computation |
| Analysis environment | Jupyter Notebook | Exploration and visualisation |
| Visualisation | `matplotlib` | Time-series and result plots |

---

## System Architecture

```
┌─────────────────┐         ┌──────────────────────┐         ┌──────────────────────┐
│  Movesense IMU  │──BLE──▶ │  Python / Jupyter    │────────▶│  Results & Figures   │
│                 │         │                      │         │                      │
│  AccX/Y/Z       │         │  1. Load CSV         │         │  • Rep count         │
│  GyroX/Y/Z      │         │  2. Butterworth LPF  │         │  • Squat depth       │
│  52 Hz (IMU6)   │         │  3. Roll/Pitch       │         │  • Tempo metrics     │
│                 │         │  4. Peak detection   │         │  • Valgus indicators │
└─────────────────┘         └──────────────────────┘         └──────────────────────┘
```

---

## Repository Structure

```
movesense/
├── data/
│   ├── raw/                            # Raw CSV recordings from Movesense sensor
│   └── processed/                      # Filtered and cleaned data
├── movesense-device-app/               # C++ firmware source (Movesense GATT SensorData)
├── notebooks/
│   ├── movesense_datastream_imu.ipynb  # BLE acquisition and CSV logging
│   └── Movesense_analyysi_versio_2.ipynb # Full analysis pipeline (filter → angles → segmentation)
├── figures/                            # Output plots and result images
├── .gitignore
├── requirements.txt
├── CHANGELOG.md
├── LICENSE
└── README.md
```

---

## Getting Started

### Prerequisites

- Python ≥ 3.11
- macOS or Linux (BLE stack required by `bleak`)
- Movesense sensor flashed with GATT SensorData firmware

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/Josenoelmarenco/movesense.git
cd movesense

# 2. Create a virtual environment
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Open the notebooks
jupyter notebook notebooks/
```

### Running the analysis

1. **Acquire data** → open `movesense_datastream_imu.ipynb`, pair your Movesense sensor, and run the cells to stream and save IMU data as `.csv` files in `data/raw/`.
2. **Analyse** → open `Movesense_analyysi_versio_2.ipynb` and run all cells to reproduce the filtering, angle computation, squat segmentation, and plots.

> **Note:** If you do not have a physical sensor, sample recordings are already included in `data/raw/`.

---

## Signal Processing Pipeline

The analysis follows a five-stage pipeline implemented in `Movesense_analyysi_versio_2.ipynb`:

**1. Data loading** — reads `.csv` files from `data/raw/`, validates timestamps and column integrity.

**2. Filtering** — applies a Butterworth low-pass filter (fc ≈ 5 Hz, order 4) to remove high-frequency noise and motion artefacts from all six IMU channels.

**3. Orientation estimation** — computes instantaneous `roll (θ)` and `pitch (φ)` using a complementary filter fusing accelerometer and gyroscope data:
- `roll` → sagittal-plane angle, correlates with squat depth
- `pitch` → frontal-plane angle, captures potential lateral deviation (valgus indicator)

**4. Squat segmentation** — detects peaks and valleys in the `GyroY` / `roll` signal to identify repetition boundaries and auto-count squats.

**5. Per-repetition metrics** — extracts depth (minimum `pitch` per rep), tempo (cycle duration), and regularity (amplitude/timing variance across reps).

---

## Measurement Protocol

| Parameter | Details |
|---|---|
| Sensor placement | Proximal tibia, anterior surface, just below the patella |
| Fixation | Adjustable strap with rigid + flexible padding to minimise artefacts |
| Calibration phase | 5 s quiet standing before each recording |
| Protocol | 2 × 5 squats (10 repetitions total), controlled pace |
| Sampling rate | ≈ 52 Hz (IMU6 mode) |
| Recorded channels | AccX/Y/Z (m/s²), GyroX/Y/Z (rad/s) |

---

## Key Technical Highlights

- Implemented **async BLE communication** with `bleak` to stream sensor data in real time from a Movesense device to a Python environment
- Built a **signal processing pipeline from scratch**: noise filtering, complementary filter for orientation, and automated squat cycle detection
- Explored the practical challenges of **wearable sensor placement** and motion artefact reduction
- Designed and followed a **biomechanical measurement protocol** aligned with sports science standards
- Produced a **Figma UI prototype** for presenting the results to physiotherapy students

---

## Disclaimer

> ⚠️ This system is developed **for educational and demonstration purposes only**.  
> It is **not** a certified medical device and **must not** be used for clinical diagnosis or any medical decision-making.

---

## Team

**Group 5 — Metropolia University of Applied Sciences**

| Name | Contribution |
|---|---|
| Noel Marenco | Signal processing pipeline, BLE acquisition, repository maintenance |
| Yamama Al-\* | Data analysis, documentation |
| Ali Al-\* | Sensor firmware, hardware integration |
| Muhamad | Visualisation, sprint reporting |

**Course staff:** Juha Havukumpu · Mikael Soini · Saana Vallius · Sakari Lukkarinen · Tom Thiel

---

## License

Distributed under the MIT License — see [LICENSE](LICENSE) for details.
