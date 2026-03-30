# speaker_verification_titanet.py
import os
import numpy as np
from numpy.linalg import norm
import nemo.collections.asr as nemo_asr

# ---------------------------
# 1️⃣ Load TitaNet pre-trained model
# ---------------------------
print("Loading TitaNet model...")
model = nemo_asr.models.EncDecSpeakerLabelModel.from_pretrained("titanet_large")
print("Model loaded successfully!")

# ---------------------------
# 2️⃣ Function to compute embedding
# ---------------------------
def get_embedding(audio_file):
    """
    Returns the speaker embedding vector for a given audio file.
    """
    if not os.path.exists(audio_file):
        raise FileNotFoundError(f"Audio file not found: {audio_file}")
    embedding = model.get_embedding(audio_file)
    return embedding

# ---------------------------
# 3️⃣ Function to compute similarity
# ---------------------------
def cosine_similarity(vec1, vec2):
    """
    Returns cosine similarity between two vectors.
    """
    return np.dot(vec1, vec2) / (norm(vec1) * norm(vec2))

# ---------------------------
# 4️⃣ Main verification
# ---------------------------
if __name__ == "__main__":
    # Replace with your audio file paths
    audio_file_1 = "speaker1.wav"
    audio_file_2 = "speaker2.wav"

    # Compute embeddings
    emb1 = get_embedding(audio_file_1)
    emb2 = get_embedding(audio_file_2)

    # Compute similarity
    similarity = cosine_similarity(emb1, emb2)
    print(f"Speaker similarity: {similarity:.4f}")

    # Decide same or different speaker
    threshold = 0.75  # You can adjust this
    if similarity >= threshold:
        print("✅ Same speaker")
    else:
        print("❌ Different speakers")
