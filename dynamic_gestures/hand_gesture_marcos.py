import time
from pathlib import Path
from typing import Optional, Tuple, Union
import cv2
import mss
import numpy as np
import pyautogui
from marco_utils import find_and_click_image, open_websites, focus_monitor
import keyboard
import pyautogui
import threading
import voice_tab_macro as voice_tab_macro

# Ensure fail-safe is enabled for safety
pyautogui.FAILSAFE = True
_gesture_execution_lock = threading.Lock()

def call_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    print("call_gesture_macro executed: Triggered communication shortcut")
    # Example: Open communications app or bring up dialer/Teams/Discord
    if not dry_run:
        pyautogui.hotkey("ctrl", "shift", "c")


def dislike_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    # print("dislike_gesture_macro executed: Decreased system volume")
    print("dislike_gesture_macro executed: Move Mouse Down")
    # Volume down
    if not dry_run:
        pyautogui.move(0, 400, duration=0.5)
        # pyautogui.press("volumedown")


def fist_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    # print("fist_gesture_macro executed: Toggled media play/pause")
    print("fist_gesture_macro executed: Click")
    # Play/Pause media toggle
    if not dry_run:
        pyautogui.click()
        # pyautogui.press("playpause")


def four_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    print("four_gesture_macro executed: Switched virtual desktop")
    # Switch virtual desktop right
    if not dry_run:
        find_and_click_image("images/ad.png", monitor_index=monitor_index, confidence=confidence)

        # pyautogui.hotkey("ctrl", "win", "right")


def like_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    print("like_gesture_macro executed: Increased system volume")
    # Volume up
    if not dry_run:

        # pyautogui.move(0, -100, duration=0.5)
        # pyautogui.press("volumeup")
        if getattr(voice_tab_macro, "_is_recording", False):
            return
        voice_tab_macro.start_recording()


def mute_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    # Mute system audio
    if not dry_run:
        pyautogui.press("volumemute")

    print("mute_gesture_macro executed: Muted system audio")


def grabbing_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    print("grabbing_gesture_macro executed: Mouse down (grab)")
    # Grab / Click and hold simulation
    if not dry_run:
        pyautogui.mouseDown()


def grip_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    print("grip_gesture_macro executed: Mouse up (release)")
    # Release grab
    if not dry_run:
        pyautogui.mouseUp()


def ok_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    print("ok_gesture_macro executed: Pressed Enter")
    # Press Enter / Confirm
    if not dry_run:
        # pyautogui.press("enter")
        pyautogui.click()


def one_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    print("one_gesture_macro executed: Switched window (Alt+Tab)")
    # Alt+Tab to switch active window
    if not dry_run:
        pyautogui.hotkey("alt", "tab")


def palm_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    print("palm_gesture_macro executed: Showed desktop")
    # Show desktop / Minimize all windows
    if not dry_run:
        open_websites(["https://www.youtube.com/feed/subscriptions"], incognito=True)
        # pyautogui.hotkey("win", "d")


def peace_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    print("peace_gesture_macro executed: Opened Task Manager")
    # Open Task Manager or Snip tool
    if not dry_run:
        pyautogui.hotkey("ctrl", "shift", "esc")


def peace_inv_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    print("peace_inv_gesture_macro executed")
    if not dry_run:
        find_and_click_image("images/youtubesearch.png", monitor_index=monitor_index, confidence=confidence)


def rock_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    # print("rock_gesture_macro executed: Skipped to next track")
    print("rock_gesture_macro executed: me at the zoo")
    # Next media track
    if not dry_run:
        # pyautogui.press("nexttrack")
        # pyautogui.hotkey("ctrl", "shift", "n")
        # keyboard.write("me at the zoo")
        if not getattr(voice_tab_macro, "_is_recording", False):
            return
        voice_tab_macro.stop_recording()


def point_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    print("point_gesture_macro executed: Triggered left click")
    # Left click at current mouse position
    if not dry_run:
        pyautogui.click()


def pinkie_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    print("pinkie_gesture_macro executed: Enter")
    # print("pinkie_gesture_macro executed")
    # find_and_click_image()
    if not dry_run:
        # pyautogui.hotkey("ctrl", "t")
        pyautogui.hotkey("enter")


def stop_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    print("stop_gesture_macro executed: Play/Pause media")
    # Stop media playback
    if not dry_run:
        # open_websites(["https://www.youtube.com/feed/subscriptions"], incognito=True)
        pyautogui.press("playpause")


def stop_inv_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    print("stop_inv_gesture_macro executed")
    if not dry_run:
        keyboard.write("me at the zoo")


def three_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    print("three_gesture_macro executed: Opened Task View")
    # Open Task View
    if not dry_run:
        open_websites(["https://www.youtube.com/feed/subscriptions"])
        # pyautogui.hotkey("win", "tab")


def three2_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    print("three2_gesture_macro executed: desktop_screenshot")
    if not dry_run:
        pyautogui.screenshot("desktop_screenshot.png")


def two_up_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    # print("two_up_gesture_macro executed: Previous track")
    print("two_up_gesture_macro executed: Move Left")
    # Previous media track
    if not dry_run:
        pyautogui.move(-100, 0, duration=0.5)
        # pyautogui.press("prevtrack")


def two_up_inv_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    print("two_up_inv_gesture_macro executed: Move Right")
    if not dry_run:
        pyautogui.move(0, -100, duration=0.5)


def mid_finger_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    print("mid_finger_gesture_macro executed: Minimized active window")
    # Minimize active window
    if not dry_run:
        pyautogui.hotkey("win", "down")


def three3_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    print("three3_gesture_macro executed")
    if not dry_run:
        open_websites(["https://www.youtube.com/feed/subscriptions"], incognito=True)
        # keyboard.write("https://www.youtube.com/feed/subscriptions")


def gun_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    print("gun_gesture_macro executed: focus_monitor")
    # Close active window (Alt+F4)
    # if not dry_run:
    # focus_monitor(monitor_index=monitor_index, click=True)
    # pyautogui.hotkey("alt", "f4")


def thumb_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    print("thumb_gesture_macro executed: Volume Up")
    # Browser back or volume up secondary
    if not dry_run:
        focus_monitor(monitor_index=monitor_index, click=True)
        # pyautogui.press("volumeup")


def index_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    print("index_gesture_macro executed")


def thumb_index2_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    print("thumb_index2_gesture_macro executed")


def holy_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    print("holy_gesture_macro executed")
    if not dry_run:
        find_and_click_image("images/jesus.png", monitor_index=monitor_index, confidence=confidence)


def timeout_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    print("timeout_gesture_macro executed: Locked workstation")
    # Lock computer screen (Win + L)
    if not dry_run:
        pyautogui.hotkey("win", "l")


def take_photo_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    print("take_photo_gesture_macro executed: Took screenshot")
    if not dry_run:
        pyautogui.screenshot("desktop_screenshot.png")


def xsign_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    print("xsign_gesture_macro executed")


def heart_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    print("heart_gesture_macro executed")


def heart2_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    print("heart2_gesture_macro executed")


GESTURE_MACROS = {
    name[: -len("_gesture_macro")]: macro
    for name, macro in globals().copy().items()
    if name.endswith("_gesture_macro") and callable(macro)
}

GESTURE_MACRO_ALIASES = {
    "index": ("one_left", "one_right", "one_down"),
    "thumb": ("thumb_left", "thumb_right", "thumb_down"),
    "thumb_index2": ("thumb_index",),
    "peace_inv": ("peace_inverted",),
    "pinkie": ("little_finger",),
    "mid_finger": ("middle_finger",),
    "stop_inv": ("stop_inverted",),
    "gun": ("three_gun",),
    "two_up_inv": ("two_up_inverted",),
}

CLASS_MACROS = {
    class_name: GESTURE_MACROS[macro_name]
    for macro_name, class_names in GESTURE_MACRO_ALIASES.items()
    for class_name in class_names
}

REPEATABLE_GESTURES = {"dislike", "two_up", "two_up_inverted"}


def execute_gesture(gesture, dry_run=False):
    macro = CLASS_MACROS.get(gesture, GESTURE_MACROS.get(gesture))
    if macro is None:
        return False

    if not _gesture_execution_lock.acquire(blocking=False):
        return False

    def run_macro():
        try:
            macro(monitor_index=1, confidence=0.8, dry_run=dry_run)
        finally:
            _gesture_execution_lock.release()

    thread = threading.Thread(
        target=run_macro,
        daemon=True,
    )
    try:
        thread.start()
    except Exception:
        _gesture_execution_lock.release()
        raise
    return True
