"""Find faces in a picture, and turn each one into a sample that identifies the person."""
from pathlib import Path

import cv2
import numpy as np

GREEN = (0, 255, 0)
RED = (0, 0, 255)


def load_detector(
        models_dir: str, width: int, height: int, sure_face: float
) -> cv2.FaceDetectorYN:
    """Return the YuNet model, which finds faces in pictures of this size."""
    model = Path(models_dir) / 'face_detection_yunet_2023mar.onnx'
    return cv2.FaceDetectorYN.create(str(model), '', (width, height), sure_face)


def load_recognizer(models_dir: str) -> cv2.FaceRecognizerSF:
    """Return the SFace model, which tells one person's face from another's."""
    model = Path(models_dir) / 'face_recognition_sface_2021dec.onnx'
    return cv2.FaceRecognizerSF.create(str(model), '')


def find_faces(detector: cv2.FaceDetectorYN, picture: np.ndarray) -> list[np.ndarray]:
    """
    Return the faces in the picture, closest (widest) first.

    Each face is a row of numbers: x, y, width and height of the box around it, ten
    numbers for the eyes, nose and mouth corners, then how sure the model is (0 to 1).
    """
    _, faces = detector.detect(picture)
    if faces is None:
        return []
    return sorted(np.asarray(faces), key=lambda face: face[2], reverse=True)


def sample_of(
        recognizer: cv2.FaceRecognizerSF, picture: np.ndarray, face: np.ndarray
) -> np.ndarray:
    """Return the 128 numbers that describe this face, scaled to length 1."""
    straightened = recognizer.alignCrop(picture, face)
    sample = np.asarray(recognizer.feature(straightened)).flatten()
    return sample / np.linalg.norm(sample)


def mark(picture: np.ndarray, face: np.ndarray, label: str, known: bool) -> None:
    """Draw a box and a label on a face: green for someone Obi knows, red otherwise."""
    x, y, width, height = (int(number) for number in face[:4])
    color = GREEN if known else RED
    cv2.rectangle(picture, (x, y), (x + width, y + height), color, 2)
    cv2.putText(
        picture, label, (x, max(y - 8, 15)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)


def to_jpeg(picture: np.ndarray) -> bytes:
    """Return the picture packed as a JPEG file."""
    return cv2.imencode('.jpg', picture)[1].tobytes()
