import sounddevice as sd
import numpy as np
import wavio
import os

# -----------------------------
# CONFIGURATION
# -----------------------------
fs = 16000           # Sample rate (16 kHz)
duration = 5         # Recording duration in seconds
reference_file = "my_reference.wav"  # File to save reference voice

# -----------------------------
# RECORD REFERENCE VOICE
# -----------------------------
print("📢 Recording your reference voice...")
print(f"Please speak a short phrase clearly for {duration} seconds.")

# Record audio from microphone
audio = sd.rec(int(duration * fs), samplerate=fs, channels=1, dtype='float32')
sd.wait()

# Convert audio to int16 format for WAV
audio = np.squeeze(audio)
audio_int16 = np.int16(audio * 32767)

# Save as WAV file
wavio.write(reference_file, audio_int16, fs, sampwidth=2)

print(f"✅ Reference voice saved as '{reference_file}'")
print("You can now use this WAV file for speaker verification in your system.")
