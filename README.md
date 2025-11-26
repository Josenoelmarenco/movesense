Here’s the README in English, ready to paste into `README.md` on GitLab:

---

# Dynamic Knee Alignment Evaluation with Movesense IMU

**Course:** Mittaustiedon käsittely ja visualisointi (TX00EY09-3003)
**Group:** 5

This repository contains the code, data and documentation for a prototype developed in the course **“Mittaustiedon käsittely ja visualisointi”** at Metropolia University of Applied Sciences.

The prototype uses a **Movesense IMU sensor** attached to the lower limb to analyse **dynamic knee alignment during squats** and to estimate **squat depth**.

> ⚠️ **Important notice**
> This system is intended **only for educational and demonstration purposes**.
> It is **not** a certified medical device and **must not be used for diagnosis or clinical decision-making.**

---

## 1. Project goal

* Build a **teaching-oriented prototype** that:

  * Detects patterns related to **knee valgus** during squats.
  * Estimates **squat depth** from calculated joint angles.
  * Visualises the results in a clear way for technology and physiotherapy students.
* Implement a complete **signal processing pipeline**:

  1. Data acquisition with a Movesense IMU (IMU6).
  2. Preprocessing and filtering of raw signals.
  3. Calculation of orientation and movement parameters.
  4. Visualisation and reporting of the results.
* Prepare the basis for a **UI prototype (Figma)** that presents the results to the end user.

---

## 2. System architecture

1. **Sensor**

   * Movesense IMU with *GATT SensorData* firmware.
   * Measures: `AccX, AccY, AccZ, GyroX, GyroY, GyroZ` (IMU6).

2. **Communication**

   * **BLE** connection between Movesense and an **iPhone/Mac**.
   * Streaming of data into a Jupyter Notebook using the `bleak` library.

3. **Data acquisition**

   * Notebook: `movesense_datastream_imu.ipynb`
   * Saves recordings into `.csv` files (e.g.
     `ms0149_imu6_2025-11-10_19-49-39.csv`).

4. **Preprocessing and analysis**

   * Notebook: `Movesense_analyysi_versio_2.ipynb` and helper scripts (e.g. `orientation.py`).
   * Low-pass filtering (≤ 5 Hz), computation of `roll` and `pitch`, detection of repetitions.

5. **Visualisation**

   * Time series plots of acceleration, angular velocity and leg angles.
   * Visual identification of each squat cycle.

6. **User interface prototype (Sprint 3)**

   * Figma prototype to show:

     * Number of repetitions.
     * Squat depth.
     * Possible deviations in knee alignment.

---

## 3. Repository structure

```text
├── data/
│   ├── raw/           # Raw sensor data (.csv)
│   └── processed/     # Filtered / cleaned data
├── notebooks/
│   ├── movesense_datastream_imu.ipynb      # Acquisition and IMU6 logging
│   ├── Movesense_analyysi_versio_2.ipynb   # Preprocessing, analysis, plots
│   └── other_notebooks.ipynb               # Additional experiments
├── src/
│   ├── orientation.py   # Orientation and angle calculations (roll/pitch, etc.)
│   └── utils/           # Helper functions (filters, data loading, …)
├── figures/
│   └── *.png            # Exported plots for the report
├── docs/
│   ├── Taustaselvitys/                  # Section 2 – Background study
│   ├── Prototyypin_suunniteltu_käyttö/  # Section 3 – Intended use
│   ├── Prototyypin_kehitys/             # Section 4 – Prototype development
│   └── Prototyypin_testaus_ja_tulokset/ # Section 5 – Testing and results
└── README.md
```

The exact structure may evolve slightly, but the goal is to keep **code, data, figures and reports clearly separated**.

---

## 4. Software requirements

* **Python** ≥ 3.11 (tested with 3.13)
* Recommended: a virtual environment (`venv` or `conda`)

Main packages:

```text
numpy
pandas
matplotlib
scipy
bleak
nest_asyncio
jupyter
```

Example installation:

```bash
# 1. Clone the repository
git clone <REPOSITORY-URL>
cd <REPO-FOLDER>

# 2. Create virtual environment (example with venv)
python -m venv .venv
source .venv/bin/activate      # On Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt
```

*(If `requirements.txt` is missing, install the packages above manually.)*

---

## 5. Measurement protocol

* **Sensor placement**

  * Movesense is attached to the **proximal tibia**, just **below the patella**, on the anterior side of the leg.
  * Fixed with an adjustable strap and a combination of rigid + flexible material to minimise motion artefacts.

* **Pilot measurement scenario**

  * 5 s of **calibration** in quiet standing.
  * **2 × 5 squats** (10 repetitions in total), controlled and at comfortable speed.
  * Sampling frequency ≈ **52 Hz** (IMU6).

* **Recorded variables**

  * Linear acceleration: `AccX`, `AccY`, `AccZ` (m/s²).
  * Angular velocity: `GyroX`, `GyroY`, `GyroZ` (rad/s).

* **Safety**

  * All tests performed in a lab environment under teacher supervision.
  * The test subject can stop at any time in case of pain or discomfort.

---

## 6. Signal processing and metrics

1. **Data loading and alignment**

   * Load `.csv` files from `data/raw/`.
   * Check time stamps and integrity of columns.

2. **Filtering**

   * Apply a low-pass filter (Butterworth or equivalent) with
     cut-off frequency `fc ≈ 5 Hz` to remove high-frequency noise.

3. **Orientation and angles**

   * Use `orientation.py` to compute:

     * `roll (θ)` – angle in the sagittal plane / related to squat depth.
     * `pitch (φ)` – angle in the frontal plane (potential lateral deviation).

4. **Squat segmentation**

   * Detect **peaks and valleys** in `GyroY/GyroZ` and/or `roll` to separate repetitions.
   * Automatically count the number of squats (`reps`).

5. **Key metrics**

   * **Depth** → minimum `pitch` or maximum `roll` value per repetition.
   * **Tempo** → time between repetitions (cycle duration).
   * **Regularity** → variation between repetitions (timing and amplitude).
   * Auxiliary variables may be used to explore patterns related to **dynamic valgus**.

---

## 7. Sprint summary

### Sprint 1 (27.10 – 10.11)

* Set up the development environment (VS Code, Python, Jupyter, libraries).
* Created the GitLab repository and the initial backlog.
* Paired the Movesense sensor and updated the firmware.
* Performed the **first pilot measurement** of squats and generated IMU6 `.csv` data.
* Tested initial analysis notebooks and basic plots.
* Started:

  * **Taustaselvitys (Section 2)** – background and scientific justification.
  * **Prototyypin suunniteltu käyttö (Section 3)** – intended use of the device.

### Sprint 2 (11.11 – 25.11)

* Consolidated the **physical prototype** (brace and sensor fixation improvements).
* Recorded additional measurements following the squat protocol.
* Implemented:

  * Noise and drift removal via filtering.
  * Calculation of leg angles and basic movement parameters.
* Improved visualisations:

  * Time series of acceleration, angular velocity and angles.
  * Visual marking of each squat repetition.
* Advanced the report:

  * Sections on data processing, analysis and preliminary results.
  * Updated this `README` and supporting material for Sprint 3.

### Sprint 3 (planned)

* Finalise the squat detection algorithm and movement parameters.
* Design the **Figma UI prototype** (web or mobile).
* Run integrated tests (sensor + analysis + UI).
* Prepare the final report and course presentation.

---

## 8. Best practices & contribution guidelines

1. **Branches and commits**

   * Use feature branches:
     `feature/<name>`, `fix/<name>`, etc.
   * Make small, descriptive commits (in English or Finnish).

2. **Notebook structure**

   * Keep notebooks clean and structured:

     * Sections such as `Imports`, `Load data`, `Preprocessing`, `Analysis`, `Plots`.
   * Avoid hard-coded absolute paths; prefer relative paths under `data/`.

3. **Data handling**

   * Do not upload any data that could identify real persons.
   * Keep file sizes reasonable.

4. **Documentation**

   * Update this `README.md` when architecture or workflow changes.
   * Keep code comments and docstrings **in English** (group agreement).

---

## 9. Team

**Group 5 – Metropolia UAS**

* Noel Marenco
* Yamama Al-
* Ali Al-
* Muhamad 

Course staff:

* Juha Havukumpu
* Mikael Soini
* Saana Vallius
* Sakari Lukkarinen
* Tom Thiel

---

## 10. License & usage

This repository is used exclusively within the course
**TX00EY09-3003 – Mittaustiedon käsittely ja visualisointi**
at Metropolia University of Applied Sciences.

All code, data and documents are **not intended for clinical or commercial use**.
Any reuse outside the course context must be agreed with the project team and course teachers.
