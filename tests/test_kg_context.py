"""Path from the graph and the cache to the structures the engine uses."""
from reference import DISEASES, COUNTS
from kg_context import build_context


def test_structures_match_the_reference_data(ctx):
    assert len(ctx["omega"]) == 9
    assert ctx["disease_symptoms"] == DISEASES       # includes Hypertension = set()
    assert ctx["counts"] == COUNTS
    assert len(ctx["all_symptoms"]) == 13            # includes Anxiety and DepressedMood


def test_patient_symptoms(graph, cache):
    assert build_context(graph, "Patient_004", cache)["symptoms"] == ["Cough", "Fever"]
    assert build_context(graph, "Patient_002", cache)["symptoms"] == ["Headache", "Nausea"]
    assert build_context(graph, "Patient_005", cache)["symptoms"] == []


def test_disease_info_from_the_cache(ctx):
    flu = ctx["info"]["Influenza"]
    assert flu["qid"] == "Q2840"
    assert flu["icd10"] == ["J10", "J11", "J9"]
    assert ctx["info"]["Hypertension"]["icd10"] == ["I10-I1515."]    # stored as received
