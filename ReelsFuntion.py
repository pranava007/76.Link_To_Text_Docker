
import os, re, json, requests, instaloader
from moviepy.editor import VideoFileClip
import speech_recognition as sr
from openai import OpenAI

# ---------- Download Instagram Reel ----------

def download_reel(reel_url: str) -> str:
    if not isinstance(reel_url, str) or "instagram.com/reel/" not in reel_url:
        raise ValueError("Invalid Instagram Reel URL.")
    reel_url = reel_url.split("?")[0].rstrip("/")
    shortcode = reel_url.split("/")[-1] or reel_url.split("/")[-2]

    target_dir = "reels_download"
    os.makedirs(target_dir, exist_ok=True)

    loader = instaloader.Instaloader()
    post = instaloader.Post.from_shortcode(loader.context, shortcode)
    if not post.is_video:
        raise ValueError("The post is not a video.")

    video_url = post.video_url
    out_path = os.path.join(target_dir, f"{shortcode}.mp4")
    r = requests.get(video_url)
    r.raise_for_status()
    with open(out_path, "wb") as f:
        f.write(r.content)
    return out_path

# ---------- Video -> Audio ----------
def extract_audio_from_video(video_path: str, audio_path: str = "audio.wav") -> str:
    with VideoFileClip(video_path) as video:
        video.audio.write_audiofile(audio_path)
    return audio_path

# ---------- Speech to English text (Google Web Speech) ----------
def audio_to_English_text(audio_file_path: str) -> str:
    rec = sr.Recognizer()
    with sr.AudioFile(audio_file_path) as src:
        audio = rec.record(src)
    try:
        return rec.recognize_google(audio, language="en-US")
    except sr.UnknownValueError:
        return "Google Speech Recognition could not understand the audio"
    except sr.RequestError as e:
        return f"Could not request results from Google Speech Recognition service; {e}"
