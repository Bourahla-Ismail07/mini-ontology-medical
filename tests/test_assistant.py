"""The whole pipeline on the five demo cases (needs the ontology and the cache)."""
import pytest

from assistant import answer, analyse


def ask(graph, cache, question, patient=None):
    return answer(question, graph, patient, cache)


def test_patient_004_fever_and_cough(graph, cache):
    r = ask(graph, cache, "What could this patient have?", "Patient_004")
    a = r["analysis"]
    assert r["intent"] == "diagnose"
    assert a["ds"]["K"] == pytest.approx(0)
    betp = a["ds"]["betp"]
    assert betp["Measles"] == pytest.approx(0.2898, abs=1e-3)
    assert betp["Influenza"] == pytest.approx(betp["Tuberculosis"])
    assert next(iter(a["bayes"])) == "Measles"
    assert a["bayes"]["Measles"] == pytest.approx(0.531, abs=2e-3)
    assert a["crisp"]["Measles"] == (2, 2)
    assert "cannot separate" in r["answer"]


def test_patient_002_headache_and_nausea(graph, cache):
    r = ask(graph, cache, "What could this patient have?", "Patient_002")
    a = r["analysis"]
    assert max(a["ds"]["betp"], key=a["ds"]["betp"].get) == "Migraine"
    assert a["ds"]["betp"]["Migraine"] == pytest.approx(0.8444, abs=2e-3)
    bel, pl = a["ds"]["bel_pl"]["Migraine"]
    assert bel == pytest.approx(0.80, abs=1e-3) and pl == pytest.approx(1.0)


def test_patient_005_has_nothing_to_rank(graph, cache):
    r = ask(graph, cache, "What could this patient have?", "Patient_005")
    assert r["symptoms"] == []
    assert "nothing to rank" in r["answer"]


def test_symptoms_typed_in_the_question_conflict(graph, cache):
    r = ask(graph, cache, "I have a fever and I am short of breath")
    a = r["analysis"]
    assert r["symptoms"] == ["Fever", "ShortnessOfBreath"]
    assert a["ds"]["K"] == pytest.approx(0.64, abs=1e-3)
    assert a["ds_att"]["K"] == pytest.approx(0.304, abs=1e-3)
    assert a["ds"]["betp"]["Asthma"] == pytest.approx(0.457, abs=2e-3)
    assert a["ds_att"]["betp"]["Asthma"] == pytest.approx(0.9335, abs=2e-3)   # attention raises it
    assert "different directions" in r["answer"]
    assert "only Asthma has it" in r["answer"]


def test_treatment_question_is_refused(graph, cache):
    r = ask(graph, cache, "What is the treatment for flu?")
    assert r["intent"] == "treatment"
    assert r["analysis"] is None
    assert "no treatment data" in r["answer"]


def test_analyse_returns_nothing_without_usable_symptoms(ctx):
    assert analyse({**ctx, "symptoms": []}) == {}
    assert analyse({**ctx, "symptoms": ["Anxiety"]}) == {}   # in no disease


def test_describe_and_list_intents(graph, cache):
    assert "Wikidata Q35869" in ask(graph, cache, "Tell me about asthma")["answer"]
    assert "cough" in ask(graph, cache, "What are the symptoms of measles?")["answer"]
