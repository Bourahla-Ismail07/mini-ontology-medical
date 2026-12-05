from uncertainty import (
    mass_from_symptom, dempster_combine, combine_all, belief,
    plausibility, pignistic, bayes_rank,
    attention_weights, attention_reliabilities,
)

DISEASES = {
    "Influenza":    {"Fever", "Cough", "Headache", "Fatigue", "MusclePain"},
    "Cold":         {"Cough", "SoreThroat", "Headache", "Fatigue"},
    "Tuberculosis": {"Cough", "Fever", "Fatigue"},
    "Chickenpox":   {"Fever", "Headache", "Fatigue"},
    "Measles":      {"Fever", "Cough"},
    "Diabetes":     {"Polyuria", "Polydipsia", "Polyphagia", "Fatigue"},
    "Hypertension": set(),
    "Asthma":       {"Cough", "ShortnessOfBreath"},
    "Migraine":     {"Headache", "Nausea"},
}
OMEGA = frozenset(DISEASES)
N = len(DISEASES)

def with_symptom(s):
    return {d for d, syms in DISEASES.items() if s in syms}

COUNTS = {}
for syms in DISEASES.values():
    for s in syms:
        COUNTS[s] = COUNTS.get(s, 0) + 1

def close(a, b, tol=1e-3):
    return abs(a - b) < tol

def test_slide_example():
    om = frozenset({"Pierre", "Jean", "Marie"})
    m1 = mass_from_symptom(["Pierre", "Jean"], om, 0.8)
    m2 = mass_from_symptom(["Jean", "Marie"], om, 0.6)
    r, K = dempster_combine(m1, m2)
    assert close(K, 0)
    assert close(r[frozenset({"Jean"})], 0.48)
    assert close(r[frozenset({"Jean", "Marie"})], 0.12)
    assert close(r[frozenset({"Pierre", "Jean"})], 0.32)
    assert close(r[om], 0.08)

def test_fever_cough():
    ms = [mass_from_symptom(with_symptom(s), OMEGA, 0.8) for s in ("Fever", "Cough")]
    r, K = combine_all(ms, OMEGA)
    assert close(K, 0)
    assert close(r[frozenset({"Influenza", "Tuberculosis", "Measles"})], 0.64)
    bet = pignistic(r, OMEGA)
    assert close(bet["Measles"], 0.2898, 1e-3)
    assert close(bet["Chickenpox"], 0.0444, 1e-3)
    assert close(bet["Cold"], 0.0364, 1e-3)
    assert close(sum(bet.values()), 1.0, 1e-9)
    assert close(belief(r, {"Measles"}), 0.0)
    assert close(plausibility(r, {"Measles"}), 1.0)

def test_conflict():
    ms = [mass_from_symptom(with_symptom(s), OMEGA, 0.8)
          for s in ("Fever", "ShortnessOfBreath")]
    r, K = combine_all(ms, OMEGA)
    assert close(K, 0.64)
    assert close(r[frozenset({"Asthma"})], 0.444)

def test_bayes():
    fixed = bayes_rank(["Fever", "Cough"], DISEASES, "fixed")
    assert close(fixed["Measles"], 0.3149) and close(fixed["Influenza"], 0.3149)
    sized = bayes_rank(["Fever", "Cough"], DISEASES, "size_aware")
    assert close(sized["Measles"], 0.531, 2e-3)
    assert sized["Measles"] > sized["Tuberculosis"] > sized["Influenza"]
    empty = bayes_rank([], DISEASES)
    assert all(close(v, 1 / N) for v in empty.values())

def test_attention():
    w = attention_weights(["Fever", "Cough"], COUNTS, N)
    r = attention_reliabilities(w)
    assert close(w["Fever"], 0.556) and close(w["Cough"], 0.444)
    assert close(r["Fever"], 0.889) and close(r["Cough"], 0.711)

    w = attention_weights(["Fever", "ShortnessOfBreath"], COUNTS, N)
    r = attention_reliabilities(w)
    assert close(w["Fever"], 0.2) and close(w["ShortnessOfBreath"], 0.8)
    assert close(r["Fever"], 0.32) and close(r["ShortnessOfBreath"], 0.95)

    ms = [mass_from_symptom(with_symptom(s), OMEGA, r[s]) for s in r]
    res, K = combine_all(ms, OMEGA)
    assert close(K, 0.304)
    assert close(res[frozenset({"Asthma"})], 0.928)
    assert close(res[OMEGA], 0.049)

def test_empty_cases():
    assert attention_weights([], COUNTS, N) == {}
    assert attention_reliabilities({}) == {}
    res, K = combine_all([], OMEGA)
    assert res == {OMEGA: 1.0} and K == 0.0

from queries import load_local_graph
from kg_context import build_context
from test_uncertainty import DISEASES, COUNTS


def test_context():
    graph = load_local_graph()
    ctx = build_context(graph, "Patient_004")

    assert len(ctx["omega"]) == 9
    assert ctx["disease_symptoms"] == DISEASES      # includes Hypertension = set()
    assert ctx["counts"] == COUNTS
    assert ctx["symptoms"] == ["Cough", "Fever"]
    assert build_context(graph, "Patient_005")["symptoms"] == []
    assert build_context(graph, "Patient_002")["symptoms"] == ["Headache", "Nausea"]

    flu = ctx["info"]["Influenza"]
    assert flu["qid"] == "Q2840" and flu["icd10"] == ["J10", "J11", "J9"]
    assert ctx["info"]["Hypertension"]["icd10"] == ["I10-I1515."]   # stored as received



if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print(f"[PASS] {name}")
    test_context()
    print("[PASS] test_context")