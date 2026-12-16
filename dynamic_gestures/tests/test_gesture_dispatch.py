from contextlib import redirect_stdout
import csv
from io import StringIO
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from run_demo import (
    append_experiment_row,
    dispatch_gesture_macros,
    experiment_duration_elapsed,
    get_top_predictions,
    print_experiment_row,
    record_experiment_predictions,
    targets,
)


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

    @patch("run_demo.gesture_macros.execute_gesture", return_value=True)
    def test_mouse_movement_macro_can_repeat_after_gesture_release(self, execute_gesture):
        movement_label = targets.index("two_up")

        dispatch_gesture_macros(
            [1], [movement_label], [0.95], self.last_gestures, self.pending_gestures, 0.45, 0.8, now=1.0
        )
        dispatch_gesture_macros(
            [1], [movement_label], [0.95], self.last_gestures, self.pending_gestures, 0.45, 0.8, now=1.46
        )
        dispatch_gesture_macros(
            [1], [None], [0.95], self.last_gestures, self.pending_gestures, 0.45, 0.8, now=1.5
        )
        dispatch_gesture_macros(
            [1], [movement_label], [0.95], self.last_gestures, self.pending_gestures, 0.45, 0.8, now=1.6
        )
        dispatch_gesture_macros(
            [1], [movement_label], [0.95], self.last_gestures, self.pending_gestures, 0.45, 0.8, now=2.06
        )

        self.assertEqual(execute_gesture.call_count, 2)
        self.assertEqual(execute_gesture.call_args.args[0], "two_up")

    @patch("run_demo.gesture_macros.execute_gesture", return_value=True)
    def test_non_movement_macro_remains_one_shot_after_gesture_release(self, execute_gesture):
        label = targets.index("fist")

        dispatch_gesture_macros([1], [label], [0.95], self.last_gestures, self.pending_gestures, 0, 0.8, now=1.0)
        dispatch_gesture_macros([1], [None], [0.95], self.last_gestures, self.pending_gestures, 0, 0.8, now=1.1)
        dispatch_gesture_macros([1], [label], [0.95], self.last_gestures, self.pending_gestures, 0, 0.8, now=1.2)

        execute_gesture.assert_called_once_with("fist", dry_run=False)


class TopPredictionsTests(unittest.TestCase):
    def test_returns_highest_probabilities_in_descending_order(self):
        predictions = get_top_predictions([0.1, 0.7, 0.2], 2)

        self.assertEqual(predictions, [("hand_right", 0.7), ("hand_left", 0.2)])

    def test_returns_all_classes_when_top_count_exceeds_class_count(self):
        predictions = get_top_predictions([0.25, 0.75], 5)

        self.assertEqual(predictions, [("hand_right", 0.75), ("hand_down", 0.25)])


class ExperimentPredictionTests(unittest.TestCase):
    def test_records_top_prediction_for_each_available_probability_vector(self):
        prediction_counts = [0, 0, 0]

        record_experiment_predictions(
            [[0.1, 0.7, 0.2], None, [0.8, 0.1, 0.1]],
            prediction_counts,
        )

        self.assertEqual(prediction_counts, [1, 1, 0])

    def test_no_detections_leave_prediction_counts_unchanged(self):
        prediction_counts = [0, 0, 0]

        record_experiment_predictions(None, prediction_counts)

        self.assertEqual(prediction_counts, [0, 0, 0])

    def test_prints_labeled_confusion_matrix_row(self):
        prediction_counts = [0] * len(targets)
        prediction_counts[targets.index("palm")] = 2
        output = StringIO()

        with redirect_stdout(output):
            print_experiment_row("palm", prediction_counts)

        lines = output.getvalue().splitlines()
        self.assertEqual(lines[0], "actual\\predicted," + ",".join(targets))
        self.assertEqual(lines[1], "palm," + ",".join(map(str, prediction_counts)))

    def test_appends_rows_and_writes_header_only_once(self):
        prediction_counts = [0] * len(targets)
        prediction_counts[targets.index("palm")] = 2

        with tempfile.TemporaryDirectory() as temp_dir:
            csv_path = Path(temp_dir) / "confusion_matix.csv"
            append_experiment_row(csv_path, "palm", prediction_counts)
            append_experiment_row(csv_path, "palm", prediction_counts)

            with csv_path.open(newline="", encoding="utf-8") as csv_file:
                rows = list(csv.reader(csv_file))

        self.assertEqual(rows[0], ["actual\\predicted", *targets])
        self.assertEqual(rows[1], ["palm", *map(str, prediction_counts)])
        self.assertEqual(rows[2], rows[1])

    def test_experiment_timer_expires_at_duration(self):
        self.assertFalse(experiment_duration_elapsed(5.0, 10.0, now=14.9))
        self.assertTrue(experiment_duration_elapsed(5.0, 10.0, now=15.0))


if __name__ == "__main__":
    unittest.main()
