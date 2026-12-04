#####################################################################################################
# Menna
# Purpose: Handles audio input acquisition (loading `.wav`/audio files, recording from a laptop microphone,
# or streaming from an ESP32) and preprocessing (stereo-to-mono conversion, float32 normalization to [-1.0, 1.0],
# and sample-rate matching/resampling).
#
# Notes:
# - In Python, a `.py` file is a module: you can define functions directly in this file without wrapping them in a class.
# - Read all settings (file paths, target sample rate, recording duration, etc.) from `config.py` instead of hardcoding them.
#   - Not all variables, only configuration/settings variables eg: sample_rate, cutoff_freq_low, cutoff_freq_high
#   - Other variables are in their own modules
# - Keep `requirements.txt` updated: add any third-party Python dependencies you use here to `requirements.txt`
#   (ignoring this will break the whole project for other teammates with `ModuleNotFoundError`).
#####################################################################################################