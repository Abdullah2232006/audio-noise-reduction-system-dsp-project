#####################################################################################################
# Abdelrahman
# Purpose: Computes SNR and MSE metrics for IIR and FIR outputs (accounting for FIR delay), and generates
# non-blocking `.png` signal analysis plots (waveforms, FFT spectrum, DTFT comparison, spectrograms, and convolution).
#
# Notes:
# - no class required.
# - Read plot/output settings from `config.py`.
#   - Not all variables, only configuration/settings variables eg: sample_rate, cutoff_freq_low, cutoff_freq_high
#   - Other variables are in their own modules
# - Keep `requirements.txt` updated: add any third-party Python dependencies you use here to `requirements.txt`
#   (ignoring this will break the whole project for other teammates with `ModuleNotFoundError`).
#####################################################################################################