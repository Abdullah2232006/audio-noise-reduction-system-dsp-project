#####################################################################################################
# Purpose: Generates and saves non-blocking `.png` comparison plots for audio signals
# (time-domain waveforms, FFT frequency spectrum, spectrograms) and filter analysis
# (frequency/phase response and pole-zero plots on the unit circle).
#
# Notes:
# - no class required.
# - Read plot/output settings from `config.py`.
#   - Not all variables, only configuration/settings variables eg: sample_rate, cutoff_freq_low, cutoff_freq_high
#   - Other variables are in their own modules
# - Keep `requirements.txt` updated: add any third-party Python dependencies you use here to `requirements.txt`
#   (ignoring this will break the whole project for other teammates with `ModuleNotFoundError`).
#####################################################################################################