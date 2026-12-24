"""Decide whether a sentence was said to Obi."""
import re

# People call Obi with "Hey Obi" (also "Hello Obi", "Hi Obi" or "Okay Obi").
# The speech model does not know the name, so it writes it in many ways:
# "Hey Obi", "Hey O B", "Hey OB", "Heyobi", "A O B", "A or B"...
# This pattern accepts all of those, but only at the very start of a sentence.
WAKE_PHRASE = re.compile(
    r'^\W*(hey|hay|hi|hello|ok|okay|a|eh)\W*(y?o|or|oh)\W*b(i|ie|y|ee|e)?\b\W*',
    re.IGNORECASE)


def command_after_wake(text: str) -> str | None:
    """Return what was said after the wake phrase, or None if the sentence was not for Obi."""
    match = WAKE_PHRASE.match(text)
    if match is None:
        return None
    return text[match.end():]
