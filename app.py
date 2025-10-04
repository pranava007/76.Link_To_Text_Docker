import streamlit as st
import os
import requests


from ReelsFuntion import (
    download_reel,
    extract_audio_from_video,
    audio_to_English_text,
)

def append_to_sheet(video_link: str, text: str) -> dict:
    payload = {"videoLink": video_link.strip(), "text": text}
    r = requests.post("", json=payload, timeout=30)
    r.raise_for_status()
    return r.json()


st.title("🎥 Instagram Reel → Audio → English Transcriber")

# Step 1: Input Instagram Reel link
reel_url = st.text_input("Enter Instagram Reel URL:")

if st.button("Download Reel"):
    if reel_url:
        with st.spinner("Downloading reel..."):
            try:
                video_file = download_reel(reel_url)
                st.success(f"Reel downloaded: {video_file}")
                st.video(video_file)
                st.session_state["video_file"] = video_file
            except Exception as e:
                st.error(f"Error: {e}")
    else:
        st.warning("Please enter a valid reel URL.")

# Step 2: Extract audio
if "video_file" in st.session_state and st.button("Extract Audio"):
    with st.spinner("Extracting audio..."):
        audio_file = extract_audio_from_video(st.session_state["video_file"])
        st.audio(audio_file)
        st.session_state["audio_file"] = audio_file
    st.success("Audio extracted!")

# Step 3: English Transcription
if "audio_file" in st.session_state and st.button("Transcribe (English)"):
    with st.spinner("Transcribing with Google Speech API..."):
        english_text = audio_to_English_text(st.session_state["audio_file"])
        st.text_area("English Transcription:", english_text, height=150)
        st.session_state["english_text"] = english_text

        if reel_url:
            try:
                resp = append_to_sheet(reel_url, english_text)
                st.success(f"Saved to Google Sheet (S.No: {resp.get('serial')})")
            except Exception as e:
                st.error(f"Google Sheet append failed: {e}")
        else:
            st.warning("Enter the Reel URL to save it to Google Sheet.")
   