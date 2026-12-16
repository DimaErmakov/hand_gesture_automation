import io
import os
import re
import time
import threading
import numpy as np
import pyautogui
import requests
import sounddevice as sd
from pynput import keyboard
from scipy.io.wavfile import write

pyautogui.FAILSAFE = True

# --- Configuration ---
BASE_URL = os.getenv("VOICESTUDIO_BASE_URL", "http://127.0.0.1:3900")
API_URL = f"{BASE_URL}/v1/audio/transcriptions"
API_KEY = os.getenv("OMNIVOICE_API_KEY", os.getenv("VOICESTUDIO_API_KEY", "")).strip()
WHISPER_MODEL = os.getenv("VOICESTUDIO_WHISPER_MODEL", "Systran/faster-whisper-base").strip()

SAMPLE_RATE = 16000
SILENCE_THRESHOLD = 0.002
MIN_RECORD_SECONDS = 0.25
COOLDOWN_SECONDS = 1.5
TYPE_INTERVAL = 0.01
READ_TIMEOUT = 120

_lock = threading.Lock()
_is_recording = False
_recorded_frames: list[np.ndarray] = []
_stream: sd.InputStream | None = None
_last_typed_phrase = ""
_last_typed_time = 0.0


def build_headers() -> dict[str, str]:
    headers: dict[str, str] = {}
    if API_KEY:
        headers["Authorization"] = f"Bearer {API_KEY}"
    return headers


def extract_words(text: str) -> list[str]:
    return re.findall(r"[a-z0-9']+", text.lower())


def is_silent(audio_data: np.ndarray, threshold: float = SILENCE_THRESHOLD) -> bool:
    if audio_data.size == 0:
        return True
    rms = float(np.sqrt(np.mean(audio_data ** 2)))
    return rms < threshold


def transcribe_samples(samples: np.ndarray, fs: int = SAMPLE_RATE) -> str:
    pcm_data = np.int16(np.clip(samples, -1.0, 1.0) * 32767)
    wav_buffer = io.BytesIO()
    write(wav_buffer, fs, pcm_data)
    wav_buffer.seek(0)

    files = {"file": ("clip.wav", wav_buffer, "audio/wav")}
    data = {"model": WHISPER_MODEL} if WHISPER_MODEL else {}

    try:
        resp = requests.post(
            API_URL,
            headers=build_headers(),
            files=files,
            data=data,
            timeout=READ_TIMEOUT,
        )
        resp.raise_for_status()
        return resp.json().get("text", "").strip()
    except requests.exceptions.RequestException as e:
        print(f"[Request Error] {e}")
        return ""


def _handle_transcript(text: str):
    global _last_typed_phrase, _last_typed_time
    cleaned = " ".join(text.strip().split())
    if not cleaned:
        print("[Info] Transcription returned empty text.")
        return

    words = extract_words(cleaned)
    print(f"[Detected Words] {words} | Text: '{cleaned}'")

    now = time.monotonic()
    if cleaned == _last_typed_phrase and (now - _last_typed_time) < COOLDOWN_SECONDS:
        return

    _last_typed_phrase = cleaned
    _last_typed_time = now

    print(f"[Typing] {cleaned}")
    pyautogui.write(cleaned, interval=TYPE_INTERVAL)


_is_transcribing = False


def is_transcribing() -> bool:
    with _lock:
        return _is_transcribing


def _transcribe_worker(samples: np.ndarray):
    global _is_transcribing
    if is_silent(samples):
        print("[Info] Skipped silent clip.")
        return

    with _lock:
        _is_transcribing = True
    try:
        text = transcribe_samples(samples)
        _handle_transcript(text)
    finally:
        with _lock:
            _is_transcribing = False

# def _transcribe_worker(samples: np.ndarray):
#     if is_silent(samples):
#         print("[Info] Skipped silent clip.")
#         return
#     text = transcribe_samples(samples)
#     _handle_transcript(text)


def _audio_callback(indata, frames, time_info, status):
    if status:
        print(f"[Audio Status] {status}")
    with _lock:
        if _is_recording:
            _recorded_frames.append(indata.copy())


def start_recording():
    global _is_recording, _recorded_frames, _stream
    with _lock:
        if _is_recording:
            return
        _recorded_frames = []
        _is_recording = True
        if _stream is None:
            _stream = sd.InputStream(
                samplerate=SAMPLE_RATE,
                channels=1,
                dtype="float32",
                callback=_audio_callback,
            )
            _stream.start()

    print("[Recording] Backtick held down...")


def stop_recording():
    global _is_recording, _recorded_frames
    with _lock:
        if not _is_recording:
            return
        _is_recording = False
        frames = list(_recorded_frames)
        _recorded_frames.clear()

    print("[Recording] Backtick released.")
    if not frames:
        return

    samples = np.concatenate(frames, axis=0).flatten()
    duration = len(samples) / SAMPLE_RATE
    if duration < MIN_RECORD_SECONDS:
        print(f"[Info] Clip too short ({duration:.2f}s).")
        return

    threading.Thread(target=_transcribe_worker, args=(samples,), daemon=True).start()


def is_backtick_key(key) -> bool:
    try:
        if isinstance(key, keyboard.KeyCode) and key.char == "`":
            return True
    except AttributeError:
        pass
    return False


def on_press(key):
    if is_backtick_key(key):
        start_recording()


def on_release(key):
    if is_backtick_key(key):
        stop_recording()


if __name__ == "__main__":
    if not API_KEY:
        print("[Warning] OMNIVOICE_API_KEY is not set in this shell.")
    print(f"Hold backtick (`) to record & type via '{WHISPER_MODEL}'. (Ctrl+C to quit)")
    listener = keyboard.Listener(on_press=on_press, on_release=on_release)
    listener.start()
    try:
        while True:
            time.sleep(0.1)
    except KeyboardInterrupt:
        print("\nStopping...")
    finally:
        listener.stop()
        with _lock:
            _is_recording = False
        if _stream is not None:
            _stream.stop()
            _stream.close()
        print("Stopped.")