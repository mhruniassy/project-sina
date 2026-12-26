"""Send a question to the OpenAI API."""
import json
import urllib.request

URL = 'https://api.openai.com/v1/responses'


def ask_openai(key: str, body: dict, timeout_s: float = 30.0) -> dict:
    """Return OpenAI's reply to one request; raise OSError if it cannot be reached."""
    request = urllib.request.Request(
        URL,
        data=json.dumps(body).encode(),
        headers={'Content-Type': 'application/json', 'Authorization': f'Bearer {key}'},
    )
    with urllib.request.urlopen(request, timeout=timeout_s) as reply:
        return json.load(reply)


def worth_retrying(error: OSError) -> bool:
    """Return True if the failure was the connection or the service, not our own request."""
    status = getattr(error, 'code', None)  # the HTTP status, when the service did answer
    return status is None or status >= 500
