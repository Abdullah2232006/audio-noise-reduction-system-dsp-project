#####################################################################################################
# Yara
#  Purpose: Implements reusable IIR (Butterworth) and FIR band-pass filters, extracts poles and zeros,
# and plots/saves the Pole-Zero Plot and Frequency & Phase Response (`freqz`) graphs.
#
# Notes:
# - This file acts like a utility/service module of pure functions—no class wrapper is needed.
# - Read all filter settings (cutoff frequencies, filter order, FIR taps, noise level) from `config.py`.
#   - Not all variables, only configuration/settings variables eg: sample_rate, cutoff_freq_low, cutoff_freq_high
#   - Other variables are in their own modules
# - Keep `requirements.txt` updated: add any third-party Python dependencies you use here to `requirements.txt`
#   (ignoring this will break the whole project for other teammates with `ModuleNotFoundError`).
#####################################################################################################
"""
src/filters.py
==============
Filter stage (Yara) of the Audio Noise Reduction System.

Implements reusable IIR (Butterworth) and FIR band-pass filters, extracts
poles and zeros, computes FIR group delay, and saves Pole-Zero and Frequency/
Phase Response (`freqz`) plots.
"""

from __future__ import annotations

from collections import Counter
from pathlib import Path
from typing import Dict, Optional, Tuple

import matplotlib.pyplot as plt
import numpy as np
from scipy.signal import butter, firwin, freqz, lfilter, sosfilt, tf2zpk, sosfiltfilt

try:
    import config
except ImportError:  
    config = None

_FALLBACKS = {
    "SAMPLE_RATE": 44100,
    "CUTOFF_FREQ_LOW": 300.0,
    "CUTOFF_FREQ_HIGH": 3400.0,
    "IIR_ORDER": 4,
    "FIR_TAPS": 101,
    "COMPENSATE_FIR_DELAY": False,
}


def _cfg(name: str):
    """Read a setting from config.py, falling back to a default if missing."""
    return getattr(config, name, _FALLBACKS[name])


def validate_bandpass_params(
    low_hz: float,
    high_hz: float,
    sample_rate: int,
) -> Tuple[float, float, int]:
    """Validate band-pass cutoff frequencies against Nyquist (sample_rate / 2)."""
    fs = int(sample_rate)
    if fs <= 0:
        raise ValueError(f"filters.py: sample_rate must be positive, got {sample_rate}.")

    nyquist = fs / 2.0
    low = float(low_hz)
    high = float(high_hz)

    if low <= 0.0 or high <= 0.0:
        raise ValueError(f"filters.py: Cutoff frequencies must be > 0 Hz, got low={low}, high={high}.")
    if low >= high:
        raise ValueError(f"filters.py: Low cutoff ({low} Hz) must be less than high cutoff ({high} Hz).")
    if high >= nyquist:
        raise ValueError(
            f"filters.py: High cutoff ({high} Hz) must be below Nyquist frequency ({nyquist} Hz) "
            f"for sample_rate={fs} Hz."
        )

    return low, high, fs


def _check_audio_1d(audio: np.ndarray) -> np.ndarray:
    """Return audio as a 1D float32 array or raise a clear error."""
    x = np.asarray(audio, dtype=np.float32)
    if x.ndim != 1:
        raise ValueError(f"filters.py: Expected 1D (mono) audio array, got shape {x.shape}.")
    return x


def design_iir_bandpass(
    low_hz: Optional[float] = None,
    high_hz: Optional[float] = None,
    order: Optional[int] = None,
    sample_rate: Optional[int] = None,
) -> Tuple[np.ndarray, np.ndarray]:
    """Design a Butterworth band-pass IIR filter and return transfer coefficients (b, a)."""
    fs_raw = _cfg("SAMPLE_RATE") if sample_rate is None else sample_rate
    low_raw = _cfg("CUTOFF_FREQ_LOW") if low_hz is None else low_hz
    high_raw = _cfg("CUTOFF_FREQ_HIGH") if high_hz is None else high_hz
    n_order = int(_cfg("IIR_ORDER") if order is None else order)

    if n_order < 1:
        raise ValueError(f"filters.py: IIR filter order must be >= 1, got {n_order}.")

    low, high, fs = validate_bandpass_params(low_raw, high_raw, int(fs_raw))
    b, a = butter(n_order, [low, high], btype="bandpass", fs=fs, output="ba")
    return np.asarray(b, dtype=np.float64), np.asarray(a, dtype=np.float64)


def _design_iir_sos(
    low_hz: Optional[float],
    high_hz: Optional[float],
    order: Optional[int],
    sample_rate: Optional[int],
) -> np.ndarray:
    """Same Butterworth design as design_iir_bandpass, but as second-order sections."""
    fs_raw = _cfg("SAMPLE_RATE") if sample_rate is None else sample_rate
    low_raw = _cfg("CUTOFF_FREQ_LOW") if low_hz is None else low_hz
    high_raw = _cfg("CUTOFF_FREQ_HIGH") if high_hz is None else high_hz
    n_order = int(_cfg("IIR_ORDER") if order is None else order)

    if n_order < 1:
        raise ValueError(f"filters.py: IIR filter order must be >= 1, got {n_order}.")

    low, high, fs = validate_bandpass_params(low_raw, high_raw, int(fs_raw))
    return butter(n_order, [low, high], btype="bandpass", fs=fs, output="sos")


def apply_iir_bandpass(
    audio: np.ndarray,
    low_hz: Optional[float] = None,
    high_hz: Optional[float] = None,
    order: Optional[int] = None,
    sample_rate: Optional[int] = None,
) -> Tuple[np.ndarray, Tuple[np.ndarray, np.ndarray]]:
    """
    Apply IIR Butterworth band-pass filter to 1D audio and return (filtered_audio, (b, a)).

    Filtering runs on second-order sections (sosfilt) because a high-order
    (b, a) filter with a low cutoff relative to the sample rate is numerically
    fragile. (b, a) is still returned for pole-zero and freqz analysis.
    """
    x = _check_audio_1d(audio)

    sos = _design_iir_sos(low_hz, high_hz, order, sample_rate)
    b, a = design_iir_bandpass(low_hz=low_hz, high_hz=high_hz, order=order, sample_rate=sample_rate)
    y = sosfiltfilt(sos, x.astype(np.float64)).astype(np.float32)
    return y, (b, a)


def design_fir_bandpass(
    low_hz: Optional[float] = None,
    high_hz: Optional[float] = None,
    numtaps: Optional[int] = None,
    sample_rate: Optional[int] = None,
) -> Tuple[np.ndarray, np.ndarray]:
    """Design a linear-phase FIR band-pass filter and return (b, a) with a = [1.0]."""
    fs_raw = _cfg("SAMPLE_RATE") if sample_rate is None else sample_rate
    low_raw = _cfg("CUTOFF_FREQ_LOW") if low_hz is None else low_hz
    high_raw = _cfg("CUTOFF_FREQ_HIGH") if high_hz is None else high_hz
    taps = int(_cfg("FIR_TAPS") if numtaps is None else numtaps)

    if taps < 3:
        raise ValueError(f"filters.py: FIR tap count must be >= 3, got {taps}.")
    if taps % 2 == 0:
        # An even-length band-pass has a forced zero at Nyquist (Type II) and a
        # half-sample delay; use an odd length so the delay is an integer.
        taps += 1

    low, high, fs = validate_bandpass_params(low_raw, high_raw, int(fs_raw))
    b = firwin(taps, [low, high], pass_zero=False, fs=fs)
    a = np.array([1.0], dtype=np.float64)
    return np.asarray(b, dtype=np.float64), a


def apply_fir_bandpass(
    audio: np.ndarray,
    low_hz: Optional[float] = None,
    high_hz: Optional[float] = None,
    numtaps: Optional[int] = None,
    sample_rate: Optional[int] = None,
    compensate_delay: Optional[bool] = None,
) -> Tuple[np.ndarray, Tuple[np.ndarray, np.ndarray], float]:
    """
    Apply FIR band-pass filter to 1D audio.

    Returns
    -------
    (filtered_audio, (b, a), group_delay_samples)
    """
    x = _check_audio_1d(audio)

    b, a = design_fir_bandpass(
        low_hz=low_hz, high_hz=high_hz, numtaps=numtaps, sample_rate=sample_rate
    )
    y = lfilter(b, a, x).astype(np.float32)
    group_delay = (len(b) - 1) / 2.0

    comp_delay = bool(_cfg("COMPENSATE_FIR_DELAY")) if compensate_delay is None else compensate_delay
    if comp_delay:
        shift = int(round(group_delay))
        if 0 < shift < y.size:
            aligned = np.zeros_like(y)
            aligned[:-shift] = y[shift:]
            y = aligned

    return y, (b, a), float(group_delay)


def extract_poles_zeros(
    b: np.ndarray,
    a: np.ndarray,
) -> Tuple[np.ndarray, np.ndarray, float]:
    """Extract zeros, poles, and system gain from transfer function coefficients (b, a)."""
    b = np.atleast_1d(np.asarray(b, dtype=np.float64))
    a = np.atleast_1d(np.asarray(a, dtype=np.float64))
    zeros, poles, gain = tf2zpk(b, a)

    # H(z) = B(z^-1) / A(z^-1). When len(b) > len(a) (always true for FIR, where
    # a = [1]), the transfer function has (len(b) - len(a)) extra poles at z = 0.
    # tf2zpk only returns the roots of `a`, so it silently drops them.
    n_origin = len(b) - len(a)
    if n_origin > 0:
        poles = np.concatenate([np.asarray(poles, dtype=np.complex128),
                                np.zeros(n_origin, dtype=np.complex128)])
    return zeros, poles, float(gain)


def _multiplicity_labels(points: np.ndarray, decimals: int = 2) -> Dict[complex, int]:
    """Count repeated points (e.g. many FIR poles stacked at z = 0)."""
    rounded = [complex(round(p.real, decimals), round(p.imag, decimals)) for p in points]
    return Counter(rounded)


def plot_pole_zero(
    b: np.ndarray,
    a: np.ndarray,
    title: str,
    save_path: Path,
) -> Path:
    """Plot and save a Pole-Zero diagram on the z-plane unit circle."""
    zeros, poles, _ = extract_poles_zeros(b, a)
    save_path = Path(save_path)
    save_path.parent.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(6, 6))
    theta = np.linspace(0.0, 2.0 * np.pi, 512)
    ax.plot(np.cos(theta), np.sin(theta), linestyle="--", linewidth=1.0, label="Unit Circle")

    if zeros.size > 0:
        ax.scatter(
            np.real(zeros),
            np.imag(zeros),
            facecolors="none",
            edgecolors="tab:blue",
            s=70,
            linewidths=1.5,
            label=f"Zeros ({zeros.size})",
        )
        # Annotate stacked zeros (e.g. an IIR band-pass has N zeros at z = +1 and z = -1).
        for pt, count in _multiplicity_labels(zeros).items():
            if count > 1:
                ax.annotate(
                    f"x{count}",
                    (pt.real, pt.imag),
                    textcoords="offset points",
                    xytext=(8, -14),
                    color="tab:blue",
                    fontsize=10,
                )
    if poles.size > 0:
        ax.scatter(
            np.real(poles),
            np.imag(poles),
            marker="x",
            color="tab:red",
            s=70,
            linewidths=1.5,
            label=f"Poles ({poles.size})",
        )
        # Annotate stacked poles (an FIR filter has all N-1 poles at the origin).
        for pt, count in _multiplicity_labels(poles).items():
            if count > 1:
                ax.annotate(
                    f"x{count}",
                    (pt.real, pt.imag),
                    textcoords="offset points",
                    xytext=(8, 8),
                    color="tab:red",
                    fontsize=10,
                )

    
    all_pts = np.concatenate([zeros, poles]) if (zeros.size or poles.size) else np.array([1.0])
    lim = max(1.5, float(np.max(np.abs(all_pts))) * 1.1)
    ax.set_xlim(-lim, lim)
    ax.set_ylim(-lim, lim)

    ax.axhline(0.0, linewidth=0.7, alpha=0.5)
    ax.axvline(0.0, linewidth=0.7, alpha=0.5)
    ax.set_xlabel("Real Part")
    ax.set_ylabel("Imaginary Part")
    ax.set_title(title)
    ax.set_aspect("equal", adjustable="box")
    ax.grid(True, alpha=0.3)
    ax.legend(loc="upper right")

    fig.tight_layout()
    fig.savefig(save_path, dpi=150)
    plt.close(fig)
    return save_path


def plot_freq_response(
    b: np.ndarray,
    a: np.ndarray,
    sample_rate: int,
    title: str,
    save_path: Path,
) -> Path:
    """Plot and save Magnitude (dB) and Phase responses using scipy.signal.freqz."""
    save_path = Path(save_path)
    save_path.parent.mkdir(parents=True, exist_ok=True)

    freqs, h = freqz(b, a, worN=4096, fs=int(sample_rate))
    mag_db = 20.0 * np.log10(np.maximum(np.abs(h), 1e-12))
    phase_deg = np.unwrap(np.angle(h)) * (180.0 / np.pi)

    fig, (ax_mag, ax_phase) = plt.subplots(2, 1, figsize=(8, 6), sharex=True)

    ax_mag.plot(freqs, mag_db, linewidth=1.3)
    ax_mag.set_ylabel("Magnitude (dB)")
    ax_mag.set_ylim(-100, 5)  # hide the -240 dB numerical floor so the passband is readable
    ax_mag.set_title(title)
    ax_mag.grid(True, alpha=0.3)

    ax_phase.plot(freqs, phase_deg, linewidth=1.3, color="tab:orange")
    ax_phase.set_xlabel("Frequency (Hz)")
    ax_phase.set_ylabel("Phase (deg)")
    ax_phase.grid(True, alpha=0.3)

    fig.tight_layout()
    fig.savefig(save_path, dpi=150)
    plt.close(fig)
    return save_path


def run_filters(
    noisy_audio: np.ndarray,
    sample_rate: Optional[int] = None,
    output_dir: Path | str = Path("outputs/graphs"),
    compensate_fir_delay: Optional[bool] = None,
    low_hz: Optional[float] = None,
    high_hz: Optional[float] = None,
    iir_order: Optional[int] = None,
    fir_taps: Optional[int] = None,
    save_plots: bool = True,
) -> Dict[str, object]:
    """
    Run the IIR and FIR band-pass filters on the same input and (optionally)
    save the filter plots.

    Cutoffs, IIR order and FIR taps default to config.py but can be overridden
    here. Set save_plots=False when processing many files to skip plotting.
    """
    fs = int(_cfg("SAMPLE_RATE") if sample_rate is None else sample_rate)
    comp_delay = bool(_cfg("COMPENSATE_FIR_DELAY")) if compensate_fir_delay is None else compensate_fir_delay
    out_dir = Path(output_dir)

    iir_audio, (b_iir, a_iir) = apply_iir_bandpass(
        noisy_audio, low_hz=low_hz, high_hz=high_hz, order=iir_order, sample_rate=fs
    )
    fir_audio, (b_fir, a_fir), fir_delay = apply_fir_bandpass(
        noisy_audio,
        low_hz=low_hz,
        high_hz=high_hz,
        numtaps=fir_taps,
        sample_rate=fs,
        compensate_delay=comp_delay,
    )

    plots: Dict[str, Path] = {}
    if save_plots:
        plots = {
            "iir_pole_zero": plot_pole_zero(
                b_iir, a_iir, "IIR Butterworth Pole-Zero Plot", out_dir / "iir_pole_zero.png"
            ),
            "iir_freqz": plot_freq_response(
                b_iir, a_iir, fs, "IIR Butterworth Frequency & Phase Response",
                out_dir / "iir_freqz.png",
            ),
            "fir_pole_zero": plot_pole_zero(
                b_fir, a_fir, "FIR Band-Pass Pole-Zero Plot", out_dir / "fir_pole_zero.png"
            ),
            "fir_freqz": plot_freq_response(
                b_fir, a_fir, fs, "FIR Band-Pass Frequency & Phase Response",
                out_dir / "fir_freqz.png",
            ),
        }

    return {
        "iir_audio": iir_audio,
        "fir_audio": fir_audio,
        "iir_coeffs": (b_iir, a_iir),
        "fir_coeffs": (b_fir, a_fir),
        "fir_group_delay_samples": fir_delay,
        "plots": plots,
    }


if __name__ == "__main__":
    sr_test = int(_cfg("SAMPLE_RATE"))
    t = np.linspace(0.0, 1.0, sr_test, endpoint=False, dtype=np.float32)
    # Test signal: 1000 Hz tone (in-band) + 8000 Hz tone (out-of-band) + small noise
    rng = np.random.default_rng(42)
    test_noisy = (
        0.5 * np.sin(2.0 * np.pi * 1000.0 * t)
        + 0.4 * np.sin(2.0 * np.pi * 8000.0 * t)
        + 0.05 * rng.standard_normal(t.size)
    ).astype(np.float32)

    results = run_filters(test_noisy, sample_rate=sr_test)
    print("IIR output shape/dtype:", results["iir_audio"].shape, results["iir_audio"].dtype)
    print("FIR output shape/dtype:", results["fir_audio"].shape, results["fir_audio"].dtype)
    print("FIR group delay (samples):", results["fir_group_delay_samples"])
    print("Saved plots:", {k: str(v) for k, v in results["plots"].items()})
