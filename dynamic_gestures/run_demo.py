import argparse
import csv
import time
from pathlib import Path

import cv2
import numpy as np

from main_controller import MainController
from utils import Drawer, Event, targets
import hand_gesture_marcos as gesture_macros

import voice_tab_macro


def get_top_predictions(class_probabilities, top_classes):
    top_class_ids = np.argsort(class_probabilities)[-top_classes:][::-1]
    return [(targets[int(class_id)], float(class_probabilities[class_id])) for class_id in top_class_ids]


def record_experiment_predictions(class_probabilities, prediction_counts):
    if class_probabilities is None:
        return

    for probabilities in class_probabilities:
        if probabilities is not None:
            prediction_counts[int(np.argmax(probabilities))] += 1


def print_experiment_row(intended_gesture, prediction_counts):
    print("actual\\predicted," + ",".join(targets))
    print(f"{intended_gesture}," + ",".join(str(int(count)) for count in prediction_counts))


def append_experiment_row(csv_path, intended_gesture, prediction_counts):
    with open(csv_path, "a", newline="", encoding="utf-8") as csv_file:
        writer = csv.writer(csv_file)
        if csv_file.tell() == 0:
            writer.writerow(["actual\\predicted", *targets])
        writer.writerow([intended_gesture, *(int(count) for count in prediction_counts)])


def experiment_duration_elapsed(started_at, duration_seconds, now=None):
    if now is None:
        now = time.monotonic()
    return now - started_at >= duration_seconds


def dispatch_gesture_macros(
    ids,
    labels,
    confidences,
    last_gestures,
    pending_gestures,
    hold_seconds,
    confidence_threshold,
    dry_run=False,
    now=None,
):
    if now is None:
        now = time.monotonic()

    if ids is None or labels is None or confidences is None:
        pending_gestures.clear()
        for track_id, gesture in list(last_gestures.items()):
            if gesture in gesture_macros.REPEATABLE_GESTURES:
                last_gestures.pop(track_id)
        return

    active_track_ids = set()
    ready_gestures = []
    for track_id, label, confidence in zip(ids, labels, confidences):
        track_id = int(track_id)
        active_track_ids.add(track_id)
        previous_gesture = last_gestures.get(track_id)
        gesture = targets[int(label)] if label is not None else None
        if (
            previous_gesture in gesture_macros.REPEATABLE_GESTURES
            and (gesture != previous_gesture or confidence is None or confidence < confidence_threshold)
        ):
            last_gestures.pop(track_id, None)

        if label is None or confidence is None or confidence < confidence_threshold:
            pending_gestures.pop(track_id, None)
            continue

        if last_gestures.get(track_id) == gesture:
            pending_gestures.pop(track_id, None)
            continue

        candidate = pending_gestures.get(track_id)
        if candidate is None or candidate[0] != gesture:
            pending_gestures[track_id] = (gesture, now)
            if hold_seconds == 0:
                ready_gestures.append((track_id, gesture))
        elif now - candidate[1] >= hold_seconds:
            ready_gestures.append((track_id, gesture))

    for track_id in set(pending_gestures) - active_track_ids:
        pending_gestures.pop(track_id)
    for track_id in set(last_gestures) - active_track_ids:
        if last_gestures[track_id] in gesture_macros.REPEATABLE_GESTURES:
            last_gestures.pop(track_id)

    for track_id, gesture in ready_gestures:
        if gesture_macros.execute_gesture(gesture, dry_run=dry_run):
            last_gestures[track_id] = gesture
            pending_gestures.pop(track_id, None)
            break


def run(args):
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

    controller = MainController(
        args.detector,
        args.classifier,
        min_hits=args.min_hits,
        max_age=args.max_age,
        iou_threshold=args.iou_threshold,
        maxlen=args.maxlen,
        min_frames=args.min_frames,
    )
    drawer = Drawer()
    debug_mode = args.debug
    last_gestures = {}
    pending_gestures = {}
    experiment_prediction_counts = np.zeros(len(targets), dtype=np.int64)
    experiment_started_at = time.monotonic()
    while cap.isOpened():
        if args.experiment_mode and experiment_duration_elapsed(
            experiment_started_at,
            args.experiment_duration_seconds,
        ):
            break
        ret, frame = cap.read()

        if not ret or frame is None:
            time.sleep(0.05)
            continue

        if voice_tab_macro.is_transcribing():
            time.sleep(0.1)
            continue

        frame = cv2.flip(frame, 1)
        if ret:
            start_time = time.time()
            bboxes, ids, labels, confidences, class_probabilities = controller(frame)
            if args.experiment_mode:
                record_experiment_predictions(class_probabilities, experiment_prediction_counts)
            else:
                dispatch_gesture_macros(
                    ids,
                    labels,
                    confidences,
                    last_gestures,
                    pending_gestures,
                    args.gesture_hold_seconds,
                    args.classifier_confidence_threshold,
                    args.dry_run,
                )
            active_track_ids = {int(track["tracker"].id + 1) for track in controller.tracks}
            last_gestures = {
                track_id: gesture for track_id, gesture in last_gestures.items() if track_id in active_track_ids
            }
            pending_gestures = {
                track_id: candidate for track_id, candidate in pending_gestures.items() if track_id in active_track_ids
            }
            if bboxes is not None:
                bboxes = bboxes.astype(np.int32)
                for i in range(bboxes.shape[0]):
                    box = bboxes[i, :]
                    cv2.rectangle(frame, (box[0], box[1]), (box[2], box[3]), (255, 255, 0), 2)
                    if debug_mode:
                        gesture = targets[labels[i]] if labels[i] is not None else "None"
                        iou = controller.last_ious[i]
                        iou_text = f"IoU {iou:.2f}" if iou is not None else "IoU --"
                        cv2.putText(
                            frame,
                            f"ID {ids[i]} : {gesture} {iou_text}",
                            (box[0], box[1] - 10),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            1,
                            (0, 0, 255),
                            2,
                        )
                    probabilities = class_probabilities[i] if class_probabilities is not None else None
                    if probabilities is not None:
                        predictions = get_top_predictions(probabilities, args.top_classes)
                        prediction_y = box[1] + 24
                        if prediction_y + 24 * (len(predictions) - 1) > frame.shape[0] - 5:
                            prediction_y = max(20, box[1] - 24 * len(predictions))
                        for rank, (class_name, probability) in enumerate(predictions):
                            text = f"{class_name}: {probability * 100:.1f}%"
                            text_position = (box[0], prediction_y + 24 * rank)
                            cv2.putText(
                                frame,
                                text,
                                text_position,
                                cv2.FONT_HERSHEY_SIMPLEX,
                                0.6,
                                (0, 0, 0),
                                4,
                            )
                            cv2.putText(
                                frame,
                                text,
                                text_position,
                                cv2.FONT_HERSHEY_SIMPLEX,
                                0.6,
                                (0, 255, 0),
                                2,
                            )

            if debug_mode:
                if bboxes is None:
                    cv2.putText(
                        frame,
                        "No hand detected",
                        (10, 60),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.8,
                        (0, 0, 255),
                        2,
                    )
                elif len(bboxes) == 0:
                    cv2.putText(
                        frame,
                        "Waiting for track confirmation",
                        (10, 60),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.8,
                        (0, 0, 255),
                        2,
                    )
                fps = 1.0 / (time.time() - start_time)
                cv2.putText(frame, f"fps {int(fps)}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
            if len(controller.tracks) > 0:
                count_of_zoom = 0
                thumb_boxes = []
                for trk in controller.tracks:
                    if trk["tracker"].time_since_update < 1:
                        if len(trk["hands"]):
                            count_of_zoom += trk["hands"][-1].gesture == 3

                            thumb_boxes.append(trk["hands"][-1].bbox)
                            if len(trk["hands"]) > 3 and [
                                trk["hands"][-1].gesture,
                                trk["hands"][-2].gesture,
                                trk["hands"][-3].gesture,
                            ] == [23, 23, 23]:
                                x, y, x2, y2 = map(int, trk["hands"][-1].bbox)
                                x, y, x2, y2 = max(x, 0), max(y, 0), max(x2, 0), max(y2, 0)
                                bbox_area = frame[y:y2, x:x2]
                                blurred_bbox = cv2.GaussianBlur(bbox_area, (51, 51), 10)
                                frame[y:y2, x:x2] = blurred_bbox

                        if trk["hands"].action is not None:
                            if (
                                Event.SWIPE_LEFT == trk["hands"].action
                                or Event.SWIPE_LEFT2 == trk["hands"].action
                                or Event.SWIPE_LEFT3 == trk["hands"].action
                            ):
                                drawer.set_action(trk["hands"].action)
                                trk["hands"].action = None
                                ...
                            elif (
                                Event.SWIPE_RIGHT == trk["hands"].action
                                or Event.SWIPE_RIGHT2 == trk["hands"].action
                                or Event.SWIPE_RIGHT3 == trk["hands"].action
                            ):
                                drawer.set_action(trk["hands"].action)
                                trk["hands"].action = None
                                ...
                            elif (
                                Event.SWIPE_UP == trk["hands"].action
                                or Event.SWIPE_UP2 == trk["hands"].action
                                or Event.SWIPE_UP3 == trk["hands"].action
                            ):
                                drawer.set_action(trk["hands"].action)
                                trk["hands"].action = None
                                ...
                            elif (
                                Event.SWIPE_DOWN == trk["hands"].action
                                or Event.SWIPE_DOWN2 == trk["hands"].action
                                or Event.SWIPE_DOWN3 == trk["hands"].action
                            ):
                                drawer.set_action(trk["hands"].action)
                                trk["hands"].action = None
                                ...
                            elif Event.DRAG == trk["hands"].action:
                                drawer.set_action(trk["hands"].action)
                                ...
                            elif Event.DROP == trk["hands"].action:
                                drawer.set_action(trk["hands"].action)
                                trk["hands"].action = None
                                ...
                            elif Event.FAST_SWIPE_DOWN == trk["hands"].action:
                                drawer.set_action(trk["hands"].action)
                                trk["hands"].action = None
                                ...
                            elif Event.FAST_SWIPE_UP == trk["hands"].action:
                                drawer.set_action(trk["hands"].action)
                                trk["hands"].action = None
                                ...
                            elif Event.ZOOM_IN == trk["hands"].action:
                                drawer.set_action(trk["hands"].action)
                                trk["hands"].action = None
                                ...
                            elif Event.ZOOM_OUT == trk["hands"].action:
                                drawer.set_action(trk["hands"].action)
                                trk["hands"].action = None
                                ...
                            elif Event.DOUBLE_TAP == trk["hands"].action:
                                drawer.set_action(trk["hands"].action)
                                trk["hands"].action = None
                                ...
                            elif Event.DRAG2 == trk["hands"].action or Event.DRAG3 == trk["hands"].action:
                                drawer.set_action(trk["hands"].action)
                                ...
                            elif Event.DROP2 == trk["hands"].action or Event.DROP3 == trk["hands"].action:
                                drawer.set_action(trk["hands"].action)
                                trk["hands"].action = None
                                ...
                            elif Event.TAP == trk["hands"].action:
                                drawer.set_action(trk["hands"].action)
                                trk["hands"].action = None
                                ...
                            elif Event.COUNTERCLOCK == trk["hands"].action:
                                drawer.set_action(trk["hands"].action)
                                trk["hands"].action = None
                                ...
                            elif Event.CLOCKWISE == trk["hands"].action:
                                drawer.set_action(trk["hands"].action)
                                trk["hands"].action = None
                                ...

                if count_of_zoom == 2:
                    drawer.draw_two_hands(frame, thumb_boxes)
            if debug_mode:
                frame = drawer.draw(frame)
            cv2.imshow("frame", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    if args.experiment_mode:
        append_experiment_row(
            Path(__file__).with_name("confusion_matix.csv"),
            args.intended_gesture,
            experiment_prediction_counts,
        )
        print_experiment_row(args.intended_gesture, experiment_prediction_counts)


# TODO mid-transition firing
if __name__ == "__main__":
    # Parse command line arguments
    parser = argparse.ArgumentParser(description="Run demo")
    parser.add_argument("--detector", default="models/hand_detector.onnx", type=str, help="Path to detector onnx model")

    parser.add_argument(
        "--classifier",
        default="models/crops_classifier.onnx",
        type=str,
        help="Path to classifier onnx model",
    )
    parser.add_argument(
        "--min_hits",
        default=3,
        type=int,
    )
    parser.add_argument(
        "--iou_threshold",
        default=0.3,
        type=float,
    )
    parser.add_argument(
        "--max_age",
        default=100,
        # 30
        type=int,
    )
    parser.add_argument(
        "--maxlen",
        default=30,
        # 30
        type=int,
    )
    parser.add_argument(
        "--min_frames",
        default=50,
        # 20
        type=int,
    )

    parser.add_argument("--debug", required=False, action="store_true", help="Debug mode")
    parser.add_argument("--dry_run", required=False, action="store_true", help="Dry run mode")
    parser.add_argument(
        "--experiment_mode",
        action="store_true",
        help="Count classifier predictions for a confusion-matrix row",
    )
    parser.add_argument(
        "--intended_gesture",
        choices=targets,
        help="Gesture being performed in experiment mode",
    )
    parser.add_argument(
        "--experiment_duration_seconds",
        default=10,
        type=float,
        help="Seconds to collect predictions in experiment mode (default: 10)",
    )
    parser.add_argument(
        "--gesture_hold_seconds",
        default=0.45,
        type=float,
        help="Required continuous gesture duration before triggering a macro",
    )
    parser.add_argument(
        "--classifier_confidence_threshold",
        default=0.8,
        type=float,
        help="Minimum softmax confidence required for gesture triggering",
    )
    parser.add_argument(
        "--top_classes",
        default=5,
        type=int,
        help="Number of class probabilities to show for each detected hand",
    )
    args = parser.parse_args()
    if args.gesture_hold_seconds < 0:
        parser.error("--gesture_hold_seconds must be non-negative")
    if not 0 <= args.classifier_confidence_threshold <= 1:
        parser.error("--classifier_confidence_threshold must be between 0 and 1")
    if args.top_classes < 1:
        parser.error("--top_classes must be a positive integer")
    if args.experiment_duration_seconds <= 0:
        parser.error("--experiment_duration_seconds must be positive")
    if args.experiment_mode and args.intended_gesture is None:
        parser.error("--intended_gesture is required with --experiment_mode")
    if args.intended_gesture is not None and not args.experiment_mode:
        parser.error("--intended_gesture can only be used with --experiment_mode")
    run(args)

# TODO Held gestures could trigger repeatedly unless they are properly debounced.
# overall code should also be rewritten to be more computationally efficient.
# need more marcos, espcially one that uses find and click, make a seqence of macros for video demo
