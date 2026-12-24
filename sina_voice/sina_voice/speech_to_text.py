"""Find when someone is talking, and turn what they said into text (with sherpa-onnx)."""
from pathlib import Path

import sherpa_onnx
from sina_voice.listening import SAMPLE_RATE


def load_voice_detector(model: str, quiet_s: float, longest_s: float):
    """Return a detector that cuts the mic sound into separate sentences."""
    config = sherpa_onnx.VadModelConfig()
    config.silero_vad.model = model
    config.silero_vad.min_silence_duration = quiet_s
    config.silero_vad.max_speech_duration = longest_s
    config.sample_rate = SAMPLE_RATE
    return sherpa_onnx.VoiceActivityDetector(config, buffer_size_in_seconds=30)


def load_recognizer(model_dir: str, threads: int):
    """Return the Parakeet speech recognizer stored in this folder."""
    folder = Path(model_dir)
    return sherpa_onnx.OfflineRecognizer.from_transducer(
        encoder=str(folder / 'encoder.int8.onnx'),
        decoder=str(folder / 'decoder.int8.onnx'),
        joiner=str(folder / 'joiner.int8.onnx'),
        tokens=str(folder / 'tokens.txt'),
        model_type='nemo_transducer',
        num_threads=threads,
    )


def to_text(recognizer, samples) -> str:
    """Return the words heard in a piece of sound."""
    stream = recognizer.create_stream()
    stream.accept_waveform(SAMPLE_RATE, samples)
    recognizer.decode_stream(stream)
    return stream.result.text.strip()
