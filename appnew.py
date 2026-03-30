import streamlit as st
import sounddevice as sd
import numpy as np
import wavio
import wespeaker
import tempfile

# Initialize model
model = wespeaker.load_model('chinese')

fs = 16000  # sampling rate
duration = 5  # seconds to record

def record_audio(duration=5):
    st.info(f"Recording for {duration} seconds...")
    audio = sd.rec(int(duration * fs), samplerate=fs, channels=1, dtype='float32')
    sd.wait()
    audio = np.squeeze(audio)
    audio_int16 = np.int16(audio * 32767)

    # Save to temporary file
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
    wavio.write(temp_file.name, audio_int16, fs, sampwidth=2)
    return temp_file.name

# Streamlit UI
st.title("Live Speaker Verification")

if 'speaker1' not in st.session_state:
    st.session_state.speaker1 = None
if 'speaker2' not in st.session_state:
    st.session_state.speaker2 = None

# Record Speaker 1
if st.button("Record Speaker 1"):
    st.session_state.speaker1 = record_audio(duration)
    st.success("Speaker 1 recorded!")

# Record Speaker 2
if st.button("Record Speaker 2"):
    st.session_state.speaker2 = record_audio(duration)
    st.success("Speaker 2 recorded!")

# Compare speakers
if st.session_state.speaker1 and st.session_state.speaker2:
    similarity = model.compute_similarity(st.session_state.speaker1, st.session_state.speaker2)
    st.write(f"Similarity Score: {similarity:.4f}")
    if similarity > 0.90:  # Adjust threshold as needed
        st.success("✅ Speakers Match")
    else:
        st.error("❌ Speakers Do Not Match")
