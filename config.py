#####################################################################################################
# Purpose: Holds all configuration and settings variables for the entire project in one place
# (such as input source, sample rate, filter cutoff frequencies, IIR order, FIR taps, noise toggle,
# and output/playback options).
#
# - Project rule: All configuration/settings variables MUST be placed in this file only—never hardcode them elsewhere.
#   - Not all variables, only configuration/settings variables eg: sample_rate, cutoff_freq_low, cutoff_freq_high
#   - Other variables are in their own modules
#####################################################################################################
INPUT_SOURCE = "microphone"          # "file" | "microphone" | "esp32"
INPUT_FILE_PATH = "input_audio/sample.mp3"   # .wav or .mp3 (used when INPUT_SOURCE == "file")
RECORD_DURATION_SEC = 5.0      # microphone / esp32 recording length
<<<<<<< HEAD
SAMPLE_RATE = 44100            # target sample rate for the whole pipeline (Hz)
ADD_NOISE = False               # add Gaussian noise to the clean audio
NOISE_SNR_DB = 5.0             # desired SNR in dB (lower = noisier)
NOISE_SEED = 42              # int for reproducible noise, None for random
=======
SAMPLE_RATE = 16000            # target sample rate for the whole pipeline (Hz)
ADD_NOISE = True               # add Gaussian noise to the clean audio
NOISE_SNR_DB = 15.0             # desired SNR in dB (lower = noisier)
NOISE_SEED = 42
>>>>>>> c875e8ea82e2beee464e6b0ef4c5f07afd6edcd5
MIC_DEVICE = None              # sounddevice device id/name, None = default
ESP32_URL = None               # future use, e.g. "http://192.168.1.50/audio"
ESP32_SERIAL_PORT = None       # future use, e.g. "COM3"

# --- Band-Pass Filter Settings (Yara) ---
CUTOFF_FREQ_LOW = 300.0        # lower passband cutoff frequency (Hz)
CUTOFF_FREQ_HIGH = 1800.0      # upper passband cutoff frequency (Hz)
IIR_ORDER = 4                  # Butterworth filter order
FIR_TAPS = 501                 # odd number of taps gives an exact integer group delay: (FIR_TAPS - 1) // 2
COMPENSATE_FIR_DELAY = True   # shift FIR output left by group delay in filters.py (and tell analysis.py)

# --- Output, Playback & Report Settings (Abdullah) ---
OUTPUT_BASE_DIR = "outputs"    # base folder for timestamped run directories
PLAY_AUDIO = True              # play noisy -> IIR -> FIR audio sequentially
GENERATE_REPORT = True         # generate report_<timestamp>.pdf in the run folder
