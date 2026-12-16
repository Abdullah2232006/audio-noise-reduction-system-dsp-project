#####################################################################################################
# Abdullah
# Purpose: Manages timestamped output folders (`outputs/YYYY-MM-DD_HH-MM-SS/`), saves the noisy input
# and IIR/FIR filtered `.wav` audio files, handles audio playback, and generates the final `report.pdf`
# combining run settings, the SNR comparison table, and all saved `.png` plots.
#
# Notes:
# - This module groups all file-saving, audio-playback, and PDF-export functions in one place (no class wrapper needed).
# - It takes the outputs produced by `inputs.py`, `filters.py`, and `analysis.py` and writes them to a unique
#   date-and-time folder so different runs never overwrite each other.
# - Read output directory and playback settings from `config.py`.
#   - Not all variables, only configuration/settings variables eg: sample_rate, cutoff_freq_low, cutoff_freq_high
#   - Other variables are in their own modules
# - Keep `requirements.txt` updated: add any third-party Python dependencies you use here to `requirements.txt`
#   (ignoring this will break the whole project for other teammates with `ModuleNotFoundError`).
#####################################################################################################

from __future__ import annotations

from datetime import datetime
import math
from pathlib import Path
from typing import Any, Dict, Optional, Sequence

from fpdf import FPDF
from PIL import Image
import numpy as np
import sounddevice as sd
import soundfile as sf

import config


def _cfg(name: str) -> Any:
    """Read a required setting from config.py with a clear error if missing."""
    if not hasattr(config, name):
        raise AttributeError(f"output.py: config.py is missing required setting {name!r}.")
    return getattr(config, name)


def _latin1_safe(text: Any) -> str:
    """Convert text to Latin-1 safe characters for built-in FPDF fonts."""
    return str(text).encode("latin-1", errors="replace").decode("latin-1")


def _audio_1d(audio: np.ndarray, name: str = "audio") -> np.ndarray:
    """Return a contiguous 1D float32 array clipped to [-1.0, 1.0]."""
    arr = np.asarray(audio, dtype=np.float32).squeeze()
    if arr.ndim != 1 or arr.size == 0:
        raise ValueError(f"output.py: {name} must be a non-empty 1D array.")
    return np.clip(arr, -1.0, 1.0)


def create_run_directories(
    base_dir: Optional[str | Path] = None,
    timestamp: Optional[str] = None,
) -> Dict[str, Any]:
    """Create a timestamped run directory with `audio/` and `graphs/` subfolders."""
    root = Path(_cfg("OUTPUT_BASE_DIR") if base_dir is None else base_dir)
    ts = timestamp or datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    run_dir = root / ts
    audio_dir = run_dir / "audio"
    graphs_dir = run_dir / "graphs"

    audio_dir.mkdir(parents=True, exist_ok=True)
    graphs_dir.mkdir(parents=True, exist_ok=True)

    return {
        "run_dir": run_dir,
        "audio_dir": audio_dir,
        "graphs_dir": graphs_dir,
        "timestamp": ts,
    }


def save_audio_files(
    audio_dir: str | Path,
    timestamp: str,
    sample_rate: int,
    clean_audio: np.ndarray,
    noisy_audio: np.ndarray,
    iir_audio: np.ndarray,
    fir_audio: np.ndarray,
) -> Dict[str, Path]:
    """Save clean, noisy, IIR-filtered, and FIR-filtered audio as `.wav` files."""
    fs = int(sample_rate)
    if fs <= 0:
        raise ValueError("output.py: sample_rate must be a positive integer in Hz.")

    out_dir = Path(audio_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    tracks = {
        "clean": (f"input_clean_{timestamp}.wav", _audio_1d(clean_audio, "clean_audio")),
        "noisy": (f"input_noisy_{timestamp}.wav", _audio_1d(noisy_audio, "noisy_audio")),
        "iir": (f"iir_filtered_{timestamp}.wav", _audio_1d(iir_audio, "iir_audio")),
        "fir": (f"fir_filtered_{timestamp}.wav", _audio_1d(fir_audio, "fir_audio")),
    }

    saved: Dict[str, Path] = {}
    for key, (filename, data) in tracks.items():
        path = out_dir / filename
        sf.write(str(path), data, fs)
        saved[key] = path
    return saved


def play_audio_comparison(
    sample_rate: int,
    noisy_audio: np.ndarray,
    iir_audio: np.ndarray,
    fir_audio: np.ndarray,
    enabled: Optional[bool] = None,
) -> None:
    """Play noisy, IIR-filtered, and FIR-filtered audio sequentially."""
    should_play = bool(_cfg("PLAY_AUDIO")) if enabled is None else bool(enabled)
    if not should_play:
        return

    fs = int(sample_rate)
    sequence = [
        ("Noisy Input", _audio_1d(noisy_audio, "noisy_audio")),
        ("IIR Filtered", _audio_1d(iir_audio, "iir_audio")),
        ("FIR Filtered", _audio_1d(fir_audio, "fir_audio")),
    ]

    try:
        for label, data in sequence:
            print(f"[Audio Playback] Playing: {label}...")
            sd.play(data, fs)
            sd.wait()
    except Exception as exc:
        print(f"[Audio Playback] Warning: playback skipped ({exc}).")


def _compute_signal_stats(signal_array: np.ndarray, sample_rate: int) -> Dict[str, float]:
    """Compute sample count, duration, peak amplitude, and RMS level."""
    arr = np.asarray(signal_array, dtype=np.float64).squeeze()
    n_samples = int(arr.size)
    duration_s = n_samples / float(sample_rate) if sample_rate > 0 else 0.0
    peak = float(np.max(np.abs(arr))) if n_samples > 0 else 0.0
    rms = float(np.sqrt(np.mean(arr * arr))) if n_samples > 0 else 0.0
    return {
        "samples": float(n_samples),
        "duration_s": duration_s,
        "peak": peak,
        "rms": rms,
    }


def _format_metric(value: float, precision: int = 2, unit: str = "") -> str:
    """Format finite numbers cleanly and handle inf/nan gracefully."""
    if math.isnan(value):
        return "N/A"
    if math.isinf(value):
        return "+inf" if value > 0 else "-inf"
    suffix = f" {unit}" if unit else ""
    return f"{value:.{precision}f}{suffix}"


class _ReportPDF(FPDF):
    """FPDF subclass providing consistent header and footer styling."""

    def __init__(self, run_timestamp: str) -> None:
        super().__init__(orientation="P", unit="mm", format="A4")
        self.run_timestamp = run_timestamp
        self.alias_nb_pages()
        self.set_margins(left=12, top=16, right=12)
        self.set_auto_page_break(auto=True, margin=14)

    def header(self) -> None:
        self.set_y(7)
        self.set_font("Helvetica", "B", 8.5)
        self.set_text_color(80, 90, 105)
        self.cell(0, 5, _latin1_safe("Audio Noise Reduction System - DSP Run Report"), align="L")
        self.cell(0, 5, _latin1_safe(f"Run: {self.run_timestamp}"), align="R", new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(200, 208, 220)
        self.line(12, 13, 198, 13)
        self.set_y(16)

    def footer(self) -> None:
        self.set_y(-11)
        self.set_draw_color(200, 208, 220)
        self.line(12, self.get_y() - 1, 198, self.get_y() - 1)
        self.set_font("Helvetica", "", 8)
        self.set_text_color(110, 118, 130)
        self.cell(0, 5, _latin1_safe(f"Page {self.page_no()} / {{nb}}"), align="C")


def _section_heading(pdf: _ReportPDF, title: str) -> None:
    """Render a styled section heading."""
    pdf.ln(2)
    pdf.set_font("Helvetica", "B", 11.5)
    pdf.set_text_color(24, 56, 104)
    pdf.cell(0, 7, _latin1_safe(title), new_x="LMARGIN", new_y="NEXT")
    pdf.set_draw_color(24, 56, 104)
    pdf.line(12, pdf.get_y(), 198, pdf.get_y())
    pdf.ln(2)


def _draw_table(
    pdf: _ReportPDF,
    headers: Sequence[str],
    rows: Sequence[Sequence[str]],
    col_widths: Sequence[float],
    alignments: Optional[Sequence[str]] = None,
) -> None:
    """Draw a clean bordered table with shaded header and alternating row fill."""
    aligns = alignments or ["L"] * len(headers)
    row_h = 6.2

    pdf.set_font("Helvetica", "B", 8.8)
    pdf.set_fill_color(30, 64, 115)
    pdf.set_text_color(255, 255, 255)
    pdf.set_draw_color(185, 195, 210)
    for header, w, align in zip(headers, col_widths, aligns):
        pdf.cell(w, row_h, _latin1_safe(header), border=1, align=align, fill=True)
    pdf.ln()

    pdf.set_font("Helvetica", "", 8.6)
    pdf.set_text_color(30, 35, 42)
    for idx, row in enumerate(rows):
        if idx % 2 == 1:
            pdf.set_fill_color(244, 247, 252)
        else:
            pdf.set_fill_color(255, 255, 255)
        for cell_val, w, align in zip(row, col_widths, aligns):
            pdf.cell(w, row_h, _latin1_safe(cell_val), border=1, align=align, fill=True)
        pdf.ln()
    pdf.ln(2)


def _add_plot_block(
    pdf: _ReportPDF,
    title: str,
    img_path: Optional[str | Path],
    caption: str,
    max_w: float,
    max_h: float,
) -> None:
    """Place a scaled plot image centered within (max_w, max_h) with a caption."""
    pdf.set_font("Helvetica", "B", 10)
    pdf.set_text_color(30, 40, 55)
    pdf.cell(0, 6, _latin1_safe(title), new_x="LMARGIN", new_y="NEXT")

    if img_path is None or not Path(img_path).is_file():
        pdf.set_font("Helvetica", "I", 8.5)
        pdf.set_text_color(150, 60, 60)
        pdf.cell(0, 6, _latin1_safe(f"[Plot not found: {img_path}]"), new_x="LMARGIN", new_y="NEXT")
        pdf.ln(2)
        return

    path_obj = Path(img_path)
    with Image.open(path_obj) as im:
        pw, ph = im.size
    scale = min(max_w / float(pw), max_h / float(ph))
    draw_w = pw * scale
    draw_h = ph * scale
    x_pos = (210.0 - draw_w) / 2.0

    pdf.image(str(path_obj), x=x_pos, y=pdf.get_y(), w=draw_w, h=draw_h)
    pdf.set_y(pdf.get_y() + draw_h + 1.5)

    pdf.set_font("Helvetica", "I", 8.3)
    pdf.set_text_color(75, 85, 98)
    pdf.multi_cell(0, 4.3, _latin1_safe(caption))
    pdf.ln(3)


def _build_conclusion(metrics: Dict[str, Dict[str, float]]) -> str:
    """Generate a concise comparison takeaway from IIR and FIR metrics."""
    noisy_snr = float(metrics["noisy"]["snr_db"])
    iir_snr = float(metrics["iir"]["snr_db"])
    fir_snr = float(metrics["fir"]["snr_db"])
    iir_mse = float(metrics["iir"]["mse"])
    fir_mse = float(metrics["fir"]["mse"])

    if not (math.isfinite(iir_snr) and math.isfinite(fir_snr)):
        return (
            "SNR comparison is not applicable when the reference signal is identical to the input "
            "or silent. Inspect the frequency-domain spectra and spectrograms below to evaluate "
            "out-of-band noise attenuation."
        )

    winner = "IIR Butterworth" if iir_snr >= fir_snr else "FIR Band-Pass"
    best_snr = max(iir_snr, fir_snr)
    best_mse = min(iir_mse, fir_mse)
    delta_str = ""
    if math.isfinite(noisy_snr):
        delta_str = f" (improving input SNR by {best_snr - noisy_snr:+.2f} dB)"

    return (
        f"Best Overall Filter: {winner} achieved the highest output SNR at {best_snr:.2f} dB"
        f"{delta_str} with an MSE of {best_mse:.6f}. "
        "IIR Butterworth provides sharp roll-off with low computational order and nonlinear phase, "
        "whereas FIR offers exact linear phase in the passband at the cost of a constant group delay."
    )


def generate_pdf_report(
    run_dir: str | Path,
    timestamp: str,
    sample_rate: int,
    clean_audio: np.ndarray,
    noisy_audio: np.ndarray,
    filter_results: Dict[str, Any],
    analysis_results: Dict[str, Any],
    saved_audio_paths: Optional[Dict[str, Path]] = None,
) -> Path:
    """Generate `report_<timestamp>.pdf` inside `run_dir` and return its Path."""
    fs = int(sample_rate)
    out_dir = Path(run_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    report_path = out_dir / f"report_{timestamp}.pdf"

    iir_audio = np.asarray(filter_results["iir_audio"])
    fir_audio = np.asarray(filter_results["fir_audio"])
    b_iir, a_iir = filter_results["iir_coeffs"]
    b_fir, a_fir = filter_results["fir_coeffs"]
    fir_delay = int(round(float(filter_results.get("fir_group_delay_samples", 0))))
    metrics = analysis_results["metrics"]
    filter_plots = filter_results.get("plots", {})
    analysis_plots = analysis_results.get("plots", {})

    pdf = _ReportPDF(timestamp)

    # --- Page 1: Overview, Settings, Signal Stats & Filter Characteristics ---
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 16)
    pdf.set_text_color(18, 42, 78)
    pdf.cell(0, 9, _latin1_safe("Audio Noise Reduction System - DSP Report"), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 9.2)
    pdf.set_text_color(70, 78, 90)
    pdf.multi_cell(
        0,
        4.8,
        _latin1_safe(
            "This report summarizes a single execution of the digital audio noise-reduction pipeline. "
            "An input audio signal is normalized to mono float32, optionally corrupted with controlled "
            "Gaussian noise, and processed in parallel by an IIR Butterworth band-pass filter and a "
            "linear-phase FIR band-pass filter. Both outputs are evaluated against the clean reference "
            "using SNR, MSE, and time/frequency-domain visualizations."
        ),
    )

    _section_heading(pdf, "1. Input & Filter Configuration")
    input_source = str(_cfg("INPUT_SOURCE"))
    source_detail = str(_cfg("INPUT_FILE_PATH")) if input_source == "file" else f"{_cfg('RECORD_DURATION_SEC')} s capture"
    cfg_rows = [
        ("Input Source", f"{input_source} ({source_detail})", "Target Sample Rate", f"{fs} Hz"),
        ("Add Gaussian Noise", str(_cfg("ADD_NOISE")), "Target Noise SNR", f"{_cfg('NOISE_SNR_DB')} dB"),
        ("Passband Cutoffs", f"{_cfg('CUTOFF_FREQ_LOW')} - {_cfg('CUTOFF_FREQ_HIGH')} Hz", "IIR Butterworth Order", str(_cfg("IIR_ORDER"))),
        ("FIR Filter Taps", str(_cfg("FIR_TAPS")), "Compensate FIR Delay", str(_cfg("COMPENSATE_FIR_DELAY"))),
    ]
    _draw_table(
        pdf,
        headers=["Parameter", "Value", "Parameter", "Value"],
        rows=cfg_rows,
        col_widths=[40, 53, 44, 49],
        alignments=["L", "L", "L", "L"],
    )

    _section_heading(pdf, "2. Signal Statistics")
    stat_rows = []
    for label, arr in [
        ("Clean Reference", clean_audio),
        ("Noisy Input", noisy_audio),
        ("IIR Filtered", iir_audio),
        ("FIR Filtered", fir_audio),
    ]:
        st = _compute_signal_stats(arr, fs)
        stat_rows.append([
            label,
            f"{int(st['samples']):,}",
            f"{st['duration_s']:.3f} s",
            f"{st['peak']:.4f}",
            f"{st['rms']:.4f}",
        ])
    _draw_table(
        pdf,
        headers=["Signal", "Samples", "Duration", "Peak Amplitude", "RMS Level"],
        rows=stat_rows,
        col_widths=[46, 32, 32, 38, 38],
        alignments=["L", "R", "R", "R", "R"],
    )

    _section_heading(pdf, "3. Filter Parameters")
    fir_delay_ms = (fir_delay / float(fs)) * 1000.0 if fs > 0 else 0.0
    filter_rows = [
        ("IIR Butterworth", f"Order {_cfg('IIR_ORDER')} (2N = {len(a_iir) - 1})", f"{len(b_iir) - 1} zeros / {len(a_iir) - 1} poles", "Nonlinear phase"),
        ("FIR Windowed", f"{len(b_fir)} taps", f"{len(b_fir) - 1} zeros / {len(a_fir) - 1} poles", f"{fir_delay} samples ({fir_delay_ms:.2f} ms)"),
    ]
    _draw_table(
        pdf,
        headers=["Filter", "Design Size", "Zeros / Poles", "Phase / Group Delay"],
        rows=filter_rows,
        col_widths=[38, 46, 52, 50],
        alignments=["L", "L", "L", "L"],
    )

    # --- Page 2: Performance Comparison, Conclusion & Saved Files ---
    pdf.add_page()
    _section_heading(pdf, "4. IIR vs. FIR Performance Comparison")
    noisy_snr = float(metrics["noisy"]["snr_db"])
    perf_rows = []
    for key, label in [("noisy", "Noisy Input"), ("iir", "IIR Butterworth"), ("fir", "FIR Band-Pass")]:
        snr_val = float(metrics[key]["snr_db"])
        mse_val = float(metrics[key]["mse"])
        n_comp = int(metrics[key]["samples_compared"])
        if key == "noisy":
            delta_str = "Baseline"
        elif math.isfinite(snr_val) and math.isfinite(noisy_snr):
            delta_str = f"{snr_val - noisy_snr:+.2f} dB"
        else:
            delta_str = "N/A"
        perf_rows.append([
            label,
            _format_metric(snr_val, precision=2, unit="dB"),
            delta_str,
            f"{mse_val:.6f}",
            f"{n_comp:,}",
        ])
    _draw_table(
        pdf,
        headers=["Signal", "SNR (dB)", "SNR Gain", "MSE", "Samples Compared"],
        rows=perf_rows,
        col_widths=[42, 34, 34, 38, 38],
        alignments=["L", "R", "R", "R", "R"],
    )

    _section_heading(pdf, "5. Evaluation Summary")
    pdf.set_fill_color(240, 245, 252)
    pdf.set_draw_color(170, 190, 220)
    pdf.set_font("Helvetica", "", 9.2)
    pdf.set_text_color(25, 35, 50)
    pdf.multi_cell(0, 5.2, _latin1_safe(_build_conclusion(metrics)), border=1, fill=True)
    pdf.ln(4)

    if saved_audio_paths:
        _section_heading(pdf, "6. Saved Audio Outputs")
        audio_rows = [[k.upper(), p.name] for k, p in saved_audio_paths.items()]
        _draw_table(
            pdf,
            headers=["Track", "WAV Filename (inside audio/)"],
            rows=audio_rows,
            col_widths=[36, 150],
            alignments=["L", "L"],
        )

    # --- Page 3: IIR Filter Design Plots ---
    pdf.add_page()
    _section_heading(pdf, "7. IIR Butterworth Filter Plots")
    _add_plot_block(
        pdf,
        "IIR Pole-Zero Plot (Unit Circle)",
        filter_plots.get("iir_pole_zero"),
        "Poles inside the unit circle confirm BIBO stability; zeros at z = +1 and z = -1 attenuate DC and Nyquist frequencies.",
        max_w=175,
        max_h=95,
    )
    _add_plot_block(
        pdf,
        "IIR Frequency & Phase Response",
        filter_plots.get("iir_freqz"),
        "Magnitude response shows passband flatness and stopband roll-off between the configured cutoffs; phase response is nonlinear.",
        max_w=175,
        max_h=95,
    )

    # --- Page 4: FIR Filter Design Plots ---
    pdf.add_page()
    _section_heading(pdf, "8. FIR Band-Pass Filter Plots")
    _add_plot_block(
        pdf,
        "FIR Pole-Zero Plot (Unit Circle)",
        filter_plots.get("fir_pole_zero"),
        "All poles lie at the origin (z = 0), guaranteeing unconditional stability for any tap count.",
        max_w=175,
        max_h=95,
    )
    _add_plot_block(
        pdf,
        "FIR Frequency & Phase Response",
        filter_plots.get("fir_freqz"),
        "Symmetric FIR coefficients yield a linear phase response across the passband with constant group delay.",
        max_w=175,
        max_h=95,
    )

    # --- Page 5: Waveforms & FFT ---
    pdf.add_page()
    _section_heading(pdf, "9. Time-Domain & Spectral Analysis")
    _add_plot_block(
        pdf,
        "Time-Domain Waveforms",
        analysis_plots.get("waveforms"),
        "Aligned comparison of clean reference, noisy input, IIR output, and FIR output waveforms.",
        max_w=186,
        max_h=96,
    )
    _add_plot_block(
        pdf,
        "FFT Magnitude Spectrum",
        analysis_plots.get("fft"),
        "Frequency-domain energy distribution showing suppression of out-of-band noise outside the passband.",
        max_w=186,
        max_h=96,
    )

    # --- Page 6: DTFT & FIR Convolution ---
    pdf.add_page()
    _section_heading(pdf, "10. DTFT & Convolution Analysis")
    _add_plot_block(
        pdf,
        "DTFT Magnitude Comparison",
        analysis_plots.get("dtft"),
        "High-resolution Discrete-Time Fourier Transform comparison across normalized/Hz frequency.",
        max_w=186,
        max_h=96,
    )
    if "fir_convolution" in analysis_plots:
        _add_plot_block(
            pdf,
            "FIR Linear Convolution Verification",
            analysis_plots.get("fir_convolution"),
            "Comparison of the FIR filter output against direct time-domain linear convolution x[n] * h[n].",
            max_w=186,
            max_h=96,
        )

    # --- Page 7: Spectrograms ---
    pdf.add_page()
    _section_heading(pdf, "11. Time-Frequency Spectrograms")
    _add_plot_block(
        pdf,
        "2x2 Spectrogram Comparison (Clean, Noisy, IIR, FIR)",
        analysis_plots.get("spectrograms"),
        "Time-frequency energy maps illustrating how noise outside the target speech/audio band is attenuated over time.",
        max_w=186,
        max_h=170,
    )

    pdf.output(str(report_path))
    return report_path

