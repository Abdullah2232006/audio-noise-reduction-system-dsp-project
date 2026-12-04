# Audio Noise Reduction System

> [!IMPORTANT]
> **Project Rules**
> - Always read [`CONTRIBUTION.md`](./CONTRIBUTION.md) before contributing to the project.
> - Put configuration/settings variables in `config.py` **only**, not in any other file.

---

## Overview

A Python-based Digital Signal Processing (DSP) system that removes noise from audio signals using **IIR** and **FIR** band-pass filters, compares their performance via SNR and visual plots, plays back the audio, and generates a final PDF report.

---

## Project Tree

```text
audio-noise-reduction-system-dsp-project/
├── .gitignore
├── CONTRIBUTION.md
├── README.md
├── config.py
├── main.py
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
