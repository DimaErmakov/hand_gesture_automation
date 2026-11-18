import argparse
import time

import cv2
import numpy as np

from main_controller import MainController
from utils import Drawer, Event, targets
import hand_gesture_marcos as gesture_macros


def dispatch_gesture_macros(ids, labels, last_gestures, dry_run=False):
    if ids is None or labels is None:
        return

    for track_id, label in zip(ids, labels):
        if label is None:
            continue

        track_id = int(track_id)
        gesture = targets[int(label)]
        if last_gestures.get(track_id) != gesture:
            if gesture_macros.execute_gesture(gesture, dry_run=dry_run):
                last_gestures[track_id] = gesture
                return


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
    while cap.isOpened():
        ret, frame = cap.read()
        frame = cv2.flip(frame, 1)
        if ret:
            start_time = time.time()
            bboxes, ids, labels = controller(frame)
            dispatch_gesture_macros(ids, labels, last_gestures, args.dry_run)
            active_track_ids = {int(track["tracker"].id + 1) for track in controller.tracks}
            last_gestures = {
                track_id: gesture for track_id, gesture in last_gestures.items() if track_id in active_track_ids
            }
            if debug_mode:
                if bboxes is not None:
                    bboxes = bboxes.astype(np.int32)
                    for i in range(bboxes.shape[0]):
                        box = bboxes[i, :]
                        gesture = targets[labels[i]] if labels[i] is not None else "None"
                        iou = controller.last_ious[i]
                        iou_text = f"IoU {iou:.2f}" if iou is not None else "IoU --"

                        cv2.rectangle(frame, (box[0], box[1]), (box[2], box[3]), (255, 255, 0), 4)
                        cv2.putText(
                            frame,
                            f"ID {ids[i]} : {gesture} {iou_text}",
                            (box[0], box[1] - 10),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            1,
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
        default=500,  # TODO change based on frame rate? 2 seconds?
        # 3
        type=int,
    )
    parser.add_argument(
        "--iou_threshold",
        default=0.8,
        # 0.3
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
    args = parser.parse_args()
    run(args)
