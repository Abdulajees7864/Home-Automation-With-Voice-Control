import streamlit as st
import sounddevice as sd
import numpy as np
import wavio
import wespeaker
import tempfile

# Initialize model
model = wespeaker.load_model('chinese')

fs = 16000  # Sampling rate
duration = 5  # Seconds to record

def record_audio(duration=5):
    with st.spinner(f"Recording for {duration} seconds..."):
        audio = sd.rec(int(duration * fs), samplerate=fs, channels=1, dtype='float32')
        sd.wait()
        audio = np.squeeze(audio)
        audio_int16 = np.int16(audio * 32767)

        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
        wavio.write(temp_file.name, audio_int16, fs, sampwidth=2)
        return temp_file.name

# Page setup
st.set_page_config(page_title="Live Speaker Verification", layout="wide")

st.title("🎤 Live Speaker Verification", anchor=False)
st.markdown("Compare two speakers using live microphone input and get similarity score.")

# Initialize session state
if 'speaker1' not in st.session_state:
    st.session_state.speaker1 = None
if 'speaker2' not in st.session_state:
    st.session_state.speaker2 = None

# Layout with columns
col1, col2 = st.columns(2)

with col1:
    st.header("Speaker 1")
    if st.button("Record Speaker 1", disabled=st.session_state.speaker1 is not None):
        st.session_state.speaker1 = record_audio(duration)
        st.success("✅ Speaker 1 recorded!")
    if st.session_state.speaker1:
        st.audio(st.session_state.speaker1, format="audio/wav")

with col2:
    st.header("Speaker 2")
    if st.button("Record Speaker 2", disabled=st.session_state.speaker1 is None):
        st.session_state.speaker2 = record_audio(duration)
        st.success("✅ Speaker 2 recorded!")
    if st.session_state.speaker2:
        st.audio(st.session_state.speaker2, format="audio/wav")

# Similarity threshold slider
threshold = st.slider("Match Threshold", 0.5, 1.0, 0.94, 0.01)

# Compare speakers and show results
if st.session_state.speaker1 and st.session_state.speaker2:
    similarity = model.compute_similarity(st.session_state.speaker1, st.session_state.speaker2)
    
    st.markdown("---")
    st.subheader("🎯 Similarity Result")
    
    col3, col4 = st.columns([1, 2])
    with col3:
        st.metric(label="Similarity Score", value=f"{similarity:.4f}")
    with col4:
        if similarity > threshold:
            st.success("✅ Speakers Match")
        else:
            st.error("❌ Speakers Do Not Match")
