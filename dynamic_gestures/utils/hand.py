class Hand:
    def __init__(self, bbox, hand_id=None, gesture=None, confidence=None, class_probabilities=None):
        """
        Hand class

        Parameters
        ----------
        bbox : np.ndarray
            Bounding box of hand

        hand_id : int
            Id of hand

        gesture : int
            Current gesture of hand

        confidence : float
            Classifier confidence for the current gesture

        class_probabilities : np.ndarray
            Classifier probabilities for all gesture classes
        """
        self.bbox = bbox
        self.hand_id = hand_id
        if self.bbox is not None:
            self.center = self._get_center()
            self.size = self.bbox[2] - self.bbox[0]
        self.position = None
        self.gesture = gesture
        self.confidence = confidence
        self.class_probabilities = class_probabilities

    def _get_center(self):
        return (self.bbox[0] + self.bbox[2]) / 2, (self.bbox[1] + self.bbox[3]) / 2

    def __repr__(self):
        return f"Hand({self.center}, {self.size}, {self.position}, {self.gesture})"
