"""Local SPARQL queries on the inferred ontology."""
from queries import diseases_by_symptom, candidate_diseases, patients_by_class


def test_diseases_with_fever(graph):
    assert diseases_by_symptom(graph, "Fever") == [
        ("Chickenpox",), ("Influenza",), ("Measles",), ("Tuberculosis",)
    ]


def test_candidates_for_patient_004(graph):
    rows = candidate_diseases(graph, "Patient_004")
    assert rows[0] == ("Measles", "2/2")          # strongest match first
    ratios = dict(rows)
    assert ratios["Tuberculosis"] == "2/3"
    assert ratios["Influenza"] == "2/5"
    assert "Hypertension" not in ratios           # no symptom: never a candidate


def test_unknown_patient_has_no_candidates(graph):
    assert candidate_diseases(graph, "Nobody") == []


def test_reasoner_results_are_in_the_saved_file(graph):
    adults = [name for (name,) in patients_by_class(graph, "AdultPatient")]
    children = [name for (name,) in patients_by_class(graph, "ChildPatient")]
    assert adults == ["Patient_001", "Patient_002", "Patient_004"]   # 004 was inferred
    assert children == ["Patient_003", "Patient_005"]                # 005 was inferred
