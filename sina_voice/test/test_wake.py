import pytest
from sina_voice.wake import command_after_wake, ends_conversation

# What the speech model really wrote when Mo said "Hey Obi" to the webcam mic.
HEARD_FOR_HEY_OBI = [
    'Hey Obi.', 'Hey OB.', 'Hey O B.', 'A OB.', 'A O B.', 'A O B', 'A or B.', 'Heyobi.',
]

NOT_FOR_OBI = [
    'The robot', 'Or what happened?', 'My name is Mohammed. What is your name?',
    'Hey good evening. Today I want to talk about my weekend.',
    'He could not decide between two models A or B so he bought both.',
    'Oh be careful, I told him those are expensive.',
    'Hey, will you pass the salt?', 'Hey Toby, come over here.', 'Hey, obey the rules.',
    'A boy came in.', 'A obvious mistake.', 'Hi Bob.', 'About time.', 'Okay, bye.',
]


@pytest.mark.parametrize('heard', HEARD_FOR_HEY_OBI)
def test_wake_phrase_alone_leaves_an_empty_command(heard):
    assert command_after_wake(heard) == ''


@pytest.mark.parametrize('heard', [
    'Hey Obi, what time is it?', 'Hey O B, what time is it?', 'A O B what time is it?',
    'A ob what time is it?', 'A or B, what time is it?', 'Hello Obi, what time is it?',
])
def test_command_is_what_follows_the_wake_phrase(heard):
    assert command_after_wake(heard) == 'what time is it?'


@pytest.mark.parametrize('heard', NOT_FOR_OBI)
def test_other_sentences_are_not_for_obi(heard):
    assert command_after_wake(heard) is None


@pytest.mark.parametrize('heard', [
    'Thank you.', 'Thanks.', 'Okay, thank you.', "That's all.", 'Never mind.', 'Goodbye.', 'Stop.',
])
def test_thanks_and_goodbye_end_the_conversation(heard):
    assert ends_conversation(heard)


@pytest.mark.parametrize('heard', [
    'No.', 'Tell me another one.', 'Thank you, and what time is it?', 'Stop the music.',
])
def test_other_follow_ups_keep_the_conversation_going(heard):
    assert not ends_conversation(heard)
