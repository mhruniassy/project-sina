from datetime import datetime
from urllib.error import HTTPError, URLError

from sina_brain.answers import local_answer, PERSONALITY, remember, request_body
from sina_brain.answers import text_from_response
from sina_brain.cloud import worth_retrying

NOW = datetime(2026, 12, 23, 22, 5)


def test_obi_tells_the_time_without_the_internet():
    assert local_answer('what time is it?', NOW) == 'It is 10:05 PM.'


def test_obi_tells_the_date_without_the_internet():
    assert local_answer('What day is it today?', NOW) == 'Today is Wednesday, December 23.'


def test_obi_knows_his_own_name():
    assert local_answer('What is your name?', NOW) == 'My name is Obi. I am your family robot.'


def test_other_questions_need_the_cloud():
    assert local_answer('Why is the sky blue?', NOW) is None


def test_request_sends_the_personality_and_the_conversation_so_far():
    history = [{'role': 'user', 'content': 'Hi'}, {'role': 'assistant', 'content': 'Hello!'}]
    body = request_body('gpt-6-luna', 'low', history, 'Why is the sky blue?', 'Bazinga!')
    assert body['model'] == 'gpt-6-luna'
    assert body['instructions'].startswith(PERSONALITY)
    assert body['instructions'].endswith('end it with: Bazinga!')
    assert body['input'] == history + [{'role': 'user', 'content': 'Why is the sky blue?'}]
    assert body['reasoning'] == {'effort': 'low'}
    assert body['store'] is False


def test_answer_text_is_read_from_the_reply():
    response = {'output': [
        {'type': 'reasoning', 'summary': []},
        {'type': 'message', 'content': [
            {'type': 'output_text', 'text': 'The sky is blue\nbecause of sunlight.'}]},
    ]}
    assert text_from_response(response) == 'The sky is blue because of sunlight.'


def test_a_reply_without_text_gives_an_empty_answer():
    assert text_from_response({'output': [{'type': 'reasoning', 'summary': []}]}) == ''


def test_only_the_recent_conversation_is_remembered():
    history = []
    for number in range(5):
        remember(history, f'question {number}', f'answer {number}')
    assert len(history) == 6
    assert history[0] == {'role': 'user', 'content': 'question 2'}
    assert history[-1] == {'role': 'assistant', 'content': 'answer 4'}


def test_a_lost_connection_is_worth_retrying():
    assert worth_retrying(URLError('Network is unreachable'))
    assert worth_retrying(TimeoutError('timed out'))


def test_a_cloud_service_fault_is_worth_retrying():
    assert worth_retrying(HTTPError('url', 503, 'Service Unavailable', {}, None))


def test_a_rejected_request_is_not_retried():
    assert not worth_retrying(HTTPError('url', 401, 'Unauthorized', {}, None))
    assert not worth_retrying(HTTPError('url', 429, 'Too Many Requests', {}, None))
