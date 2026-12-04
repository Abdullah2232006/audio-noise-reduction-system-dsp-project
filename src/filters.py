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