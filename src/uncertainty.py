import math

from config import (
    BASE_RELIABILITY,
    MAX_RELIABILITY,
    LIKELIHOOD_PRESENT,
    LIKELIHOOD_ABSENT,
    ATTENTION_TEMPERATURE,
)

# Data representation:
#   frame (omega)   : frozenset of disease names
#   mass function   : dict {frozenset of diseases: mass}
#   vacuous mass    : {omega: 1.0}  ("I know nothing")
# The frame is always passed as a parameter (never a global), so the
# module works for any frame, including the Pierre/Jean/Marie slide example.

def mass_from_symptom(diseases_with_it, omega, reliability):
    omega = frozenset(omega)
    diseases_with_it = frozenset(diseases_with_it) & omega  # ignore unknown names

    # No useful information: total ignorance (a fresh dict every time).
    if not diseases_with_it or diseases_with_it == omega:
        return {omega: 1.0}

    # Never allow full certainty, never a negative value.
    reliability = max(0.0, min(reliability, MAX_RELIABILITY))

    return {
        diseases_with_it: reliability,
        omega: 1.0 - reliability,
    }


def dempster_combine(m1, m2):
    """Dempster's rule. Returns (combined mass, conflict K)."""
    result = {}
    K = 0.0

    for B, mass_b in m1.items():
        for C, mass_c in m2.items():
            intersection = B & C
            product = mass_b * mass_c

            if not intersection:
                K += product
            else:
                result[intersection] = result.get(intersection, 0.0) + product

    if K >= 1.0:
        raise ValueError("Total conflict: the sources contradict each other.")

    return {A: value / (1.0 - K) for A, value in result.items()}, K


def combine_all(masses, omega):
    if not masses:
        return {frozenset(omega): 1.0}, 0.0

    result = masses[0]
    max_conflict = 0.0

    for mass in masses[1:]:
        result, K = dempster_combine(result, mass)
        max_conflict = max(max_conflict, K)

    return result, max_conflict


def belief(m, A):
    """Bel(A): sum of the masses of all subsets of A (minimum credible)."""
    A = frozenset(A)
    return sum(mass for B, mass in m.items() if B.issubset(A))


def plausibility(m, A):
    """Pl(A): sum of the masses of all sets intersecting A (maximum credible)."""
    A = frozenset(A)
    return sum(mass for B, mass in m.items() if B & A)


def pignistic(m, omega):
    """BetP(x): spreads each mass equally over the diseases of its set."""
    probabilities = {disease: 0.0 for disease in frozenset(omega)}

    for B, mass in m.items():
        if not B:
            continue
        share = mass / len(B)
        for disease in B:
            probabilities[disease] += share

    return probabilities

def bayes_rank(symptoms, disease_symptoms, likelihood_mode="fixed"):
    if likelihood_mode not in ("fixed", "size_aware"):
        raise ValueError("likelihood_mode must be 'fixed' or 'size_aware'.")

    if not disease_symptoms:
        return {}

    prior = 1.0 / len(disease_symptoms)  # uniform prior
    scores = {}

    for disease, known in disease_symptoms.items():
        known = set(known)
        score = prior

        for symptom in symptoms:
            if symptom in known:
                if likelihood_mode == "fixed":
                    likelihood = LIKELIHOOD_PRESENT
                else:
                    likelihood = LIKELIHOOD_PRESENT / len(known)
            else:
                likelihood = LIKELIHOOD_ABSENT

            score *= likelihood

        scores[disease] = score

    total = sum(scores.values())
    if total == 0:
        raise ValueError("Cannot normalize posterior probabilities.")

    posterior = {d: s / total for d, s in scores.items()}

    return dict(sorted(posterior.items(), key=lambda item: item[1], reverse=True))

def attention_weights(symptoms, counts, n_diseases, temperature=ATTENTION_TEMPERATURE):
    if not symptoms or n_diseases <= 0:
        return {}

    if temperature <= 0:
        raise ValueError("Temperature must be greater than zero.")

    scores = {}
    for symptom in symptoms:
        n_i = counts.get(symptom, 0)
        if n_i <= 0:
            continue
        scores[symptom] = math.log(n_diseases / n_i) / temperature

    if not scores:
        return {}

    # numerically stable softmax
    max_score = max(scores.values())
    exp_scores = {s: math.exp(v - max_score) for s, v in scores.items()}
    total = sum(exp_scores.values())

    return {s: v / total for s, v in exp_scores.items()}


def attention_reliabilities(weights):
    k = len(weights)
    if k == 0:
        return {}

    return {
        symptom: min(MAX_RELIABILITY, BASE_RELIABILITY * k * w)
        for symptom, w in weights.items()
    }