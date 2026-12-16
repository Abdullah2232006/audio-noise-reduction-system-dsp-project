> [!NOTE]
> **Purpose:** This file is for sharing Python programming concepts, syntax notes, and code examples that can help teammates understand and work on the project.
>
> Thank you for contributing your notes! Please feel free to upload images of handwritten notes, PDFs, or any other helpful resources to the [`notes/`](./) directory.

# Python Collections

There are four collection data types in the Python programming language:

- **List** is a collection which is ordered and changeable. Allows duplicate members.
- **Tuple** is a collection which is ordered and unchangeable. Allows duplicate members.
- **Set** is a collection which is unordered, unchangeable, and unindexed. No duplicate members.
- **Dictionary** is a collection which is ordered and changeable. No duplicate members.

## Tuple

**Resources:**
    - https://www.w3schools.com/python/python_tuples.asp

- A tuple is a collection which is ordered (have a defined order, not sorted), unchangeable and allow duplicate values.
- It is used to store collections of data
- From Python's perspective, tuples are defined as objects with the data type 'tuple'

### 1. Core Characteristics

- **Ordered**: Items stay in the exact sequence you define them and are accessed by zero-based index (`my_tuple[0]`).
- **Immutable**: Once created, you cannot add, remove, or modify elements. This protects fixed configuration data (like your audio sample rate or cutoff frequencies) from being accidentally overwritten mid-script.
- **Heterogeneous**: A single tuple can hold different data types at once (e.g., an integer sample rate paired with a massive NumPy array of audio samples).

### 2. Create a tuple

```python 
# Creating a tuple
filter_band = (300, 3400)  # (low_cutoff_hz, high_cutoff_hz)

# Accessing elements
low = filter_band[0]       # 300
high = filter_band[1]      # 3400

# Trying to modify it raises a TypeError
# filter_band[0] = 500     # ❌ Error! Tuples are immutable
```

```python 
# Be Careful
not_a_tuple = (44100)   # This is just an int
is_a_tuple = (44100,)   # This is a 1-element tuple
```

### 3. Tuple Unpacking (Essential for Audio Processing)

- **Returning multiple values (`return a, b`):** Whenever a Python function returns values separated by commas, it automatically packs them into a **tuple** (even without parentheses).

```python 
from scipy.io import wavfile

# Unpacking the returned tuple directly into two variables
fs, audio_signal = wavfile.read('noisy_speech.wav')
```

```python 
# For a stereo file with 44,100 samples, audio_signal.shape is (44100, 2)
num_samples, num_channels = audio_signal.shape
```


# Python Naming Conventions

- **Leading underscore (`_name`):** A Python convention meaning "private / internal helper"—signals that the function or variable (e.g., `_cfg`, `_design_iir_sos`) is only meant to be used inside its own file.
