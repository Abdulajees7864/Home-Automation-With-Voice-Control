import streamlit as st
import sounddevice as sd
import numpy as np
import wavio
import tempfile
import wespeaker
import speech_recognition as sr
import os

# -----------------------------
# CONFIGURATION
# -----------------------------
fs = 16000
record_duration = 5
similarity_threshold = 0.94

# -----------------------------
# REFERENCE VOICE FILE
# -----------------------------
reference_file = "my_reference.wav"

st.set_page_config(page_title="Home Automation Voice Control", layout="wide")
st.title("🏠 Home Automation with Speaker Verification")
st.write("Record your reference voice first, then control devices with your voice.")

# Record reference voice if it doesn't exist
if not os.path.exists(reference_file):
    st.info("No reference voice found. Please record your reference voice.")
    if st.button("Record Reference Voice"):
        st.write("Recording your reference voice...")
        audio = sd.rec(int(record_duration * fs), samplerate=fs, channels=1, dtype='float32')
        sd.wait()
        audio = np.squeeze(audio)
        audio_int16 = np.int16(audio * 32767)
        wavio.write(reference_file, audio_int16, fs, sampwidth=2)
        st.success("Reference voice saved!")
else:
    st.success("Reference voice found. Ready to record commands.")

# -----------------------------
# LOAD MODEL
# -----------------------------
@st.cache_resource
def load_model():
    model = wespeaker.load_model('chinese')
    return model

model = load_model()

# Authorized user database (just store file paths)
authorized_users = {}
if os.path.exists(reference_file):
    authorized_users["Me"] = reference_file

# -----------------------------
# UTILITY FUNCTIONS
# -----------------------------
def record_audio(duration=5):
    st.info(f"Recording for {duration} seconds...")
    audio = sd.rec(int(duration * fs), samplerate=fs, channels=1, dtype='float32')
    sd.wait()
    audio = np.squeeze(audio)
    audio_int16 = np.int16(audio * 32767)
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
    wavio.write(temp_file.name, audio_int16, fs, sampwidth=2)
    return temp_file.name

def verify_speaker(audio_file):
    max_similarity = 0
    recognized_user = "Unknown"
    
    for user, ref_file in authorized_users.items():
        # ✅ Use audio file paths, not embeddings
        sim = model.compute_similarity(audio_file, ref_file)
        if sim > max_similarity:
            max_similarity = sim
            recognized_user = user
    
    if max_similarity >= similarity_threshold:
        return recognized_user, max_similarity
    else:
        return "Unknown", max_similarity

def speech_to_text(audio_file):
    r = sr.Recognizer()
    with sr.AudioFile(audio_file) as source:
        audio = r.record(source)
    try:
        text = r.recognize_google(audio)
        return text.lower()
    except Exception:
        return ""

def execute_command(command_text, user):
    if user == "Unknown":
        return "⚠️ Unauthorized user. Command ignored!"
    if "turn on the light" in command_text:
        return f"💡 Lights turned ON for {user}"
    elif "turn off the light" in command_text:
        return f"💡 Lights turned OFF for {user}"
    elif "set thermostat" in command_text:
        return f"🌡️ Thermostat adjusted for {user}"
    else:
        return f"⚠️ Command not recognized: {command_text}"

# -----------------------------
# STREAMLIT UI
# -----------------------------
if st.button("🎤 Record Command"):
    if not os.path.exists(reference_file):
        st.warning("Please record reference voice first!")
    else:
        audio_file = record_audio(record_duration)
        user, similarity = verify_speaker(audio_file)
        command_text = speech_to_text(audio_file)
        result = execute_command(command_text, user)

        st.write(f"**Recognized User:** {user}")
        st.write(f"**Similarity Score:** {similarity:.4f}")
        st.write(f"**Command:** {command_text}")
        st.success(result)
        st.audio(audio_file, format="audio/wav")
