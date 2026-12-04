# Audio Noise Reduction System

> [!IMPORTANT]
> **Getting Started**
> 1. Read [`README.md`](./README.md)
> 2. Read [`CONTRIBUTION.md`](./CONTRIBUTION.md)
> 3. Read your part from [`docs/project_specifications.md`](./docs/project_specifications.md)
> 4. Use Git workflow in [`CONTRIBUTION.md`](./CONTRIBUTION.md) to clone project
> 5. Use SetUp & Run instructions in [`README.md`](./README.md) to run the project
> 6. Use Git workflow in [`CONTRIBUTION.md`](./CONTRIBUTION.md) to make changes and open a Pull Request (PR).

---

## Overview

A Python-based Digital Signal Processing (DSP) system that removes noise from audio signals using **IIR** and **FIR** band-pass filters, compares their performance via SNR and visual plots, plays back the audio, and generates a final PDF report.

---

## Setup & Run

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
   - **macOS / Linux:**
     ```bash
     source .venv/bin/activate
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

## Project Tree

```text
audio-noise-reduction-system-dsp-project/
├── .gitignore
├── CONTRIBUTION.md
├── README.md
├── config.py
├── main.py
├── requirements.txt
├── docs/
│   ├── DSP Project Architecture.png
│   └── project_specifications.md
├── input_audio/
├── outputs/
└── src/
    ├── __init__.py
    ├── filters.py
    ├── inputs.py
    ├── output.py
    └── plotting.py
```

---

## File & Directory Purposes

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

### `outputs/`
- **`outputs/`** — Directory that stores generated `.wav`, `.mp3`, or other audio files, `.png` plots, and `report.pdf`.

### `src/`
- **`src/__init__.py`** — Marks `src/` as a Python package so its submodules can be imported cleanly.
- **`src/inputs.py`** — Handles audio input acquisition.
- **`src/filters.py`** — Implements noise addition, IIR and FIR band-pass filtering, and Signal-to-Noise Ratio (SNR) / filter response calculations.
- **`src/plotting.py`** — Generates and saves audio comparison plots (time-domain waveforms, FFT spectrum, spectrograms) and filter analysis plots (frequency/phase response, pole-zero plots) as `.png` images.
- **`src/output.py`** — Manages timestamped output directories, saves input and filtered `.wav` files, handles audio playback, and compiles the final `report.pdf`.
