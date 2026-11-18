import time
from pathlib import Path
from typing import Optional, Tuple, Union
import cv2
import mss
import numpy as np
import pyautogui
from marco_utils import find_and_click_image

import pyautogui

# Ensure fail-safe is enabled for safety
pyautogui.FAILSAFE = True


def call_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    # Example: Open communications app or bring up dialer/Teams/Discord
    if not dry_run:
        pyautogui.hotkey("ctrl", "shift", "c")
    print("call_gesture_macro executed: Triggered communication shortcut")


def dislike_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    # Volume down
    if not dry_run:
        pyautogui.press("volumedown")
    print("dislike_gesture_macro executed: Decreased system volume")


def fist_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    # Play/Pause media toggle
    if not dry_run:
        pyautogui.press("playpause")
    print("fist_gesture_macro executed: Toggled media play/pause")


def four_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    # Switch virtual desktop right
    if not dry_run:
        pyautogui.hotkey("ctrl", "win", "right")
    print("four_gesture_macro executed: Switched virtual desktop")


def like_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    # Volume up
    if not dry_run:
        pyautogui.press("volumeup")
    print("like_gesture_macro executed: Increased system volume")


def mute_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    # Mute system audio
    if not dry_run:
        pyautogui.press("volumemute")
    print("mute_gesture_macro executed: Muted system audio")


def grabbing_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    # Grab / Click and hold simulation
    if not dry_run:
        pyautogui.mouseDown()
    print("grabbing_gesture_macro executed: Mouse down (grab)")


def grip_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    # Release grab
    if not dry_run:
        pyautogui.mouseUp()
    print("grip_gesture_macro executed: Mouse up (release)")


def ok_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    # Press Enter / Confirm
    if not dry_run:
        pyautogui.press("enter")
    print("ok_gesture_macro executed: Pressed Enter")


def one_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    # Alt+Tab to switch active window
    if not dry_run:
        pyautogui.hotkey("alt", "tab")
    print("one_gesture_macro executed: Switched window (Alt+Tab)")


def palm_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    # Show desktop / Minimize all windows
    if not dry_run:
        pyautogui.hotkey("win", "d")
    print("palm_gesture_macro executed: Showed desktop")


def peace_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    # Open Task Manager or Snip tool
    if not dry_run:
        pyautogui.hotkey("ctrl", "shift", "esc")
    print("peace_gesture_macro executed: Opened Task Manager")


def peace_inv_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    print("peace_inv_gesture_macro executed")


def rock_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    # Next media track
    if not dry_run:
        pyautogui.press("nexttrack")
    print("rock_gesture_macro executed: Skipped to next track")


def point_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    # Left click at current mouse position
    if not dry_run:
        pyautogui.click()
    print("point_gesture_macro executed: Triggered left click")


def pinkie_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    print("pinkie_gesture_macro executed")


def stop_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    # Stop media playback
    if not dry_run:
        pyautogui.press("stop")
    print("stop_gesture_macro executed: Stopped media")


def stop_inv_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    print("stop_inv_gesture_macro executed")


def three_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    # Open Task View
    if not dry_run:
        pyautogui.hotkey("win", "tab")
    print("three_gesture_macro executed: Opened Task View")


def three2_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    print("three2_gesture_macro executed")


def two_up_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    # Previous media track
    if not dry_run:
        pyautogui.press("prevtrack")
    print("two_up_gesture_macro executed: Previous track")


def two_up_inv_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    print("two_up_inv_gesture_macro executed")


def mid_finger_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    # Minimize active window
    if not dry_run:
        pyautogui.hotkey("win", "down")
    print("mid_finger_gesture_macro executed: Minimized active window")


def three3_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    print("three3_gesture_macro executed")


def gun_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    # Close active window (Alt+F4)
    if not dry_run:
        pyautogui.hotkey("alt", "f4")
    print("gun_gesture_macro executed: Closed active window")


def thumb_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    # Browser back or volume up secondary
    if not dry_run:
        pyautogui.press("volumeup")
    print("thumb_gesture_macro executed: Volume Up")


def index_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    print("index_gesture_macro executed")


def thumb_index2_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    print("thumb_index2_gesture_macro executed")


def holy_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    print("holy_gesture_macro executed")


def timeout_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    # Lock computer screen (Win + L)
    if not dry_run:
        pyautogui.hotkey("win", "l")
    print("timeout_gesture_macro executed: Locked workstation")


def take_photo_gesture_macro(monitor_index: int = 1, confidence: float = 0.8, dry_run: bool = False):
    if not dry_run:
        pyautogui.screenshot("desktop_screenshot.png")
    print("take_photo_gesture_macro executed: Took screenshot")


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


def execute_gesture(gesture, dry_run=False):
    macro = CLASS_MACROS.get(gesture, GESTURE_MACROS.get(gesture))
    if macro is None:
        return False
    macro(dry_run=dry_run)  # Pass dry_run into the macro function
    return True
