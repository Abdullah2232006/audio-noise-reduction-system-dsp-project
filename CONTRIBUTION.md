# Contribution Guidelines

## Core Rules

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
   

---

## Git Workflow

Never commit or push directly to `main`. Always work on a separate branch and open a Pull Request (PR).

### Step-by-Step Guide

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

### Branch & Commit Quick Tips
- **Branch prefixes:** `feat/` (new feature), `fix/` (bug fix), `docs/` (documentation), `refactor/` (code cleanup).
- **Keep commits focused:** One logical change per commit makes reviewing and debugging much easier.
- **If `main` branch has new updates while you work:**

  ```bash
  git checkout main
  git pull origin main
  git checkout feat/your-feature-name
  git merge main
  ```
