from sina_voice.speech import clean_text, fix_pronunciation, piper_command, play_command
from sina_voice.speech import split_laugh


def test_clean_text_puts_everything_on_one_line():
    assert clean_text('  Hello,\n  I am   Obi. ') == 'Hello, I am Obi.'


def test_clean_text_is_empty_when_there_is_nothing_to_say():
    assert clean_text(' \n ') == ''


def test_fix_pronunciation_respells_obi():
    assert fix_pronunciation("Hello! I am Obi. Obi's battery is full.") == (
        "Hello! I am Obie. Obie's battery is full."
    )


def test_fix_pronunciation_leaves_other_words_alone():
    assert fix_pronunciation('Hobie likes his obit column.') == 'Hobie likes his obit column.'


def test_piper_command_writes_the_text_to_the_wav_file():
    command = piper_command(
        '/venv/python', '/voices', 'en_US-hfc_male-medium', 0.5, '/tmp/a.wav', 'Hi')
    assert command == [
        '/venv/python', '-m', 'piper', '--data-dir', '/voices', '-m', 'en_US-hfc_male-medium',
        '--volume', '0.5', '-f', '/tmp/a.wav', '--', 'Hi',
    ]


def test_piper_command_keeps_text_that_starts_with_a_dash():
    command = piper_command('python', '/voices', 'voice', 1.0, '/tmp/a.wav', '-5 degrees outside')
    assert command[-2:] == ['--', '-5 degrees outside']


def test_play_command_uses_the_chosen_speaker():
    assert play_command('plughw:CARD=HDA,DEV=3', '/tmp/a.wav') == [
        'aplay', '-q', '-D', 'plughw:CARD=HDA,DEV=3', '/tmp/a.wav',
    ]


def test_laugh_mark_is_taken_out_of_the_words():
    assert split_laugh('[laugh] That is a good one!') == (True, 'That is a good one!')


def test_text_without_the_mark_does_not_laugh():
    assert split_laugh('It is 10:05 PM.') == (False, 'It is 10:05 PM.')


def test_a_laugh_can_come_without_any_words():
    assert split_laugh('[laugh]') == (True, '')
