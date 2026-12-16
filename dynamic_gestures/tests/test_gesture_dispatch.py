import unittest
from unittest.mock import patch

from run_demo import dispatch_gesture_macros, get_top_predictions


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


class TopPredictionsTests(unittest.TestCase):
    def test_returns_highest_probabilities_in_descending_order(self):
        predictions = get_top_predictions([0.1, 0.7, 0.2], 2)

        self.assertEqual(predictions, [("hand_right", 0.7), ("hand_left", 0.2)])

    def test_returns_all_classes_when_top_count_exceeds_class_count(self):
        predictions = get_top_predictions([0.25, 0.75], 5)

        self.assertEqual(predictions, [("hand_right", 0.75), ("hand_down", 0.25)])


if __name__ == "__main__":
    unittest.main()
