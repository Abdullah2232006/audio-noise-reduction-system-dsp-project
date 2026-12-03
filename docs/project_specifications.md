# Audio Noise Reduction System — Project Guide & Specifications

## 1. Project Description
This project is a Python-based Digital Signal Processing (DSP) system that removes noise from audio signals. 
It takes an audio input (from a `.wav` file, a laptop microphone, or an ESP32 microphone), cleans it using two different digital filters (**IIR** and **FIR**), compares their results using graphs and SNR, plays back the input and output audio, and creates a final PDF report.

The system runs from a simple configuration file (no GUI and no CLI commands). All results are saved automatically to folders.

---

## 2. Architecture Explanation

![[Architecture Diagram](./DSP%20Project%20Architecture.png)]

The system works in a step-by-step pipeline:
1. **Input & Preparation:** The audio is loaded or recorded, converted into a standard format, and (optionally) mixed with test noise.
2. **Parallel Filtering:** The noisy audio is sent to two filters at the same time—**IIR** and **FIR**—so we can compare them fairly.
3. **Evaluation & Output:** Both filtered outputs are compared against the input to calculate SNR, generate graphs, save audio files, and play the sound.
4. **Final Report:** All graphs and comparison results are combined into one PDF report.

---

## 3. Block-by-Block Specifications & Recommended Technologies

### 3.1. Audio / `.wav` File (Input Block)
* **What needs to be done:**
  * Support loading local audio files (`.wav` and other common audio formats).
  * Support recording live audio from a laptop microphone.
  * Support receiving audio from an ESP32 with a microphone (as an optional hardware input).
  * Return all inputs in the same format (audio data + sample rate) so the rest of the system works the same way for every input type.
* **Recommended Technologies:**
  * `soundfile` / `scipy.io.wavfile` (for `.wav` and audio files)
  * `sounddevice` (for laptop microphone recording)
  * `pyserial` or `socket` (for ESP32 USB Serial or Wi-Fi audio streaming) + ESP32 I2S microphone (e.g., INMP441)

---

### 3.2. Preprocessing
* **What needs to be done:**
  * Convert stereo audio (2 channels) into mono (1 channel).
  * Convert audio numbers into floating-point format and normalize values between `-1.0` and `1.0` to prevent sound clipping.
  * Make sure the sample rate matches what the filters expect (resample if needed).
* **Recommended Technologies:**
  * `numpy` (array conversion, mono averaging, normalization)
  * `scipy.signal` (resampling if needed)

---

### 3.3. Add Noise
* **What needs to be done:**
  * When testing with a clean `.wav` file, add random synthetic noise so we can test how well the filters clean it.
  * Allow turning this step **off** when using a laptop mic or ESP32 mic, because live recordings already have real room noise.
* **Recommended Technologies:**
  * `numpy` (random noise generation)

---

### 3.4. IIR Filter
- **What needs to be done:**
    - Build a reusable **IIR band-pass filter** (Butterworth) that keeps the speech frequency band and removes both low-frequency rumble/hum and high-frequency noise.
    - Allow changing the low/high cutoff frequencies and filter order from the config settings.
    - Check that both cutoff frequencies are valid for the input's sample rate.
    - Return both the filtered audio **and** the filter coefficients `(b, a)` for plotting.
- **Recommended Technologies:**
    - `scipy.signal` (Butterworth band-pass design and filtering)

---

### 3.5. FIR Filter
* **What needs to be done:**
    - Build a reusable **FIR band-pass filter** that keeps the speech frequency band and removes both low-frequency rumble/hum and high-frequency noise.
    - Allow changing the low/high cutoff frequencies and number of taps from the config settings.
    - Account for the filter's small time shift (delay) when comparing results.
    - Return both the filtered audio **and** the filter coefficients `(b, a)` for plotting.
- **Recommended Technologies:**
    - `scipy.signal` (FIR window band-pass design and filtering)

---

### 3.6. Plotting / SNR Calculation / Output Audio
* **What needs to be done:**
    - **SNR Calculation:** Measure and compare the Signal-to-Noise Ratio (SNR) of both the IIR and FIR outputs.
    - **Audio Plotting:** Create and save comparison graphs (time-domain waveforms, frequency spectrum, and spectrograms) as image files without blocking the program.
    - **Filter Plotting:** Use the IIR and FIR filter coefficients to plot and save the **Frequency & Phase Response** and **Pole-Zero Plot** (on the unit circle).
    - **Output Audio:** Save the noisy input audio, IIR output audio, and FIR output audio as `.wav` files.
    - **Audio Playback:** Play the input audio and the filtered output audios so the user can hear the difference.
    - **Folder & Naming Rule:** Save all generated audio files and graphs inside a dedicated output folder. Every generated folder and file name must include the **date and time** (for example: `outputs/2026-12-03_23-22-00/`), so multiple runs never overwrite or clash with each other.
- **Recommended Technologies:**
    - `numpy` (SNR calculation, FFT, and polynomial roots)
    - `scipy.signal` (frequency/phase response and pole-zero extraction)
    - `matplotlib` (saving all audio and filter `.png` images)
    - `soundfile` (saving `.wav` files)
    - `sounddevice` (playing input and output audio)
    - Python `datetime` & `os` / `pathlib` (creating date-and-time folders and filenames)

---

### 3.7. Generate Final PDF Report
- **What needs to be done:**
    - Automatically create a clean PDF report at the end of each run, saved inside the same date-and-time output folder.
    - Include the run settings (input type, sample rate, low/high cutoff frequencies), an IIR vs. FIR comparison table (SNR and filter settings), and all saved audio and filter plot images (**waveforms, FFT, spectrograms, frequency/phase response, and pole-zero plots**).
- **Recommended Technologies:**
    - `fpdf2` (recommended for clean text, tables, and images) or `matplotlib` PDF backend

---
## 4. Team Organization
- **Task 1 — Inputs + Preprocessing**

    - Load `.wav`/audio files, record from laptop mic, and (if time allows) receive audio from ESP32.
    - Convert stereo to mono, normalize to `float32` (`[-1.0, 1.0]`), and match sample rates.
- **Task 2 — Noise + IIR & FIR Filters + SNR**
    
    - Add optional synthetic noise (for clean `.wav` tests).
    - Build the **IIR Band-Pass** and **FIR Band-Pass** filters and return `(filtered_audio, b, a)`.
    - Compute **SNR** (accounting for FIR delay) and extract the filter response / poles & zeros so Person 3 can plot them easily.
- **Task 3 — Plotting (Audio + Filter Graphs)**
    
    - Plot and save the **audio graphs**: waveforms, FFT spectrum, and spectrograms.
    - Plot and save the **filter graphs**: Frequency & Phase Response and Pole-Zero Plot.
    - Save all `.png` images cleanly without blocking the script.
- **Task 4 — Output Audio, Playback, Config & Final PDF Report**
    
    - Manage `config.py` settings, `main.py` flow, and create the **date-and-time output folder** (`outputs/YYYY-MM-DD_HH-MM-SS/`).
    - Save the input, IIR, and FIR `.wav` files, and **play back** the input and output audio.
    - Generate the final **`report.pdf`** combining the settings, SNR table, and all saved `.png` graphs.