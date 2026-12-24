import numpy as np
from sina_voice.listening import CHUNK_BYTES, record_command, SAMPLE_RATE, to_samples


def test_record_command_streams_raw_sound_from_the_chosen_mic():
    assert record_command('plughw:CARD=U0x46d0x81b,DEV=0') == [
        'arecord', '-q', '-D', 'plughw:CARD=U0x46d0x81b,DEV=0', '-f', 'S16_LE',
        '-r', '16000', '-c', '1', '-t', 'raw',
    ]


def test_to_samples_scales_sound_to_between_minus_one_and_one():
    raw = np.array([0, 16384, -32768], dtype=np.int16).tobytes()
    assert to_samples(raw).tolist() == [0.0, 0.5, -1.0]


def test_one_chunk_is_a_small_fraction_of_a_second():
    assert CHUNK_BYTES / 2 / SAMPLE_RATE == 0.032
