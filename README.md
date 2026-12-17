# Hand Gesture Automation

Hand Gesture-to-Macro Conversion using the HaGRIDv2 Dataset and Dynamic Gestures Model.

---

## Getting Started

Follow these steps to set up the environment and run the dynamic gesture demo.

### Setup

```bash
cd dynamic_gestures
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

```

### Running the Demo

```bash
cd dynamic_gestures
.\venv\Scripts\Activate.ps1
python run_demo.py --detector models/hand_detector.onnx --classifier models/crops_classifier.onnx --debug --dry_run

python run_demo.py --detector models/hand_detector.onnx --classifier models/crops_classifier.onnx --debug

python run_demo.py --experiment_mode  --intended_gesture palm

```

---

## Configuration Parameters

The tracking and classification pipeline exposes several key hyperparameters to balance responsiveness, stability, and robustness.

### 1. `max_age` (int)

- **What it does:** Controls how long a track stays alive when the hand is temporarily undetected (e.g., hidden behind an object or missed by the detector).
- **If you INCREASE it:**
- _Effect:_ Tracks survive longer through occlusions or missed detections, holding onto the same object ID.
- _Risk:_ "Ghost tracks"—if a hand leaves the frame, the tracker keeps waiting for it, delaying clean-up and risking ID confusion if a new hand enters.

- **If you DECREASE it:**
- _Effect:_ Tracks are deleted almost immediately if a single frame is missed.
- _Risk:_ Fragmented tracks caused by fast movements or momentary detector hiccups.

### 2. `min_hits` (int, default `3`)

- **What it does:** Sets how many consecutive frames a detection must be tracked before it is officially "confirmed" and outputted in the results. This prevents false positives from fleeting background noise.
- **If you INCREASE it:**
- _Effect:_ The model becomes much more conservative; transient false positives (flickering background noise) are completely ignored.
- _Risk:_ Detection latency. Newly entering hands take longer to appear on screen, feeling sluggish during fast interactions.

- **If you DECREASE it (e.g., to 1):**
- _Effect:_ Instantaneous output the moment a hand is detected.
- _Risk:_ Jittery false positives from brief background misclassifications.

### 3. `iou_threshold` (float, default `0.3`)

- **What it does:** Determines how strictly a detection in the current frame must overlap with a predicted track box from the previous frame to be considered the same object.
- **If you INCREASE it (stricter matching):**
- _Effect:_ Requires near-perfect spatial alignment between frames to maintain a track, preventing cross-contamination in crowded scenes.
- _Risk:_ Fast hand movements shift bounding boxes significantly, dropping the IoU below the threshold and breaking the track or spawning a new ID.

- **If you DECREASE it (looser matching):**
- _Effect:_ Accepts larger spatial jumps and looser overlaps, making it resilient to rapid hand movements.
- _Risk:_ ID switches. If two hands pass close to each other, a loose threshold can cause the tracker to swap their IDs.

### 4. `maxlen` (int)

- **What it does:** Limits the maximum storage size of the track's internal history buffer (Deque) holding recent hand states and gestures.
- **If you INCREASE it:**
- _Effect:_ Retains a longer history of past positions and gestures per track, useful for long-window temporal smoothing or extended action sequences.
- _Risk:_ Consumes more memory over time, and older historical data can sluggishly bias recent state changes.

- **If you DECREASE it:**
- _Effect:_ Keeps memory usage minimal and forces the buffer to forget old data quickly.
- _Risk:_ Insufficient historical frames for multi-frame sliding-window smoothing or gesture trend analysis.

### 5. `min_frames` (int)

- **What it does:** Defines the minimum number of frames required inside the track's buffer before gesture history tracking or stabilization fully kicks in.
- **If you INCREASE it:**
- _Effect:_ The system waits until it has gathered a solid chunk of history before committing to a stable gesture or state output, reducing flickering.
- _Risk:_ Increased lag before gesture classification stabilizes when a hand first enters or changes its action.

- **If you DECREASE it:**
- _Effect:_ Outputs gesture evaluations almost immediately using minimal history.
- _Risk:_ Gesture classifications become more volatile and prone to sudden frame-to-frame flickering.

### Macro trigger stability

- `--gesture_hold_seconds` (float, default `0.45`): A gesture must remain the top classifier result for this many seconds before its macro can run. A missing detection, gesture change, or low-confidence result restarts the hold.
- `--classifier_confidence_threshold` (float, default `0.8`): Minimum softmax confidence required for the top classifier result to count toward the hold. It must be between `0` and `1`.
- `--top_classes` (int, default `5`): Number of highest-probability gesture classes to display for each detected hand. Must be positive.
- `--experiment_mode` (flag): Disables gesture macros and counts each detected hand's top classifier prediction. Collects for `--experiment_duration_seconds` seconds (default `10`), then prints the confusion-matrix row and appends it to `dynamic_gestures/confusion_matrix.csv`; the CSV header is added once and each frame-level prediction counts as one sample. Press `q` to finish early.
- `--intended_gesture` (gesture label): The actual gesture being performed in experiment mode. Must be one of the classifier labels (for example, `palm`) and is required with `--experiment_mode`.
- `--experiment_duration_seconds` (float, default `10`): Positive duration for experiment-mode prediction collection.

---

## Citation

If you use this model or the HaGRIDv2 dataset in your work, please cite the original paper:

```bibtex
@misc{nuzhdin2024hagridv21mimagesstatic,
  title={HaGRIDv2: 1M Images for Static and Dynamic Hand Gesture Recognition},
  author={Anton Nuzhdin and Alexander Nagaev and Alexander Sautin and Alexander Kapitanov and Karina Kvanchiani},
  year={2024},
  eprint={2412.01508},
  archivePrefix={arXiv},
  primaryClass={cs.CV},
  url={https://arxiv.org/abs/2412.01508},
}

```
