import numpy as np
from sina_vision.people import load_people, remember, STRANGER, usable_name, who_is

# Stand-ins for face samples: like the real ones they have length 1, but only 3 numbers.
MO = np.array([1.0, 0.0, 0.0])
MO_TURNED = np.array([0.8, 0.6, 0.0])
MOM = np.array([0.0, 0.0, 1.0])


def test_the_best_matching_person_is_named():
    people = {'Mo': np.array([MO]), 'Mom': np.array([MOM])}
    name, match = who_is(MO_TURNED, people, same_person=0.363)
    assert name == 'Mo'
    assert match == 0.8


def test_someone_who_matches_nobody_well_enough_is_a_stranger():
    name, match = who_is(MOM, {'Mo': np.array([MO, MO_TURNED])}, same_person=0.363)
    assert name == STRANGER
    assert match == 0.0


def test_everyone_is_a_stranger_before_obi_knows_anybody():
    assert who_is(MO, {}, same_person=0.363) == (STRANGER, 0.0)


def test_any_one_of_a_persons_samples_is_enough_to_match():
    name, match = who_is(MO_TURNED, {'Mo': np.array([MO, MO_TURNED])}, same_person=0.363)
    assert name == 'Mo'
    assert match == 1.0


def test_remembered_people_are_loaded_again(tmp_path):
    remember(str(tmp_path), 'Mo', np.array([MO]))
    people = load_people(str(tmp_path))
    assert list(people) == ['Mo']
    assert people['Mo'].tolist() == [MO.tolist()]


def test_learning_a_person_again_adds_to_what_is_saved(tmp_path):
    remember(str(tmp_path), 'Mo', np.array([MO]))
    samples = remember(str(tmp_path), 'Mo', np.array([MO_TURNED]))
    assert samples.tolist() == [MO.tolist(), MO_TURNED.tolist()]
    assert load_people(str(tmp_path))['Mo'].shape == (2, 3)


def test_nobody_is_known_when_the_faces_folder_does_not_exist(tmp_path):
    assert load_people(str(tmp_path / 'missing')) == {}


def test_names_are_tidied():
    assert usable_name('  Mo ') == 'Mo'
    assert usable_name('Mary  Ann') == 'Mary Ann'
    assert usable_name("O'Brien-Smith") == "O'Brien-Smith"
    assert usable_name('علی') == 'علی'


def test_names_that_cannot_be_file_names_are_refused():
    assert usable_name('') is None
    assert usable_name('   ') is None
    assert usable_name('../Mo') is None
    assert usable_name('a/b') is None
    assert usable_name('stranger') is None
