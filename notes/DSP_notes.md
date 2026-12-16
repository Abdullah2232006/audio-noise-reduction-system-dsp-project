> [!NOTE]
> **Purpose:** This file is for sharing Digital Signal Processing (DSP) study notes, filter theory, math explanations, and audio processing concepts used in this project.
>
> Thank you for contributing your notes! Please feel free to upload images of handwritten notes, PDFs, or any other helpful resources to the [`notes/`](./) directory.

# DSP Notes

## `sos` vs `(b, a)` in IIR Filters

- **`(b, a)` (Transfer Function Polynomials):** Represents the filter as two 1D arrays (`b` numerator, `a` denominator). Convenient for **plotting/analysis** (`tf2zpk`, `freqz`), but can be **numerically unstable** when filtering higher-order audio.
- **`sos` (Second-Order Sections):** Splits the filter into a chain of small 2nd-order filters (2D array). **Much more stable** and recommended for actually **filtering audio** (`sosfilt`).

## FIR

- Symmetric filter
- **Taps**: number of input samples
  - Must be >= zero
  - Must be odd
    - So the center sits right on a sample not in between 2 samples
    - An even-length symmetric filter always outputs 0 at Nyquist. Odd-length (Type I) filters don't have this cancellation, so they work cleanly for band-pass (and high-pass) filters near fs / 2
  - Must be odd for linear phase filters
  - More taps gives a sharper frequency cutoff between passband and stopband.
  - More taps = more computation, but better frequency response.

## Delay vs. Group Delay

- **Delay (Phase Delay):** How much a single sine wave (or the whole signal, when all frequencies shift equally) is delayed in time.
- **Group Delay:** How much the **envelope of a group of frequencies** is delayed ($\tau_g(\omega) = -\frac{d\phi(\omega)}{d\omega}$, the negative slope of the phase response).
- **FIR (Linear Phase):** Phase is a straight line, so **delay = group delay = `(N - 1) / 2` samples** for all frequencies.
- **IIR (Non-Linear Phase):** Phase is curved, so different frequencies get **different group delays** (no single constant shift aligns the whole signal).

## Delay vs. Group Delay

- **Delay (Phase Delay):** How much a single sine wave (or the whole signal, when all frequencies shift equally) is delayed in time.
- **Group Delay:** How much the **envelope of a group of frequencies** is delayed ($\tau_g(\omega) = -\frac{d\phi(\omega)}{d\omega}$, the negative slope of the phase response).
- **FIR (Linear Phase):** Phase is a straight line, so **delay = group delay = `(N - 1) / 2` samples** for all frequencies.
- **IIR (Non-Linear Phase):** Phase is curved, so different frequencies get **different group delays** (no single constant shift aligns the whole signal).

## Poles at the Origin (`tf2zpk` & FIR Filters)

- When `len(b) > len(a)` (always true for FIR, where `a = [1.0]`), the system has `len(b) - len(a)` poles at $z = 0$ (the origin).
- `scipy.signal.tf2zpk(b, a)` only returns the `len(a) - 1` roots of `a`, so it silently drops those origin poles.
- **Count:** $(\text{zeros}) - (\text{poles from tf2zpk}) = (\text{len}(b) - 1) - (\text{len}(a) - 1) = \text{len}(b) - \text{len}(a)$ missing poles at $z = 0$.
- **Example (101-tap FIR):** `100` zeros and `0` poles from `tf2zpk` $\rightarrow$ `100` missing poles at $z = 0$ (once added back, total poles = total zeros = `100`).
