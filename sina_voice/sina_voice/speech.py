"""Commands that turn text into speech and play it."""
import re

# Words Piper reads wrongly, with a spelling that makes it say them right.
# Piper reads "Obi" as "oh-bye"; "Obie" comes out as "oh-bee".
SAY_AS = {'Obi': 'Obie'}

# Text that contains this mark makes Obi play his laugh sound before he speaks.
LAUGH = '[laugh]'


def clean_text(text: str) -> str:
    """Return the text on one line, without extra spaces."""
    return ' '.join(text.split())


def split_laugh(text: str) -> tuple[bool, str]:
    """Return whether the text asks for a laugh, and the text without the laugh mark."""
    return LAUGH in text, clean_text(text.replace(LAUGH, ' '))


def fix_pronunciation(text: str) -> str:
    """Return the text with hard words respelled the way Piper needs them."""
    for word, spoken in SAY_AS.items():
        text = re.sub(rf'\b{word}\b', spoken, text)
    return text


def piper_command(
    python: str, voice_dir: str, voice: str, volume: float, wav_path: str, text: str
) -> list[str]:
    """Return the command that makes Piper write the spoken text to a WAV file."""
    return [
        python, '-m', 'piper', '--data-dir', voice_dir, '-m', voice,
        '--volume', str(volume), '-f', wav_path, '--', text,
    ]


def play_command(speaker: str, wav_path: str) -> list[str]:
    """Return the command that plays a WAV file on the speaker."""
    return ['aplay', '-q', '-D', speaker, wav_path]
