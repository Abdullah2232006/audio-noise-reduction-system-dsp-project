#####################################################################################################
# Purpose: Entry point of the Audio Noise Reduction System application.
# This is like the `App` class (with `public static void main(String[] args)`) in Java:
#
# Helpful project docs:
# - Read `README.md` to understand the repository structure and file purposes.
# - Read `docs/project_specifications.md` to understand the project architecture.
# - Read `CONTRIBUTION.md` before contributing to the project.
#####################################################################################################


# Project configuration and internal modules
import config
from src import filters, inputs, output, plotting

# Third-party dependencies (listed in requirements.txt).
import numpy as np
import scipy.signal as signal
import matplotlib.pyplot as plt
import soundfile as sf
import sounddevice as sd
from fpdf import FPDF


print("Hello, World!")