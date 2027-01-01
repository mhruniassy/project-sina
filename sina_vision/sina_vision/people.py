"""Remember people's faces and decide who a face belongs to."""
from pathlib import Path

import numpy as np

STRANGER = 'stranger'


def load_people(faces_dir: str) -> dict[str, np.ndarray]:
    """Return everyone Obi knows: each name with the face samples saved for that person."""
    return {file.stem: np.load(file) for file in sorted(Path(faces_dir).glob('*.npy'))}


def remember(faces_dir: str, name: str, samples: np.ndarray) -> np.ndarray:
    """Add face samples to a person's file, and return all the samples now saved for them."""
    folder = Path(faces_dir)
    folder.mkdir(parents=True, exist_ok=True)
    file = folder / f'{name}.npy'
    if file.exists():
        samples = np.vstack([np.load(file), samples])
    np.save(file, samples)
    return samples


def usable_name(text: str) -> str | None:
    """Return the name tidied up, or None if it cannot be a person's name and file name."""
    name = ' '.join(text.split())
    allowed = all(letter.isalnum() or letter in " -'" for letter in name)
    if name and allowed and name != STRANGER:
        return name
    return None


def who_is(
        sample: np.ndarray, people: dict[str, np.ndarray], same_person: float
) -> tuple[str, float]:
    """
    Return the person this face sample matches best, and how well (1.0 is a perfect match).

    The name is 'stranger' when nobody Obi knows matches at least as well as same_person.
    """
    best_name, best_match = STRANGER, 0.0
    for name, samples in people.items():
        # Samples have length 1, so multiplying two of them gives how alike they are.
        match = float(np.max(samples @ sample))
        if match > best_match:
            best_name, best_match = name, match
    if best_match < same_person:
        return STRANGER, best_match
    return best_name, best_match
