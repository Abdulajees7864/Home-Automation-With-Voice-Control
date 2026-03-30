import streamlit as st
import sounddevice as sd
import numpy as np
from scipy.io.wavfile import write
import tempfile
import os
import wespeaker
import speech_recognition as sr

# -----------------------------------
# SETTINGS
# -----------------------------------
FS = 16000
RECORD_SECONDS = 4
REFERENCE_FILE = "reference.wav"
SIMILARITY_THRESHOLD = 0.92

st.set_page_config(page_title="Speaker Verification + Command STT", layout="wide")
st.title("🔐 Speaker Verification + Command Recognition")

# -----------------------------------
# RECORD AUDIO
# -----------------------------------
def record_audio(sec=RECORD_SECONDS):
    st.info(f"Recording {sec} seconds...")
    audio = sd.rec(int(sec * FS), samplerate=FS, channels=1, dtype='float32')
    sd.wait()
    audio = np.squeeze(audio)
    audio_i16 = np.int16(audio * 32767)

    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
    write(tmp.name, FS, audio_i16)
    return tmp.name

# -----------------------------------
# LOAD WESPEAKER MODEL
# -----------------------------------
@st.cache_resource
def load_model():
    return wespeaker.load_model("chinese")

model = load_model()

# -----------------------------------
# SPEAKER VERIFICATION
# -----------------------------------
def verify_speaker(test_wav, reference_wav):
    try:
        score = model.compute_similarity(test_wav, reference_wav)
        return score >= SIMILARITY_THRESHOLD, score
    except:
        return False, 0.0

# -----------------------------------
# SPEECH TO TEXT
# -----------------------------------
def wav_to_text(wav_path):
    r = sr.Recognizer()
    with sr.AudioFile(wav_path) as src:
        audio = r.record(src)
    try:
        return r.recognize_google(audio).lower()
    except:
        return ""

# -----------------------------------
# UI — RECORD REFERENCE
# -----------------------------------
st.subheader("🎙 Step 1: Record Reference Voice")

if st.button("📌 Record Reference Voice"):
    ref = record_audio()
    os.replace(ref, REFERENCE_FILE)
    st.success("Reference voice saved!")
    st.audio(REFERENCE_FILE)

if not os.path.exists(REFERENCE_FILE):
    st.warning("⚠ No reference voice recorded yet!")
else:
    st.success("Reference voice available!")

# -----------------------------------
# UI — VERIFY + COMMAND
# -----------------------------------
st.subheader("🎧 Step 2: Speak Command (Verification → STT)")

if st.button("🎤 Record Command"):
    if not os.path.exists(REFERENCE_FILE):
        st.error("❌ No reference voice found! Please record first.")
    else:
        # Record user's command
        test_audio = record_audio()
        st.audio(test_audio)

        # 1. Verify speaker first
        ok, score = verify_speaker(test_audio, REFERENCE_FILE)
        st.write(f"🔊 Similarity Score: **{score:.3f}**")

        if not ok:
            st.error("❌ Speaker NOT verified! Command rejected.")
        else:
            st.success("✅ Speaker Verified!")

            # 2. STT after verification
            cmd = wav_to_text(test_audio)

            if cmd:
                st.info(f"🗣 You said: **{cmd}**")
            else:
                st.error("⚠ Could not recognize command!")
