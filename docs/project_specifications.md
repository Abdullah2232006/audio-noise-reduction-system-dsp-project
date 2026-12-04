# Audio Noise Reduction System — Project Guide & Specifications

## 1. Project Description
This project is a Python-based Digital Signal Processing (DSP) system that removes noise from audio signals. 
It takes an audio input (from a `.wav` file, a laptop microphone, or an ESP32 microphone), cleans it using two different digital filters (**IIR** and **FIR**), compares their results using graphs and SNR, plays back the input and output audio, and creates a final PDF report.

The system runs from a simple configuration file (no GUI and no CLI commands). All results are saved automatically to folders.

---

## 2. Architecture

![[Architecture Diagram](./DSP%20Project%20Architecture.png)]

### Data Flow
`main.py` reads settings from `config.py` and passes data step-by-step between modules:
1. **`inputs.py`** loads/records audio, preprocesses it to mono `float32`, adds noise, and returns `(clean_audio, noisy_audio, sample_rate)`.
2. **`filters.py`** runs IIR and FIR band-pass filters in parallel on `noisy_audio`, saves filter plots, and returns the filtered signals and `(b, a)` coefficients.
3. **Signal Analysis** calculates SNR & MSE and saves the waveform, FFT, DTFT, spectrogram, and convolution plots.
4. **`output.py`** saves the `.wav` files, creates `report_<timestamp>.pdf` in the date-and-time output folder, and plays back the input and output audio.

---

## 3. Block-by-Block Specifications & Recommended Technologies

### 3.1. Audio / `.wav` File (Input Block) — *Menna (`src/inputs.py`)*
* **What needs to be done:**
  * Load local input audio files and ensure full compatibility with both `.wav` and `.mp3` formats.
  * Support both **software-only** inputs (local files, laptop microphone) and **software + hardware** inputs (ESP32 microphone).
  * Return all inputs in the same unified format (`audio_data`, `sample_rate`) so the rest of the pipeline works identically for every input type.

---

### 3.2. Preprocessing — *Menna (`src/inputs.py`)*
* **What needs to be done:**
  * Convert stereo audio (2 channels) into mono (1 channel).
  * Convert audio samples into `float32` format and normalize values to `[-1.0, 1.0]` to prevent clipping.
  * Match/resample the sample rate if needed so it fits the filter configuration.

---

### 3.3. Add Noise — *Menna (`src/inputs.py`)*
* **What needs to be done:**
  * Add **Gaussian noise** to clean input audio for testing and evaluating filter performance.

---

### 3.4. Band-Pass Filter - IIR — *Yara (`src/filters.py`)*
* **What needs to be done:**
  * Implement a reusable **IIR Band-Pass filter** (Butterworth) using cutoff frequencies and order from `config.py`, validating cutoffs against the sample rate.
  * Extract poles & zeros from the filter coefficients `(b, a)`.
  * Plot and save IIR filter graphs into `outputs/graphs/`:
    * **Pole-Zero Plot** (on the unit circle)
    * **Frequency & Phase Response** (`scipy.signal.freqz`)

---

### 3.5. Band-Pass Filter - FIR — *Yara (`src/filters.py`)*
* **What needs to be done:**
  * Implement a reusable **FIR Band-Pass filter** using cutoff frequencies and number of taps from `config.py`, accounting for group delay when comparing results.
  * Extract poles & zeros from the filter coefficients `(b, a)`.
  * Plot and save FIR filter graphs into `outputs/graphs/`:
    * **Pole-Zero Plot** (on the unit circle)
    * **Frequency & Phase Response** (`scipy.signal.freqz`)

---

### 3.6. Plotting / SNR Calculation / Output Audio — *Abdelrahman & Abdullah*
* **What needs to be done:**
  * **Metrics (*Abdelrahman*):** Compute **SNR (dB)** and **MSE** for both IIR and FIR outputs.
  * **Signal Analysis Plots (*Abdelrahman*):** Plot and save non-blocking `.png` graphs into `outputs/graphs/`:
    * **Time-Domain Waveforms** (original, noisy, IIR, FIR)
    * **FFT Spectrum**
    * **DTFT Comparison**
    * **Spectrograms**
    * **Convolution Plot**
  * **Output Audio & Folders (*Abdullah*, `src/output.py`):**
    * Create a dedicated date-and-time output folder (`outputs/YYYY-MM-DD_HH-MM-SS/audio/` and `graphs/`) so multiple runs never overwrite each other.
    * Save `input_noisy`, `iir_filtered`, and `fir_filtered` as `.wav` files with date-and-time names.
    * Play back the input and filtered output audio sequentially so the user can hear the difference.

---

### 3.7. Generate Final PDF Report — *Abdullah (`src/output.py`)*
* **What needs to be done:**
  * Automatically generate **`report_<timestamp>.pdf`** at the end of each run inside the same date-and-time output folder.
  * Include run settings from `config.py` (input type, sample rate, cutoff frequencies, order/taps), an **IIR vs. FIR comparison table** (SNR and MSE), and all saved `.png` images from **Yara** (Pole-Zero, Frequency & Phase Response) and **Abdelrahman** (Waveforms, FFT, DTFT, Spectrograms, Convolution).
