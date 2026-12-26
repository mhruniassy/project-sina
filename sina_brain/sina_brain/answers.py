"""Work out what Obi should answer: a few things locally, the rest through a cloud AI."""
from datetime import datetime

# How Obi should behave. This is sent to the cloud AI with every question.
PERSONALITY = (
    'You are Obi, a friendly family robot. Mo rebuilt you from a 1980s Tomy Omnibot 2000. '
    'You are warm, cheerful and a little playful. '
    'Your answers are spoken aloud, so reply in one to three short sentences, in plain words, '
    'with no lists, no symbols and no emojis. If you do not know something, say so. '
    'If the person tells you a joke or says something funny, start your reply with [laugh] '
    'and then add a short, friendly comment. '
    'If the person starts a joke or a riddle with a question, do not guess the answer: '
    'say you do not know and ask them to tell you.'
)
# How Obi ends a joke he tells. One is picked at random each time, so "Bazinga!" comes up
# about one time in three.
JOKE_ENDINGS = ('Ha ha ha!', 'Ha ha ha!', 'Bazinga!')
REMEMBERED_MESSAGES = 6  # how much of the recent conversation is sent along for context


def local_answer(question: str, now: datetime) -> str | None:
    """Return the answer if Obi knows it without the internet, otherwise None."""
    asked = question.lower()
    if 'what time' in asked:
        return f'It is {now:%-I:%M %p}.'
    if 'what day' in asked or "today's date" in asked or 'what is the date' in asked:
        return f'Today is {now:%A, %B %-d}.'
    if 'your name' in asked or 'who are you' in asked:
        return 'My name is Obi. I am your family robot.'
    return None


def request_body(
    model: str, effort: str, history: list[dict], question: str, joke_ending: str
) -> dict:
    """Return the request to send to the OpenAI API for one question."""
    return {
        'model': model,
        'instructions': f'{PERSONALITY} Whenever you tell a joke, end it with: {joke_ending}',
        'input': history + [{'role': 'user', 'content': question}],
        'reasoning': {'effort': effort},
        'max_output_tokens': 500,
        'store': False,
    }


def text_from_response(response: dict) -> str:
    """Return the answer text from an OpenAI API reply, or '' if it has none."""
    texts = [
        part['text']
        for item in response.get('output', []) if item.get('type') == 'message'
        for part in item.get('content', []) if part.get('type') == 'output_text'
    ]
    return ' '.join(' '.join(texts).split())


def remember(history: list[dict], question: str, answer: str) -> None:
    """Add one question and answer to the conversation, and forget the oldest ones."""
    history.append({'role': 'user', 'content': question})
    history.append({'role': 'assistant', 'content': answer})
    del history[:-REMEMBERED_MESSAGES]
