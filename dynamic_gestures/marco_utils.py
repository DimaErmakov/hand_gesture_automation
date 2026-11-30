import webbrowser
import time
from pathlib import Path
from typing import Optional, Tuple, Union
import cv2
import mss
import numpy as np
import pyautogui

# Disable PyAutoGUI's built-in pause/fail-safe if desired, or keep default
pyautogui.FAILSAFE = True


def locate_on_monitor(
    image_path: Union[str, Path], monitor_index: int = 1, confidence: float = 0.8
) -> Optional[Tuple[int, int, int, int]]:
    """Locates an image template on a specific monitor using OpenCV template matching.

    Returns:
        (x, y, w, h) in virtual-desktop coordinates, or None if not found.
    """
    image_path = str(image_path)
    with mss.mss() as sct:
        if monitor_index >= len(sct.monitors):
            raise ValueError(
                f"Monitor index {monitor_index} out of range. Available monitors: 1 to {len(sct.monitors)-1}"
            )

        monitor = sct.monitors[monitor_index]

        # Capture monitor screenshot
        screenshot = np.array(sct.grab(monitor))
        screenshot = cv2.cvtColor(screenshot, cv2.COLOR_BGRA2BGR)

        # Load template image
        template = cv2.imread(image_path)
        if template is None:
            raise FileNotFoundError(f"Could not load template image from path: {image_path}")

        # Perform template matching
        result = cv2.matchTemplate(screenshot, template, cv2.TM_CCOEFF_NORMED)
        _, max_val, _, max_loc = cv2.minMaxLoc(result)

        if max_val < confidence:
            return None

        x, y = max_loc
        h, w = template.shape[:2]

        # Convert screenshot-relative coordinates back into virtual-desktop coordinates
        return (
            monitor["left"] + x,
            monitor["top"] + y,
            w,
            h,
        )


def find_and_click_image(
    image_path: Union[str, Path],
    monitor_index: int = 1,
    confidence: float = 0.8,
    biasx: int = 0,
    biansy: int = 0,
    up_or_down: Optional[str] = None,
    scroll_amount: int = 300,
    max_attempts: int = 20,
    delay: float = 0.5,
    show_retry_dialog: bool = True,
) -> Tuple[Optional[int], Optional[int]]:
    """Searches for an image on screen, optionally scrolling if not found,

    and clicks the center of the matched area with optional coordinate bias.
    """
    image_path = Path(image_path)
    attempt = 0

    while attempt < max_attempts:
        try:
            box = locate_on_monitor(image_path, monitor_index=monitor_index, confidence=confidence)

            if box is not None:
                x, y, w, h = box
                click_x = x + w // 2 + biasx
                click_y = y + h // 2 + biansy

                pyautogui.click(click_x, click_y)
                time.sleep(delay)
                return click_x, click_y

        except Exception as e:
            print(f"Error during search for {image_path.name}: {e}")

        # Handle scrolling if specified and image not found yet
        if up_or_down is not None:
            print(f"{image_path.name} not found. Scrolling {up_or_down}...")
            factor = scroll_amount if up_or_down.lower() == "up" else -scroll_amount
            pyautogui.scroll(factor)

        time.sleep(delay)
        attempt += 1

    # Max attempts reached without finding the image
    print(f"Image '{image_path.name}' not found after {max_attempts} attempts.")

    if show_retry_dialog:
        response = pyautogui.confirm(
            text=f"Failed to find: {image_path.name}",
            title="Automation Error",
            buttons=["Retry", "Cancel"],
        )
        if response == "Retry":
            # Recursive call only for user-initiated retries through the dialog
            return find_and_click_image(
                image_path=image_path,
                monitor_index=monitor_index,
                confidence=confidence,
                biasx=biasx,
                biansy=biansy,
                up_or_down=up_or_down,
                scroll_amount=scroll_amount,
                max_attempts=max_attempts,
                delay=delay,
                show_retry_dialog=show_retry_dialog,
            )
        else:
            print("Operation cancelled by user.")

    return None, None


def open_websites(urls):
    import os

    chrome_path = "C:/Program Files/Google/Chrome/Application/chrome.exe"

    if not os.path.exists(chrome_path):
        # Try an alternative installation path (e.g., 32-bit systems or custom install)
        chrome_path = "C:/Program Files (x86)/Google/Chrome/Application/chrome.exe"
        if not os.path.exists(chrome_path):
            raise RuntimeError("Google Chrome executable could not be found in default locations.")

    webbrowser.register("chrome", None, webbrowser.BackgroundBrowser(chrome_path))
    chrome = webbrowser.get("chrome")

    for url in reversed(urls):
        chrome.open(url, new=0, autoraise=True)
        time.sleep(0.25)
