"""Templates: wording must follow the numbers. Pure tests, no ontology needed."""
from generator import generate, gen_treatment, gen_unknown, _conflict_sentence

CTX = {
    "patient": "Patient_X",
    "symptoms": ["Cough", "Fever"],
    "counts": {"Cough": 5, "Fever": 4},
    "disease_symptoms": {"Measles": {"Cough", "Fever"}, "Cold": {"Cough"}},
    "info": {"Measles": {"description": "viral disease", "icd10": [], "qid": "Q79793"}},
}


def analysis(betp, K=0.0, bel_pl=None):
    return {
        "crisp": {"Measles": (2, 2), "Cold": (1, 1)},
        "bayes": {"Measles": 0.7, "Cold": 0.3},
        "ds": {"betp": betp, "bel_pl": bel_pl or {d: (0.8, 1.0) for d in betp}, "K": K},
    }


def diagnose(ctx, an):
    return generate({"intent": "diagnose", "diseases": [], "symptoms": ctx["symptoms"]}, ctx, an)


def test_tie_is_reported_as_a_tie():
    text = diagnose(CTX, analysis({"Measles": 0.4, "Cold": 0.4, "Other": 0.2}))
    assert "cannot separate" in text and "Cold" in text and "Measles" in text


def test_single_winner_is_named():
    text = diagnose(CTX, analysis({"Measles": 0.7, "Cold": 0.3}))
    assert "favours Measles" in text
    assert "Wikidata Q79793" in text                      # details come from the cache


def test_wide_belief_interval_is_flagged():
    text = diagnose(CTX, analysis({"Measles": 0.7, "Cold": 0.3}, bel_pl={"Measles": (0.0, 1.0)}))
    assert "wide" in text


def test_conflict_wording_follows_k():
    assert "agree" in _conflict_sentence(0.10)
    assert "moderate" in _conflict_sentence(0.30)
    assert "different directions" in _conflict_sentence(0.70)


def test_no_symptom_means_unknown_not_healthy():
    ctx = {**CTX, "symptoms": []}
    text = diagnose(ctx, {})
    assert "nothing to rank" in text and "unknown, not healthy" in text


def test_symptoms_unknown_to_every_disease():
    ctx = {**CTX, "symptoms": ["Anxiety"], "counts": {"Cough": 5}}
    assert "cannot rank" in diagnose(ctx, {})


def test_treatment_is_refused_and_unknown_is_handled():
    assert "no treatment data for Influenza" in gen_treatment(["Influenza"])
    assert "did not understand" in gen_unknown()
    text = generate({"intent": "treatment", "diseases": [], "symptoms": []}, CTX)
    assert "no treatment data" in text
