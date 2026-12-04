## Table of Contents

- [Getting Started](#getting-started)
- [Overview](#overview)
- [Setup & Run](#setup--run)
  - [Git Workflow](#git-workflow)
- [Project Rules](#project-rules)
- [Project Tree](#project-tree)
- [File & Directory Purposes](#file--directory-purposes)

# Getting Started

**Audio Noise Reduction System**

<p style="color: red;"><strong>Important:</strong> Read the contribution guidelines before making changes. Never commit or push directly to <code>main</code>; use a separate branch and open a pull request.</p>

1. Read [`CONTRIBUTION.md`](./CONTRIBUTION.md) and follow the project rules below.
2. Read your assigned section in [`docs/project_specifications.md`](./docs/project_specifications.md).
3. Clone the repository and create a feature branch using the [Git workflow](#git-workflow).
4. Follow [Setup & Run](#setup--run) to install dependencies and run the project.
5. Test your changes, push your branch, and open a pull request.

## Overview

A Python-based Digital Signal Processing (DSP) system that removes noise from audio signals using **IIR** and **FIR** band-pass filters, compares their performance via SNR and visual plots, plays back the audio, and generates a final PDF report.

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

### Git Workflow

Never commit or push directly to `main`. Always work on a separate branch and open a pull request.

1. **First-time setup:** Clone the repository and enter its directory:
   ```bash
   git clone https://github.com/Abdullah2232006/audio-noise-reduction-system-dsp-project.git
   cd audio-noise-reduction-system-dsp-project
   ```
   If Git has not been configured on this computer, set your identity:
   ```bash
   git config --global user.name "Your Name"
   git config --global user.email "your-github-email@example.com"
   ```

2. **Sync with `main` and create a branch:**
   ```bash
   git checkout main
   git pull origin main
   git checkout -b feat/your-feature-name
   ```
   Use a short, descriptive branch name, such as `feat/iir-filter`, `fix/snr-delay`, or `docs/update-readme`.

3. **Make and test your changes.** Edit only the files needed for your task and verify your changes locally.

4. **Review and stage your changes:**
   ```bash
   git status
   git add <file1> <file2>
   ```
   Or use `git add .` to stage all non-ignored changes.

5. **Commit with a short, clear message:**
   ```bash
   git commit -m "Add IIR bandpass filter"
   ```

6. **Push your branch:**
   ```bash
   git push -u origin feat/your-feature-name
   ```
   For later commits on the same branch, `git push` is enough.

7. **Open a pull request into `main` after testing.** Summarize your changes and follow the project review process; do not merge directly without a pull request.

If `main` receives updates while you work, sync and merge them into your feature branch:
```bash
git checkout main
git pull origin main
git checkout feat/your-feature-name
git merge main
```

## Project Rules

1. Put all configuration and settings variables (such as sample rate, cutoff frequencies, filter order/taps, input source, and file paths) in [`config.py`](./config.py) only. Do not hardcode these settings in `main.py`, `src/*.py`, or other files. Ordinary variables belong in their relevant modules.
2. Keep generated files out of Git. Do not commit generated `outputs/`, `__pycache__/`, virtual environments, or temporary audio files; respect [`.gitignore`](./.gitignore).
3. `config.py` and `main.py` are the only code files multiple teammates may edit. Pull the latest changes from `main` before opening a PR to reduce merge conflicts.
4. Add helpful comments explaining code, relevant DSP or Python concepts, and useful resources for teammates.
5. Keep [`requirements.txt`](./requirements.txt) updated with every third-party Python dependency used by your code so teammates can install it with `pip install -r requirements.txt`.

## Project Tree

```text
audio-noise-reduction-system-dsp-project/
├── .gitignore                         # Excludes local and generated files from Git
├── CONTRIBUTION.md                    # Contribution rules and Git workflow
├── README.md                           # Project guide, setup, rules, and file descriptions
├── config.py                           # Project configuration and settings
├── main.py                             # Runs the end-to-end DSP pipeline
├── requirements.txt                    # Python dependencies
├── docs/
│   ├── DSP Project Architecture.png    # Visual diagram of the DSP pipeline
│   └── project_specifications.md      # Technical specifications and team task breakdown
├── input_audio/                        # Local audio files to process
├── outputs/                            # Generated audio, plots, and PDF reports
└── src/
    ├── __init__.py                     # Marks src as a Python package
    ├── filters.py                      # Noise, filtering, SNR, and response calculations
    ├── inputs.py                       # Audio input acquisition
    ├── output.py                       # Audio output, playback, and PDF report generation
    └── plotting.py                     # Audio and filter analysis plots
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
