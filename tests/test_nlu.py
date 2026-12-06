"""Intent detection and entity extraction."""
import pytest

from nlu import understand, readable


@pytest.mark.parametrize("text, intent, symptoms, diseases, has_patient", [
    ("What could this patient have?", "diagnose", [], [], True),
    ("I have a fever and a bad cough", "diagnose", ["Cough", "Fever"], [], False),
    ("I feel tired and short of breath", "diagnose", ["Fatigue", "ShortnessOfBreath"], [], False),
    ("What are the symptoms of flu?", "list_symptoms", [], ["Influenza"], False),
    ("Tell me about asthma", "describe_disease", [], ["Asthma"], False),
    ("What is the treatment for flu?", "treatment", [], ["Influenza"], False),
    ("hello there", "unknown", [], [], False),
])
def test_understand(ctx, text, intent, symptoms, diseases, has_patient):
    u = understand(text, ctx, has_patient)
    assert u["intent"] == intent
    assert u["symptoms"] == symptoms
    assert u["diseases"] == diseases


def test_treatment_is_checked_before_everything_else(ctx):
    assert understand("Which medicine cures a cough?", ctx)["intent"] == "treatment"


def test_known_limit_negation_is_not_handled(ctx):
    # documented limit: "no fever" still extracts Fever
    assert understand("I have no fever", ctx)["symptoms"] == ["Fever"]


def test_readable():
    assert readable("SoreThroat") == "sore throat"
    assert readable("Fever") == "fever"
