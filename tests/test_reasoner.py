"""Needs Java and HermiT: build the ontology and run the reasoner for real.
Skip with:  pytest -m "not slow"
"""
import shutil

import pytest

pytestmark = [
    pytest.mark.slow,
    pytest.mark.skipif(shutil.which("java") is None, reason="Java is not installed"),
]


@pytest.fixture(scope="module")
def reasoned():
    from build_ontology import build
    from reasoner import run_reasoner
    onto = build()
    run_reasoner(onto)
    return onto


def test_defined_classes_classify_patients_from_their_age(reasoned):
    assert reasoned.AdultPatient in reasoned.Patient_004.is_a     # age 40
    assert reasoned.ChildPatient in reasoned.Patient_005.is_a     # age 7


def test_asserted_patients_keep_their_class(reasoned):
    assert reasoned.AdultPatient in reasoned.Patient_001.is_a
    assert reasoned.ChildPatient in reasoned.Patient_003.is_a


def test_both_contradictions_are_detected(reasoned, capsys):
    from reasoner import test_inconsistency
    test_inconsistency(reasoned)
    assert "2/2 inconsistency tests passed" in capsys.readouterr().out
