import unittest
from unittest.mock import patch

from run_demo import dispatch_gesture_macros


class GestureDispatchTests(unittest.TestCase):
    def setUp(self):
        self.last_gestures = {}
        self.pending_gestures = {}

    def dispatch(self, now, label=27, confidence=0.95):
        dispatch_gesture_macros(
            ids=[1],
            labels=[label],
            confidences=[confidence],
            last_gestures=self.last_gestures,
            pending_gestures=self.pending_gestures,
            hold_seconds=0.45,
            confidence_threshold=0.8,
            now=now,
        )

    @patch("run_demo.gesture_macros.execute_gesture", return_value=True)
    def test_requires_full_hold_before_triggering(self, execute_gesture):
        self.dispatch(10.0, confidence=0.8)
        self.dispatch(10.44, confidence=0.8)
        execute_gesture.assert_not_called()

        self.dispatch(10.46, confidence=0.8)

        execute_gesture.assert_called_once_with("like", dry_run=False)
        self.assertEqual(self.last_gestures, {1: "like"})

    @patch("run_demo.gesture_macros.execute_gesture", return_value=True)
    def test_low_confidence_resets_the_hold(self, execute_gesture):
        self.dispatch(1.0)
        self.dispatch(1.3, confidence=0.79)
        self.dispatch(1.4)
        self.dispatch(1.84)
        execute_gesture.assert_not_called()

        self.dispatch(1.86)

        execute_gesture.assert_called_once_with("like", dry_run=False)

    @patch("run_demo.gesture_macros.execute_gesture", return_value=True)
    def test_gesture_change_restarts_the_hold(self, execute_gesture):
        self.dispatch(1.0)
        self.dispatch(1.3, label=25)
        self.dispatch(1.74, label=25)
        execute_gesture.assert_not_called()

        self.dispatch(1.76, label=25)

        execute_gesture.assert_called_once_with("fist", dry_run=False)

    @patch("run_demo.gesture_macros.execute_gesture", return_value=True)
    def test_missing_detection_resets_the_hold(self, execute_gesture):
        self.dispatch(1.0)
        dispatch_gesture_macros(
            ids=None,
            labels=None,
            confidences=None,
            last_gestures=self.last_gestures,
            pending_gestures=self.pending_gestures,
            hold_seconds=0.45,
            confidence_threshold=0.8,
            now=1.2,
        )
        self.dispatch(1.3)
        self.dispatch(1.74)
        execute_gesture.assert_not_called()

        self.dispatch(1.76)

        execute_gesture.assert_called_once_with("like", dry_run=False)


if __name__ == "__main__":
    unittest.main()
