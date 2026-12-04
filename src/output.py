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