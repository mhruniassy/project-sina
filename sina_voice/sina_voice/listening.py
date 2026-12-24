"""Helpers for listening to the microphone."""
import numpy as np

SAMPLE_RATE = 16000  # sound samples per second; what the speech models expect
CHUNK_BYTES = 1024   # one small piece of sound: 512 samples, about 0.03 seconds


def record_command(mic: str) -> list[str]:
    """Return the command that streams raw sound from the mic until it is stopped."""
    return [
        'arecord', '-q', '-D', mic, '-f', 'S16_LE',
        '-r', str(SAMPLE_RATE), '-c', '1', '-t', 'raw',
    ]


def to_samples(raw: bytes) -> np.ndarray:
    """Return raw 16-bit sound as numbers between -1 and 1."""
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768
