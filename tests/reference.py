"""Hand-written reference data shared by the tests (no ontology, no network)."""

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

COUNTS = {}
for _symptoms in DISEASES.values():
    for _s in _symptoms:
        COUNTS[_s] = COUNTS.get(_s, 0) + 1


def with_symptom(symptom):
    """Set of diseases having the symptom."""
    return {d for d, syms in DISEASES.items() if symptom in syms}
