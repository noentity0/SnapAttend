import librosa
import numpy as np
import io
import streamlit as st

@st.cache_resource
def load_voice_encoder():
    from resemblyzer import VoiceEncoder

    return VoiceEncoder()


def preprocess_voice_wav(audio, source_sr):
    from resemblyzer import preprocess_wav

    return preprocess_wav(audio, source_sr=source_sr)

def get_voice_embedding(audio_bytes):
    try:
        encoder = load_voice_encoder()
        audio, sr = librosa.load(io.BytesIO(audio_bytes), sr=16000)  # sr -> sample rate
        wav = preprocess_voice_wav(audio, source_sr=sr)
        embedding = encoder.embed_utterance(wav)
        return embedding.tolist()
    except ModuleNotFoundError as e:
        st.error(f"Voice attendance dependency missing: {e.name}. Install requirements again.")
        return None
    except Exception as e:
        st.error('Voice recog error')
        return None

def identify_speaker(new_embedding,candidates_dict, threshold=0.65):
    if new_embedding is None or not candidates_dict:
        return None,0.0
    
    best_sid = None
    best_score= -1.0

    new_embedding = np.array(new_embedding)

    for sid, stored_embedding in candidates_dict.items():
        if stored_embedding:
            similarity = float(np.dot(new_embedding, np.array(stored_embedding)))
            if similarity>best_score:
                best_score = similarity
                best_sid = sid
        
    if best_score >= threshold:
        return best_sid,best_score

    return None,best_score


def process_bulk_audio(audio_bytes, candidates_dict, threshold=0.65):
    try:
        encoder = load_voice_encoder()

        audio, sr = librosa.load(io.BytesIO(audio_bytes),sr=16000)
        segments = librosa.effects.split(audio,top_db=30)

        identified_results = {}

        for start , end in segments:
            if(end-start)< sr *0.5:
                continue
            segment_audio = audio[start:end]
            wav = preprocess_voice_wav(segment_audio, source_sr=sr)
            embedding = encoder.embed_utterance(wav)

            sid,score = identify_speaker(embedding,candidates_dict,threshold)
            if sid is not None:
                if sid not in identified_results or score > identified_results[sid]:
                    identified_results[sid] = score
        
        return identified_results
    except ModuleNotFoundError as e:
        st.error(f"Voice attendance dependency missing: {e.name}. Install requirements again.")
        return {}
    except Exception as e:
        st.error("Bulk process error")
        return {}


# Backward-compatible aliases for earlier misspelled imports.
get_vocie_emedding = get_voice_embedding
process_bulk_auido = process_bulk_audio

