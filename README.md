# Audio Noise Reduction System

## Table of Contents

- [Getting Started](#getting-started)
- [Setup and Run](#setup-and-run)
  - [Git Workflow](#git-workflow)
  - [Run](#run)
- [Project Rules](#project-rules)
- [Project Tree](#project-tree)
- [File & Directory Purposes](#file--directory-purposes)
- [Team Organization](#team-organization)

## Getting Started

> [!CAUTION]
> 1. Read [`README.md`](./README.md)
> 2. Read your part from [`docs/project_specifications.md`](./docs/project_specifications.md) and [`README.md`](./README.md#team-organization)
> 3. Use Git workflow in [`README.md`](./README.md#git-workflow) to install (clone) the project
> 4. Use Run instructions in [`README.md`](./README.md#run) to run the project
> 5. Use Git workflow in [`README.md`](./README.md#git-workflow) to make changes and open a Pull Request (PR).
> 6. Follow project rules listed in [`README.md`](./README.md#project-rules) to avoid breaking the project for other teammates.

---

## Setup and Run

### Git Workflow

Never commit or push directly to `main`. Always work on a separate branch and open a Pull Request (PR).

#### Step-by-Step Guide

0. **First-Time Setup (One-Time Only)**
   Only do this the very first time you set up the project on your PC:
   - **Clone the repository:**
     ```bash
     git clone https://github.com/Abdullah2232006/audio-noise-reduction-system-dsp-project.git
     cd audio-noise-reduction-system-dsp-project
     ```
   - **Set your Git identity** (if you have never used Git on this computer before):
     ```bash
     git config --global user.name "Your Name"
     git config --global user.email "your-github-email@example.com"
     ```

1. **Sync with `main` (Pull latest changes)**
   ```bash
   git checkout main
   git pull origin main
   ```

2. **Create a New Branch**
   Use a short, descriptive branch name (e.g., `feat/iir-filter`, `fix/snr-delay`, `docs/update-readme`):
   ```bash
   git checkout -b feat/your-feature-name
   ```

3. **Make Your Changes & Test**
   - Edit only the files needed for your task.
   - Run and test your changes locally to verify nothing is broken.

4. **Check & Stage Your Changes**
   Review modified files, then stage them:
   ```bash
   git status
   git add <file1> <file2>
   # Or stage all tracked/new non-ignored files:
   git add .
   ```

5. **Commit Your Changes**
   Write a short, clear imperative commit message:
   ```bash
   git commit -m "Add IIR bandpass filter"
   ```

6. **Push Your Branch**
   ```bash
   git push -u origin feat/your-feature-name
   ```
   *(For later commits on the same branch, `git push` is enough.)*

7. **Open a Pull Request (PR) After Testing**
   - Make sure your changes are tested locally first (**test locally → open PR → 1 approval → merge**).
   - Go to the repository on GitHub and open a Pull Request from your branch into `main` (never merge directly without a PR).
   - Summarize what you changed

### Run

1. **Create a virtual environment (`.venv`):**
   > `.venv/` is in `.gitignore` (not stored in Git), so every teammate must run this **once** locally **after cloning**, otherwise `Activate.ps1` will not be found.
   ```bash
   python -m venv .venv
   ```

2. **Activate the virtual environment:**
   - **Windows (CMD):**
     ```cmd
     .venv\Scripts\activate.bat
     ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the project:**
   ```bash
   python main.py
   ```

---

## Project Rules

1. Put all configuration and settings variables (sample rate, cutoff frequencies, filter order/taps, input source, file paths, etc.) in [`config.py`](./config.py) **only**.
   - Do **not** hardcode settings/configuration variables in `main.py`, `src/*.py`, or any other file.
   - Not all variables, only configuration/settings variables eg: sample_rate, cutoff_freq_low, cutoff_freq_high
   - Other variables are in their own modules
2. **Keep Generated Files Out of Git:**
   - Do not commit generated `outputs/`, `__pycache__/`, virtual environments, or temporary audio files. Make sure [`.gitignore`](./.gitignore) is respected.
3. - [`config.py`](./config.py) and [`main.py`](./main.py) are the only two code files multiple teammates may edit, so always pull the latest changes from `main` before opening a PR to avoid merge conflicts.
4. **Write Helpful Comments for Your Teammates:**
   - Add clear comments explaining your code, any basic DSP or Python concepts teammates might need to understand it, and links to useful resources or documentation they may benefit from.
5. **Keep `requirements.txt` Updated:**
   - Add any third-party Python dependencies you use in your code to [`requirements.txt`](./requirements.txt) so every teammate can install them with `pip install -r requirements.txt`.
   - **Warning:** Ignoring this will break the whole project for other teammates (causing `ModuleNotFoundError` when they run the code).
6. **Share Your Study Notes (`notes/`):**
   - Please consider adding any helpful study notes you take while working on the project to the [`notes/`](./notes/) directory, split into files by topic (e.g., `python_notes.md`, `DSP_notes.md`, `general_notes.md`).
   - Feel free to upload images of handwritten notes, PDFs, diagrams, or anything else that might help your teammates—thank you for sharing!

---

## Project Tree

A list of all files in the project

```text
audio-noise-reduction-system-dsp-project/
├── .gitignore                        # Files/folders Git should ignore (e.g., .venv/, outputs/)
├── README.md                         # Project overview, setup guide, and structure
├── config.py                         # All configuration and settings variables
├── main.py                           # Application entry point running the DSP pipeline
├── requirements.txt                  # Third-party Python dependencies (pip install -r)
├── docs/                             # Documentation and architecture diagrams
│   ├── DSP Project Architecture.png  # Visual diagram of the DSP pipeline
│   └── project_specifications.md     # Detailed specs, libraries, and team tasks
├── input_audio/                      # Local input audio files (.wav, .mp3) for testing
├── notes/                            # Shared team study notes (by topic), images, and PDFs
│   ├── DSP_notes.md                  # Digital Signal Processing concepts and study notes
│   ├── general_notes.md              # General project, Git, and workflow notes
│   └── python_notes.md               # Python programming concepts and examples
├── outputs/                          # Generated audio, plots (.png), and report.pdf
└── src/                              # Core DSP source modules
    ├── __init__.py                   # Marks src/ as an importable Python package
    ├── filters.py                    # Noise addition, IIR/FIR filters, and SNR
    ├── inputs.py                     # Audio loading, mic/ESP32 input, preprocessing
    ├── output.py                     # Saving .wav outputs, playback, and PDF report
    └── analysis.py                   # Audio and filter analysis .png plots
```

---

## File & Directory Purposes

Explanation of all files and directories in the project

### Root Files
- **`config.py`** — Holds all configuration and settings variables for the entire project (input source, sample rate, filter cutoffs, filter order/taps, noise settings, output options, etc.).
- **`main.py`** — Main entry point that runs the end-to-end DSP pipeline by coordinating inputs, filtering, plotting, audio output/playback, and PDF report generation.
- **`CONTRIBUTION.md`** — Contains the contribution guidelines, workflow rules, and standards to follow before making changes to the project.
- **`README.md`** — Project overview, mandatory rules, directory tree, and explanations of each file.
- **`.gitignore`** — Lists untracked files and folders (e.g., cache files, virtual environments, temporary/generated artifacts) that Git should ignore.
- **`requirements.txt`** — Lists all third-party Python libraries (dependencies) required to run the project, installed via `pip install -r requirements.txt`.

### `docs/`
- **`docs/DSP Project Architecture.png`** — Visual architecture diagram illustrating the step-by-step DSP pipeline.
- **`docs/project_specifications.md`** — Detailed project guide covering system description, block-by-block technical specifications, recommended libraries, and team task breakdown.

### `input_audio/`
- **`input_audio/`** — Directory for storing local input audio files (such as `.wav`, `.mp3`) used for testing and processing.

### `notes/`
- **`notes/`** — Shared directory for team study notes organized by topic, plus any helpful images of handwritten notes, PDFs, or reference materials.
  - **`notes/DSP_notes.md`** — Study notes and explanations for Digital Signal Processing concepts used in the project.
  - **`notes/general_notes.md`** — General notes on project setup, Git workflow, tools, and miscellaneous tips.
  - **`notes/python_notes.md`** — Python concepts, syntax notes, and code examples relevant to the project.

### `outputs/`
- **`outputs/`** — Directory that stores generated `.wav`, `.mp3`, or other audio files, `.png` plots, and `report.pdf`.

### `src/`
- **`src/__init__.py`** — Marks `src/` as a Python package so its submodules can be imported cleanly.
- **`src/inputs.py`** — Handles audio input acquisition (`.wav`, `.mp3`, laptop mic, ESP32), preprocessing (mono, `float32` normalization, resampling), and Gaussian noise addition.
- **`src/filters.py`** — Implements IIR and FIR band-pass filtering, extracts poles & zeros, and saves Pole-Zero and Frequency & Phase Response plots.
- **`src/analysis.py`** — Computes SNR and MSE metrics and generates/saves signal analysis plots (waveforms, FFT, DTFT, spectrograms, convolution).
- **`src/output.py`** — Manages timestamped output directories, saves input and filtered `.wav` files, handles audio playback, and compiles the final `report.pdf`.

---

## Team Organization

### Menna — Inputs, Preprocessing & Add Noise (`src/inputs.py`)
* **Responsibilities:**
  * Load local input files
  * Make sure that the system in compatible with `.wav` and `.mp3`; to be able to implement the system using software only or software and hardware
  * **Preprocessing:** Convert stereo to mono, normalize to `float32` in `[-1.0, 1.0]`, and match sample rate if needed.
  * **Add Noise:** Add Gaussian noise

---

### Yara — IIR, FIR & Filter Plots (`src/filters.py`)
* **Responsibilities:**
  * Implement **IIR Band-Pass** and **FIR Band-Pass**.
  * Extract poles & zeros.
  * **Plot & save filter graphs** into `outputs/graphs/`:
    * **Pole-Zero Plot** (on the unit circle for both IIR and FIR).
    * **Frequency & Phase Response** (`scipy.signal.freqz` for both IIR and FIR).

---

### Abdelrahman — Metrics & Signal Analysis Plots (`src/analysis.py`)
* **Responsibilities:**
  * **Metrics:** Compute **SNR (dB)** and **MSE** for both IIR and FIR.
  * **Plot & save signal graphs** into `outputs/graphs/`:
    * **Time-Domain Waveforms** (original, noisy, IIR, FIR).
    * **FFT Spectrum**
    * **DTFT Comparison**
    * **Spectrograms**
    * **Convolution Plot**

---

### Abdullah — Output Audio, Playback, Config & PDF Report (`config.py`, `main.py`, `src/output.py`)
* **Responsibilities:**
  * Maintain `config.py` (all settings) and `main.py` (connects Menna $\rightarrow$ Yara $\rightarrow$ Abdelrahman $\rightarrow$ Abdullah).
  * Create the **date-and-time output folder** (`outputs/YYYY-MM-DD_HH-MM-SS/audio/` & `graphs/`).
  * Save `.wav` files (`input_noisy`, `iir_filtered`, `fir_filtered`) with date-and-time names.
  * Generate **`report_<timestamp>.pdf`** containing run settings, SNR & MSE comparison table, and all `.png` images from Persons 2 & 3.
  * Play back input and filtered output audio.
  * Make sure the system runs end-to-end without errors, and that all outputs are saved correctly.
  * Ensure that the system is compatible with both software-only and software+hardware (ESP32) inputs.