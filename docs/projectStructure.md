# Project Structure & Module Overviews

## `src/inputs.py` — Input Acquisition, Preprocessing & Noise (Menna)

[`src/inputs.py`](../src/inputs.py) is the input stage of the pipeline. It reads settings from `config.py`, acquires raw audio from a local file, microphone, or ESP32 stub, standardizes it into a 1D `float32` mono signal at `target_sr`, and optionally adds Gaussian noise at a configured SNR.

### Block Diagram

![src/inputs.py Block Diagram](../media/inputs_block_diagram.png)

### Module Structure & Stages

1. **Config Helper (`_cfg`, `_FALLBACKS`):**
   - Reads settings from `config.py` with safe fallback defaults if a setting is missing.
2. **Audio Sources:**
   - `load_audio_file(file_path)`: Loads `.wav` or `.mp3` via `soundfile` as `float32`.
   - `record_from_microphone(duration_sec, sample_rate, device)`: Records 1-channel (`mono`) audio via `sounddevice` and returns `(recording[:, 0], sample_rate)`.
   - `get_esp32_audio(...)`: Placeholder stub raising `NotImplementedError` for future Wi-Fi/Serial ESP32 streaming.
3. **Preprocessing (`preprocess_audio`):**
   - Converts integer PCM to `float32` in `[-1.0, 1.0]`, averages stereo channels to 1D mono, resamples from `original_sr` to `target_sr` using `scipy.signal.resample_poly`, and peak-normalizes to `[-1.0, 1.0]`.
4. **Noise Injection (`add_gaussian_noise`):**
   - Computes signal power and adds zero-mean white Gaussian noise scaled to achieve `NOISE_SNR_DB` (reproducible via `NOISE_SEED`).
5. **Main Entry Point (`acquire_and_prepare_audio`):**
   - Orchestrates source selection $\rightarrow$ preprocessing $\rightarrow$ optional noise addition (scaling `clean` and `noisy` together if `peak > 1.0` to avoid clipping while preserving SNR), and returns `(clean_audio, noisy_audio, sample_rate)`.

---

## `src/filters.py` — IIR & FIR Band-Pass Filtering & Plots (Yara)

[`src/filters.py`](../src/filters.py) is the filtering stage of the pipeline. It validates the noisy 1D mono audio and band-pass parameters, applies both an **IIR Butterworth** filter and a **linear-phase FIR** filter, and optionally saves Pole-Zero and Frequency/Phase Response (`freqz`) plots.

### Block Diagram

![src/filters.py Block Diagram](../media/filters_block_diagram.png)

### Module Structure & Stages

1. **Config & Validation (`_cfg`, `validate_bandpass_params`, `_check_audio_1d`):**
   - Reads filter settings from `config.py` (with `_FALLBACKS`), ensures `0 < low_hz < high_hz < sample_rate / 2`, and verifies the input audio is a 1D `float32` array.
2. **IIR Butterworth Band-Pass (`design_iir_bandpass`, `_design_iir_sos`, `apply_iir_bandpass`):**
   - Filters using numerically stable Second-Order Sections (`output="sos"` + `sosfilt`) and also returns `(b_iir, a_iir)` for Pole-Zero and `freqz` plotting.
3. **Linear-Phase FIR Band-Pass (`design_fir_bandpass`, `apply_fir_bandpass`):**
   - Forces an odd tap count (Type I linear-phase, integer group delay `(N - 1) / 2`), designs with `firwin(..., pass_zero=False)`, filters with `lfilter`, and optionally compensates the delay when `COMPENSATE_FIR_DELAY = True`.
4. **Filter Analysis Plots (`extract_poles_zeros`, `_multiplicity_labels`, `plot_pole_zero`, `plot_freq_response`):**
   - Restores missing origin poles (`z = 0`) dropped by `tf2zpk` for FIR filters, annotates stacked poles/zeros (`x100`, `x4`), and saves `iir_pole_zero.png`, `iir_freqz.png`, `fir_pole_zero.png`, and `fir_freqz.png`.
5. **Main Entry Point (`run_filters`):**
   - Runs both filters on `noisy_audio`, optionally generates the 4 plots, and returns everything in a single `dict`.

## `src/analysis.py` — Evaluation & Visualization (Abdelrahman)

[`src/analysis.py`](../src/analysis.py) is the evaluation & visualization stage. It takes the clean reference, noisy input, and `run_filters()` outputs, aligns them in time, measures how well each filter removed noise (SNR & MSE), and saves 5 comparison plots.

### Block Diagram

[Project Structure Overview](../docs/media/analysis.py-block-diagram-mermaid.svg)

### Stage-by-Stage Overview

1. **Validate & Unpack (`analyze_audio`):**
   - Checks `sample_rate > 0` and ensures `clean_audio`, `noisy_audio`, `iir_audio`, and `fir_audio` are 1D `float64` arrays.
   - Reads `fir_group_delay_samples` from `filter_results` (unless `fir_delay_compensated=True` was already applied).
2. **Compute Metrics (`calculate_metrics`):**
   - Computes **SNR (dB)** (higher = cleaner) and **MSE** (lower = closer to clean) for **noisy**, **IIR**, and **FIR** against `clean_audio`.
3. **Align Signals (`_align_all`):**
   - Shifts `fir_audio` left by its group delay and trims all 4 signals (`clean`, `noisy`, `iir`, `fir`) to the same length so every plot compares the exact same time window.
4. **Generate 5 Plots:**
   - `signal_waveforms.png`: Time-domain amplitude of all 4 signals.
   - `fft_spectrum.png`: Hann-windowed FFT magnitude (dB) from `0` to `fs / 2`.
   - `spectrograms.png`: 4-panel time-frequency spectrogram.
   - `dtft_comparison.png`: Direct DTFT evaluation across frequency.
   - `fir_convolution.png`: Verifies that `lfilter(b, [1], noisy)` matches `fftconvolve(noisy, b)` (showing convolution = FIR filtering).

---

## `src/output.py` — Output Management, Audio Playback & PDF Report (Abdullah)

[`src/output.py`](../src/output.py) is the final output stage of the pipeline. It creates isolated timestamped run directories, exports clean, noisy, and filtered audio as `.wav` files, plays back the audio sequentially for listening comparison, and compiles a 7-page A4 PDF report (`report_<timestamp>.pdf`) combining run settings, signal/filter statistics, SNR & MSE metrics, and all 9 generated plots.

### Block Diagram

![src/output.py Block Diagram](../media/output_block_diagram.png)

### Module Structure & Stages

1. **Config & Safety Helpers (`_cfg`, `_latin1_safe`, `_audio_1d`, `_format_metric`):**
   - `_cfg(name)`: Reads `OUTPUT_BASE_DIR`, `PLAY_AUDIO`, `GENERATE_REPORT`, and pipeline parameters from `config.py`.
   - `_latin1_safe(text)` & `_format_metric(...)`: Ensures text is Latin-1 compatible for built-in PDF fonts and formats `inf`/`-inf`/`nan` metrics cleanly.
   - `_audio_1d(audio)`: Validates 1D `float32` audio and clips values to `[-1.0, 1.0]` before WAV export or playback.
2. **Timestamped Run Directories (`create_run_directories`):**
   - Creates `outputs/YYYY-MM-DD_HH-MM-SS/audio/` and `outputs/YYYY-MM-DD_HH-MM-SS/graphs/` so consecutive runs never overwrite previous results.
3. **WAV Audio Export (`save_audio_files`):**
   - Uses `soundfile.write()` to save `input_clean_<ts>.wav`, `input_noisy_<ts>.wav`, `iir_filtered_<ts>.wav`, and `fir_filtered_<ts>.wav` inside `audio/`.
4. **Sequential Audio Playback (`play_audio_comparison`):**
   - When `PLAY_AUDIO` is enabled, plays **Noisy Input -> IIR Filtered -> FIR Filtered** sequentially via `sounddevice.play()` and `sd.wait()`, with exception handling if no audio output device is available.
5. **PDF Report Generation (`generate_pdf_report`, `_ReportPDF`, `_compute_signal_stats`, `_draw_table`, `_add_plot_block`, `_build_conclusion`):**
   - Uses `fpdf2` (`_ReportPDF(FPDF)`) to build `report_<timestamp>.pdf` inside the run folder:
     - **Pages 1–2 (Values & Metrics):** Pipeline overview, Input & Filter Configuration table, Signal Statistics (samples, duration, peak amplitude, RMS), Filter Parameters (IIR order/poles/zeros, FIR taps/group delay), IIR vs. FIR Performance Comparison (SNR, SNR Gain, MSE), automated Evaluation Summary, and Saved Audio Outputs list.
     - **Pages 3–4 (Filter Design Plots):** Paired IIR (`iir_pole_zero.png`, `iir_freqz.png`) and FIR (`fir_pole_zero.png`, `fir_freqz.png`) plots with captions.
     - **Pages 5–7 (Signal Analysis Plots):** Full-width `signal_waveforms.png`, `fft_spectrum.png`, `dtft_comparison.png`, optional `fir_convolution.png`, and `spectrograms.png` with captions.


