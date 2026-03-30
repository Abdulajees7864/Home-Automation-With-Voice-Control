import wespeaker
import sounddevice as sd
import numpy as np
import wavio  # To save temporary WAV files

# Parameters
duration = 5  # seconds to record
fs = 16000    # sampling rate

def record_audio(filename, duration=5, fs=16000):
    print(f"Recording for {duration} seconds...")
    audio = sd.rec(int(duration * fs), samplerate=fs, channels=1, dtype='float32')
    sd.wait()
    audio = np.squeeze(audio)
    # Convert float32 to int16 for WAV
    audio_int16 = np.int16(audio * 32767)
    wavio.write(filename, audio_int16, fs, sampwidth=2)
    print(f"Saved recording to {filename}")

# Load model
model = wespeaker.load_model('chinese')

# Record first speaker
record_audio('live_audio1.wav', duration, fs)

# Record second speaker
record_audio('live_audio2.wav', duration, fs)

# Extract embeddings
embedding1 = model.extract_embedding('live_audio1.wav')
embedding2 = model.extract_embedding('live_audio2.wav')

# Compute similarity
similarity = model.compute_similarity('live_audio1.wav', 'live_audio2.wav')
print("Similarity score:", similarity)
