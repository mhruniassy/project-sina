import pytest
from sina_vision.watching import head_angles, Steady

# What the face models really gave for Mo on 25 Dec 2026, one look a second, as
# (how sure it is a face, how well it matches Mo). None means no face was found.
# He was asked to sit close, move back in steps, then come back and turn his head.
REAL_LOOKS = [
    (0.95, 0.93), (0.95, 0.85), (0.94, 0.85), (0.94, 0.80), (0.94, 0.82), (0.94, 0.83),
    (0.94, 0.84), None, None, (0.82, 0.24), None, None, (0.93, 0.67), (0.95, 0.78),
    (0.92, 0.77), (0.94, 0.76), (0.94, 0.68), (0.94, 0.71), (0.91, 0.69), (0.91, 0.40),
    None, (0.91, 0.41), (0.89, 0.45), (0.91, 0.48), (0.93, 0.74), (0.92, 0.65),
    (0.93, 0.80), (0.81, 0.25), (0.92, 0.56), (0.93, 0.80), (0.93, 0.76), (0.93, 0.72),
]


def answer_for(look, sure_face=0.9, same_person=0.363):
    """Return what the face node would conclude from one look."""
    if look is None or look[0] < sure_face:
        return ''
    return 'Mo' if look[1] >= same_person else 'stranger'


def test_single_bad_looks_never_change_who_is_there():
    steady = Steady(needed=3)
    changes = [steady.update(answer_for(look)) for look in REAL_LOOKS]
    # Mo is seen, is lost once for five looks in a row, and is seen again.
    # The two looks that failed to match him (0.24 and 0.25) change nothing.
    assert [change for change in changes if change is not None] == ['Mo', '', 'Mo']


def test_one_failed_match_alone_does_not_make_mo_a_stranger():
    # With the sure-face rule relaxed, the two failed looks count as 'stranger',
    # but each stands alone, so the steady answer never becomes 'stranger'.
    steady = Steady(needed=3)
    changes = [steady.update(answer_for(look, sure_face=0.8)) for look in REAL_LOOKS]
    assert 'stranger' not in changes


def test_an_answer_is_passed_on_once_when_it_has_been_the_same_often_enough():
    steady = Steady(needed=3)
    assert [steady.update('Mo') for _ in range(5)] == [None, None, 'Mo', None, None]


def test_nobody_is_the_starting_answer_so_it_is_not_announced():
    steady = Steady(needed=2)
    assert [steady.update('') for _ in range(3)] == [None, None, None]


def test_a_face_in_the_middle_needs_no_turn():
    assert head_angles(320, 240, 640, 480, fov_deg=50) == (0.0, 0.0)


def test_a_face_at_the_left_edge_is_half_the_camera_view_to_the_left():
    yaw, pitch = head_angles(0, 240, 640, 480, fov_deg=50)
    assert yaw == pytest.approx(25.0)
    assert pitch == 0.0


def test_left_and_up_are_positive():
    yaw, pitch = head_angles(200, 100, 640, 480, fov_deg=50)
    assert yaw > 0
    assert pitch > 0
    yaw, pitch = head_angles(500, 400, 640, 480, fov_deg=50)
    assert yaw < 0
    assert pitch < 0
