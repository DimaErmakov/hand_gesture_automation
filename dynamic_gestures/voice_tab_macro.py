import io
import os
import re
import time
import threading
import requests
import numpy as np
import pyautogui
import sounddevice as sd
from pynput import keyboard
from scipy.io.wavfile import write

pyautogui.FAILSAFE = True

# --- Configuration ---
BASE_URL = os.getenv("VOICESTUDIO_BASE_URL", "http://127.0.0.1:3900")
API_URL = f"{BASE_URL}/v1/audio/transcriptions"
API_KEY = os.getenv("OMNIVOICE_API_KEY", "").strip()

SAMPLE_RATE = 16000
SILENCE_THRESHOLD = 0.005  # Minimum RMS level to treat a hold as non-empty speech
MIN_RECORD_SECONDS = 0.25  # Ignore accidental ultra-short taps
COOLDOWN_SECONDS = 1.5     # Prevents accidental duplicate triggers
READ_TIMEOUT = 120         # Higher timeout for CPU model loading / inference

_recording_lock = threading.Lock()
_is_recording = False
_audio_frames: list[np.ndarray] = []
_stream: sd.InputStream | None = None
_last_triggered = 0.0


def _audio_callback(indata, frames, time_info, status):
    """Appends incoming microphone samples while backtick is held down."""
    if status:
        print(f"[Audio Status] {status}")
    with _recording_lock:
        if _is_recording:
            _audio_frames.append(indata.copy())


def start_recording():
    """Starts streaming microphone input when backtick is pressed."""
    global _is_recording, _audio_frames, _stream
    with _recording_lock:
        if _is_recording:
            return
        _audio_frames = []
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


def stop_recording() -> np.ndarray | None:
    """Stops recording when backtick is released and returns captured samples."""
    global _is_recording, _audio_frames
    with _recording_lock:
        if not _is_recording:
            return None
        _is_recording = False
        frames_copy = list(_audio_frames)
        _audio_frames = []

    if not frames_copy:
        print("[Recording] Released (no audio frames captured).")
        return None

    samples = np.concatenate(frames_copy, axis=0).flatten()
    duration = len(samples) / SAMPLE_RATE
    print(f"[Recording] Released ({duration:.2f}s captured). Transcribing...")
    if duration < MIN_RECORD_SECONDS:
        print("[Skipped] Too short.")
        return None
    return samples


def is_silent(audio_data: np.ndarray, threshold: float = SILENCE_THRESHOLD) -> bool:
    """Checks if captured audio is essentially silence."""
    rms = float(np.sqrt(np.mean(audio_data ** 2)))
    return rms < threshold


def transcribe_audio(audio_data: np.ndarray, fs: int = SAMPLE_RATE) -> str:
    """Sends captured WAV audio to VoiceStudio's local transcription endpoint."""
    pcm_data = np.int16(np.clip(audio_data, -1.0, 1.0) * 32767)
    wav_buffer = io.BytesIO()
    write(wav_buffer, fs, pcm_data)
    wav_buffer.seek(0)

    headers = {}
    if API_KEY:
        headers["Authorization"] = f"Bearer {API_KEY}"

    files = {"file": ("command.wav", wav_buffer, "audio/wav")}
    data = {"model": "whisper-1"}

    try:
        response = requests.post(
            API_URL,
            headers=headers,
            files=files,
            data=data,
            timeout=READ_TIMEOUT,
        )
        if response.status_code == 409:
            print(f"[409 Detail] {response.text}")
            return ""
        response.raise_for_status()
        return response.json().get("text", "").strip()
    except requests.exceptions.RequestException as e:
        print(f"[Request Error] {e}")
        return ""


def extract_words(text: str) -> list[str]:
    """Extracts cleaned word tokens from transcribed text."""
    return re.findall(r"[a-z0-9']+", text.lower())


def open_new_tab():
    """Executes Ctrl+T to open a new browser/app tab."""
    pyautogui.hotkey("ctrl", "t")
    print("[Macro Executed] Ctrl+T (opened new tab)")


def process_audio(samples: np.ndarray):
    """Runs silence check, transcription, word logging, and macro matching."""
    global _last_triggered
    if is_silent(samples):
        print("[Skipped] Audio was silent.")
        return

    transcript = transcribe_audio(samples)
    if not transcript:
        print("[No Transcript]")
        return

    words = extract_words(transcript)
    cleaned_phrase = " ".join(words)
    print(f"Transcript: '{transcript}' | Words: {words}")

    now = time.monotonic()
    if "open tab" in cleaned_phrase and (now - _last_triggered) >= COOLDOWN_SECONDS:
        open_new_tab()
        _last_triggered = now


def is_backtick_key(key) -> bool:
    """Matches backtick (`) across character keys and keycodes."""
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
        samples = stop_recording()
        if samples is not None:
            threading.Thread(target=process_audio, args=(samples,), daemon=True).start()


if __name__ == "__main__":
    print("Hold backtick (`) to record, release to transcribe & check for 'open tab'. (Ctrl+C to quit)")
    listener = keyboard.Listener(on_press=on_press, on_release=on_release)
    listener.start()

    try:
        while True:
            time.sleep(0.1)
    except KeyboardInterrupt:
        print("\nStopping...")
    finally:
        listener.stop()
        with _recording_lock:
            _is_recording = False
        if _stream is not None:
            _stream.stop()
            _stream.close()
        print("Stopped.")