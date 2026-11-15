# hand_gesture_automation

Hand Gesture to Marco Conversion Using the HaGRIDv2 Dataset and Dynamic Gestures Model

# For dynamic:

cd dynamic_gestures
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python run_demo.py --detector models/hand_detector.onnx --classifier models/crops_classifier.onnx --debug

@misc{nuzhdin2024hagridv21mimagesstatic,
title={HaGRIDv2: 1M Images for Static and Dynamic Hand Gesture Recognition},
author={Anton Nuzhdin and Alexander Nagaev and Alexander Sautin and Alexander Kapitanov and Karina Kvanchiani},
year={2024},
eprint={2412.01508},
archivePrefix={arXiv},
primaryClass={cs.CV},
url={https://arxiv.org/abs/2412.01508},
}
