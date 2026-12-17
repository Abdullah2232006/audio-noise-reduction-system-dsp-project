"""Signal analysis for the Audio Noise Reduction System.

Expected pipeline:
    clean, noisy, sample_rate = inputs.acquire_and_prepare_audio()
    filtered = filters.run_filters(noisy, sample_rate=sample_rate)
    report = analyze_audio(clean, noisy, filtered, sample_rate)

Calculates reconstruction SNR/MSE and saves waveform, FFT, direct DTFT,
spectrogram, and FIR-convolution plots without opening GUI windows.
"""
from __future__ import annotations

from pathlib import Path
from typing import Dict, Optional, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.signal import fftconvolve, spectrogram

try:
    import config
except ImportError:
    config = None

_FALLBACKS = {
    "COMPENSATE_FIR_DELAY": False,
}


def _cfg(name: str):
    """Read a setting from config.py, falling back to a default if missing."""
    return getattr(config, name, _FALLBACKS[name])


def _audio_1d(audio: np.ndarray, name: str = "audio") -> np.ndarray:
    """Validate audio as a nonempty, finite, mono vector."""
    x = np.asarray(audio, dtype=np.float64)
    if x.ndim != 1:
        raise ValueError(f"analysis.py: {name} must be a 1D mono array; got shape {x.shape}.")
    if x.size == 0:
        raise ValueError(f"analysis.py: {name} must not be empty.")
    if not np.all(np.isfinite(x)):
        raise ValueError(f"analysis.py: {name} contains NaN or infinite samples.")
    return x


# align clean and noisy signals so metrices (snr, mse) can be calculates
def align_signals(reference: np.ndarray, estimate: np.ndarray,
                  delay_samples: int = 0) -> Tuple[np.ndarray, np.ndarray]:
    """Align signals and trim to equal overlapping lengths.

    A positive delay means estimate is late relative to reference. This is the
    normal convention for B's uncompensated causal FIR output.
    """
    ref = _audio_1d(reference, "reference")
    est = _audio_1d(estimate, "estimate")
    delay = int(round(delay_samples))
    if delay > 0:
        n = min(ref.size, est.size) - delay
        if n <= 0:
            raise ValueError("analysis.py: Delay leaves no overlapping samples.")
        return ref[:n], est[delay:delay + n]
    if delay < 0:
        advance = -delay
        n = min(ref.size, est.size) - advance
        if n <= 0:
            raise ValueError("analysis.py: Delay leaves no overlapping samples.")
        return ref[advance:advance + n], est[:n]
    n = min(ref.size, est.size)
    if n <= 0:
        raise ValueError("analysis.py: Signals have no overlapping samples.")
    return ref[:n], est[:n]


def calculate_metrics(reference: np.ndarray, estimate: np.ndarray,
                      delay_samples: int = 0) -> Dict[str, float]:
    """Return reconstruction SNR (dB), MSE, compared sample count and delay.

    SNR = 10*log10(sum(reference**2) / sum((reference-estimate)**2)).
    The reference should be the clean audio. For silence or exact equality,
    SNR is represented as -inf or +inf, respectively.

    Note: SNR isn't availabe when recording from a microphone, because clean audio isn't known.
    """
    
    ref, est = align_signals(reference, estimate, delay_samples)
    error = ref - est
    signal_power = float(np.sum(ref * ref))
    error_power = float(np.sum(error * error))
    if error_power == 0.0:
        snr = float("inf")
    elif signal_power == 0.0:
        snr = float("-inf")
    else:
        snr = float(10.0 * np.log10(signal_power / error_power))
    return {
        "snr_db": snr,
        "mse": float(np.mean(error * error)),
        "samples_compared": int(ref.size),
        "delay_samples_compensated": int(round(delay_samples)),
    }


def calculate_snr(reference: np.ndarray, estimate: np.ndarray) -> float:
    """Convenience function returning reconstruction SNR in dB."""
    return calculate_metrics(reference, estimate)["snr_db"]


def calculate_mse(reference: np.ndarray, estimate: np.ndarray) -> float:
    """Convenience function returning mean squared error."""
    return calculate_metrics(reference, estimate)["mse"]


# align clean, noisy, fir, iit signals so they can be plotted
def _align_all(clean: np.ndarray, noisy: np.ndarray, iir: np.ndarray,
               fir: np.ndarray, fir_delay: int,
               fir_delay_compensated: bool) -> Dict[str, np.ndarray]:
    clean = _audio_1d(clean, "clean_audio")
    noisy = _audio_1d(noisy, "noisy_audio")
    iir = _audio_1d(iir, "iir_audio")
    fir = _audio_1d(fir, "fir_audio")
    delay = 0 if fir_delay_compensated else max(0, int(fir_delay))
    n = min(clean.size, noisy.size, iir.size, fir.size) - delay
    if n <= 0:
        raise ValueError("analysis.py: Signals have no overlap after compensating FIR delay.")
    return {
        "clean": clean[:n], "noisy": noisy[:n], "iir": iir[:n],
        "fir": fir[delay:delay + n],
    }


def _plot_waveforms(signals: Dict[str, np.ndarray], fs: int, path: Path) -> None:
    n = min(map(len, signals.values()))
    t = np.arange(n) / fs
    fig, ax = plt.subplots(figsize=(11, 4.5))
    for key, label in (("clean", "Clean reference"), ("noisy", "Noisy input"),
                       ("iir", "IIR output"), ("fir", "FIR output (aligned)")):
        ax.plot(t, signals[key][:n], label=label, linewidth=0.8, alpha=0.85)
    ax.set(title="Audio waveform comparison", xlabel="Time (s)", ylabel="Amplitude")
    ax.grid(True, alpha=0.25)
    ax.legend(ncol=2)
    fig.tight_layout(); fig.savefig(path, dpi=150); plt.close(fig)


def _plot_fft(signals: Dict[str, np.ndarray], fs: int, path: Path) -> None:
    n = min(map(len, signals.values()))
    window = np.hanning(n)
    freq = np.fft.rfftfreq(n, d=1.0 / fs)
    fig, ax = plt.subplots(figsize=(10, 5))
    for key, label in (("clean", "Clean reference"), ("noisy", "Noisy input"),
                       ("iir", "IIR output"), ("fir", "FIR output (aligned)")):
        spec = np.abs(np.fft.rfft(signals[key][:n] * window))
        db = 20.0 * np.log10(np.maximum(spec / max(n, 1), 1e-12))
        ax.plot(freq, db, label=label, linewidth=0.9)
    ax.set(title="FFT magnitude spectrum", xlabel="Frequency (Hz)", ylabel="Magnitude (dB)",
           xlim=(0, fs / 2))
    ax.grid(True, alpha=0.25); ax.legend(); fig.tight_layout()
    fig.savefig(path, dpi=150); plt.close(fig)


def _plot_spectrograms(signals: Dict[str, np.ndarray], fs: int, path: Path) -> None:
    items = (("clean", "Clean reference"), ("noisy", "Noisy input"),
             ("iir", "IIR output"), ("fir", "FIR output (aligned)"))
    fig, axes = plt.subplots(2, 2, figsize=(12, 8), sharex=True, sharey=True)
    for ax, (key, title) in zip(axes.flat, items):
        x = signals[key]
        nperseg = min(1024, x.size)
        freq, times, mag = spectrogram(x, fs=fs, window="hann", nperseg=nperseg,
                                       noverlap=min(nperseg - 1, nperseg // 2),
                                       mode="magnitude")
        db = 20 * np.log10(np.maximum(mag, 1e-12))
        mesh = ax.pcolormesh(times, freq, db, shading="auto", cmap="magma")
        ax.set_title(title); ax.set_xlabel("Time (s)"); ax.set_ylabel("Frequency (Hz)")
        fig.colorbar(mesh, ax=ax, label="Magnitude (dB)")
    fig.suptitle("Spectrogram comparison", y=1.01)
    fig.tight_layout(); fig.savefig(path, dpi=150, bbox_inches="tight"); plt.close(fig)


# def _plot_dtft(signals: Dict[str, np.ndarray], fs: int, path: Path,
#                max_samples: int = 2048, frequency_points: int = 512) -> None:
#     """Directly evaluate the DTFT of a bounded beginning segment."""
#     freqs = np.linspace(0.0, fs / 2.0, frequency_points)
#     fig, ax = plt.subplots(figsize=(10, 5))
#     for key, label in (("clean", "Clean reference"), ("noisy", "Noisy input"),
#                        ("iir", "IIR output"), ("fir", "FIR output (aligned)")):
#         x = signals[key][:max_samples]
#         n = np.arange(x.size, dtype=np.float64)
#         values = np.empty(freqs.size, dtype=np.complex128)
#         # Chunk matrix creation to keep memory bounded.
#         for start in range(0, freqs.size, 64):
#             f = freqs[start:start + 64]
#             kernel = np.exp(-2j * np.pi * np.outer(f / fs, n))
#             values[start:start + f.size] = kernel @ x
#         db = 20 * np.log10(np.maximum(np.abs(values) / max(x.size, 1), 1e-12))
#         ax.plot(freqs, db, label=label, linewidth=0.9)
#     ax.set(title="DTFT magnitude (direct evaluation)", xlabel="Frequency (Hz)", ylabel="Magnitude (dB)")
#     ax.grid(True, alpha=0.25); ax.legend(); fig.tight_layout()
#     fig.savefig(path, dpi=150); plt.close(fig)


def _plot_fir_convolution(noisy: np.ndarray, fir: np.ndarray,
                          fir_coeffs: Optional[Tuple[np.ndarray, np.ndarray]],
                          fs: int, path: Path,
                          fir_delay: int = 0,
                          fir_delay_compensated: bool = False) -> bool:
    """Plot full-convolution FIR result alongside B's causal FIR output."""
    if fir_coeffs is None:
        return False
    b = np.asarray(fir_coeffs[0], dtype=np.float64).reshape(-1)
    if b.size == 0:
        return False
    x = _audio_1d(noisy, "noisy_audio")
    y = _audio_1d(fir, "fir_audio")
    conv = fftconvolve(x, b, mode="full")
    shift = int(fir_delay)
    if fir_delay_compensated and 0 < shift < y.size:
        conv = conv[shift:]
        y = y[:-shift]
        title = "FIR convolution check (delay-compensated)"
    else:
        title = "FIR convolution check"
    n = min(x.size, y.size, conv.size, max(1, 2 * fs))
    t = np.arange(n) / fs
    fig, ax = plt.subplots(figsize=(11, 4.5))
    ax.plot(t, conv[:n], label="Input convolved with FIR coefficients", linewidth=1)
    ax.plot(t, y[:n], "--", label="B's FIR output", linewidth=0.9)
    ax.set(title=title, xlabel="Time (s)", ylabel="Amplitude")
    ax.grid(True, alpha=0.25); ax.legend(); fig.tight_layout()
    fig.savefig(path, dpi=150); plt.close(fig)
    return True


def analyze_audio(clean_audio: np.ndarray, noisy_audio: np.ndarray,
                  filter_results: Dict[str, object], sample_rate: int,
                  output_dir: str | Path = "outputs/analysis",
                  fir_delay_compensated: Optional[bool] = None) -> Dict[str, object]:
    """Analyze outputs from A and B, returning metrics and saved PNG paths.

    ``filter_results`` is the dictionary returned by B's ``run_filters``.
    When B's default ``compensate_fir_delay=False`` is used, FIR delay is
    automatically removed for comparison using its reported group delay.
    Set ``fir_delay_compensated=True`` only if B was called with compensation
    enabled, to avoid shifting the FIR output twice.
    """
    fs = int(sample_rate)
    if fs <= 0:
        raise ValueError("analysis.py: sample_rate must be a positive integer in Hz.")
    for key in ("iir_audio", "fir_audio"):
        if key not in filter_results:
            raise KeyError(f"analysis.py: filter_results is missing required key {key!r}.")
    clean = _audio_1d(clean_audio, "clean_audio")
    noisy = _audio_1d(noisy_audio, "noisy_audio")
    iir = _audio_1d(filter_results["iir_audio"], "iir_audio")
    fir = _audio_1d(filter_results["fir_audio"], "fir_audio")
    delay = int(round(float(filter_results.get("fir_group_delay_samples", 0))))
    comp = (
        bool(_cfg("COMPENSATE_FIR_DELAY"))
        if fir_delay_compensated is None
        else bool(fir_delay_compensated)
    )
    metric_delay = 0 if comp else delay

    metrics = {
        "noisy": calculate_metrics(clean, noisy),
        "iir": calculate_metrics(clean, iir),
        "fir": calculate_metrics(clean, fir, delay_samples=metric_delay),
    }
    aligned = _align_all(clean, noisy, iir, fir, delay, comp)
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    plots: Dict[str, str] = {}
    for name, func, filename in (
        ("waveforms", _plot_waveforms, "signal_waveforms.png"),
        ("fft", _plot_fft, "fft_spectrum.png"),
        ("spectrograms", _plot_spectrograms, "spectrograms.png"),
    ):
        func(aligned, fs, out / filename)
        plots[name] = str(out / filename)
    # _plot_dtft(aligned, fs, out / "dtft_comparison.png")
    # plots["dtft"] = str(out / "dtft_comparison.png")
    if _plot_fir_convolution(noisy, fir, filter_results.get("fir_coeffs"),
                             fs, out / "fir_convolution.png",
                             fir_delay=delay, fir_delay_compensated=comp):
        plots["fir_convolution"] = str(out / "fir_convolution.png")
    return {
        "metrics": metrics,
        "plots": plots,
        "sample_rate": fs,
        "fir_group_delay_samples": delay,
        "fir_delay_compensated": comp,
    }


# Friendly alternate names for use in notebooks or by teammates.
compute_snr = calculate_snr
compute_mse = calculate_mse
