import time
from pathlib import Path
from typing import Optional, Tuple, Union
import cv2
import mss
import numpy as np
import pyautogui
from marco_utils import find_and_click_image


def call_gesture_macro(monitor_index: int = 1, confidence: float = 0.8):
    print("call_gesture_macro executed")


def dislike_gesture_macro(monitor_index: int = 1, confidence: float = 0.8):
    print("dislike_gesture_macro executed")


def fist_gesture_macro(monitor_index: int = 1, confidence: float = 0.8):
    print("fist_gesture_macro executed")


def four_gesture_macro(monitor_index: int = 1, confidence: float = 0.8):
    print("four_gesture_macro executed")


def like_gesture_macro(monitor_index: int = 1, confidence: float = 0.8):
    print("like_gesture_macro executed")


def mute_gesture_macro(monitor_index: int = 1, confidence: float = 0.8):
    print("mute_gesture_macro executed")


def grabbing_gesture_macro(monitor_index: int = 1, confidence: float = 0.8):
    print("grabbing_gesture_macro executed")


def grip_gesture_macro(monitor_index: int = 1, confidence: float = 0.8):
    print("grip_gesture_macro executed")


def ok_gesture_macro(monitor_index: int = 1, confidence: float = 0.8):
    print("ok_gesture_macro executed")


def one_gesture_macro(monitor_index: int = 1, confidence: float = 0.8):
    print("one_gesture_macro executed")


def palm_gesture_macro(monitor_index: int = 1, confidence: float = 0.8):
    print("palm_gesture_macro executed")


def peace_gesture_macro(monitor_index: int = 1, confidence: float = 0.8):
    print("peace_gesture_macro executed")


def peace_inv_gesture_macro(monitor_index: int = 1, confidence: float = 0.8):
    print("peace_inv_gesture_macro executed")


def rock_gesture_macro(monitor_index: int = 1, confidence: float = 0.8):
    print("rock_gesture_macro executed")


def point_gesture_macro(monitor_index: int = 1, confidence: float = 0.8):
    print("point_gesture_macro executed")


def pinkie_gesture_macro(monitor_index: int = 1, confidence: float = 0.8):
    print("pinkie_gesture_macro executed")


def stop_gesture_macro(monitor_index: int = 1, confidence: float = 0.8):
    print("stop_gesture_macro executed")


def stop_inv_gesture_macro(monitor_index: int = 1, confidence: float = 0.8):
    print("stop_inv_gesture_macro executed")


def three_gesture_macro(monitor_index: int = 1, confidence: float = 0.8):
    print("three_gesture_macro executed")


def three2_gesture_macro(monitor_index: int = 1, confidence: float = 0.8):
    print("three2_gesture_macro executed")


def two_up_gesture_macro(monitor_index: int = 1, confidence: float = 0.8):
    print("two_up_gesture_macro executed")


def two_up_inv_gesture_macro(monitor_index: int = 1, confidence: float = 0.8):
    print("two_up_inv_gesture_macro executed")


def mid_finger_gesture_macro(monitor_index: int = 1, confidence: float = 0.8):
    print("mid_finger_gesture_macro executed")


def three3_gesture_macro(monitor_index: int = 1, confidence: float = 0.8):
    print("three3_gesture_macro executed")


def gun_gesture_macro(monitor_index: int = 1, confidence: float = 0.8):
    print("gun_gesture_macro executed")


def thumb_gesture_macro(monitor_index: int = 1, confidence: float = 0.8):
    print("thumb_gesture_macro executed")


def index_gesture_macro(monitor_index: int = 1, confidence: float = 0.8):
    print("index_gesture_macro executed")


def thumb_index2_gesture_macro(monitor_index: int = 1, confidence: float = 0.8):
    print("thumb_index2_gesture_macro executed")


def holy_gesture_macro(monitor_index: int = 1, confidence: float = 0.8):
    print("holy_gesture_macro executed")


def timeout_gesture_macro(monitor_index: int = 1, confidence: float = 0.8):
    print("timeout_gesture_macro executed")


def take_photo_gesture_macro(monitor_index: int = 1, confidence: float = 0.8):
    pyautogui.screenshot("desktop_screenshot.png")
    print("take_photo_gesture_macro executed")


def xsign_gesture_macro(monitor_index: int = 1, confidence: float = 0.8):
    print("xsign_gesture_macro executed")


def heart_gesture_macro(monitor_index: int = 1, confidence: float = 0.8):
    print("heart_gesture_macro executed")


def heart2_gesture_macro(monitor_index: int = 1, confidence: float = 0.8):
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


def execute_gesture(gesture):
    macro = CLASS_MACROS.get(gesture, GESTURE_MACROS.get(gesture))
    if macro is None:
        return False

    macro()
    return True
