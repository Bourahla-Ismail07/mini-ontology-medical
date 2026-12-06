"""Pure maths: Dempster-Shafer, Bayes, attention-style weighting."""
import pytest

from config import BASE_RELIABILITY, MAX_RELIABILITY
from reference import DISEASES, OMEGA, N, COUNTS, with_symptom
from uncertainty import (
    mass_from_symptom, dempster_combine, combine_all, belief, plausibility,
    pignistic, bayes_rank, attention_weights, attention_reliabilities,
)


def fs(*names):
    return frozenset(names)


# ---------------- Dempster-Shafer ----------------

def test_course_example_pierre_jean_marie():
    om = fs("Pierre", "Jean", "Marie")
    m1 = mass_from_symptom(["Pierre", "Jean"], om, 0.8)
    m2 = mass_from_symptom(["Jean", "Marie"], om, 0.6)
    result, K = dempster_combine(m1, m2)
    assert K == pytest.approx(0)
    assert result[fs("Jean")] == pytest.approx(0.48)
    assert result[fs("Jean", "Marie")] == pytest.approx(0.12)
    assert result[fs("Pierre", "Jean")] == pytest.approx(0.32)
    assert result[om] == pytest.approx(0.08)


def test_masses_sum_to_one_after_combination():
    ms = [mass_from_symptom(with_symptom(s), OMEGA, 0.8) for s in ("Fever", "Cough", "Headache")]
    result, _ = combine_all(ms, OMEGA)
    assert sum(result.values()) == pytest.approx(1.0)


def test_mass_from_symptom_edge_cases():
    assert mass_from_symptom([], OMEGA, 0.8) == {OMEGA: 1.0}          # no disease: ignorance
    assert mass_from_symptom(OMEGA, OMEGA, 0.8) == {OMEGA: 1.0}       # all diseases: ignorance
    m = mass_from_symptom({"Measles", "NotADisease"}, OMEGA, 0.8)     # unknown names ignored
    assert m == {fs("Measles"): pytest.approx(0.8), OMEGA: pytest.approx(0.2)}


def test_reliability_is_capped():
    m = mass_from_symptom(with_symptom("Fever"), OMEGA, 1.0)
    assert m[frozenset(with_symptom("Fever"))] == pytest.approx(MAX_RELIABILITY)


def test_total_conflict_raises():
    m1 = {fs("a"): 1.0}
    m2 = {fs("b"): 1.0}
    with pytest.raises(ValueError):
        dempster_combine(m1, m2)


def test_empty_evidence_is_ignorance():
    result, K = combine_all([], OMEGA)
    assert result == {OMEGA: 1.0} and K == 0.0


def test_fever_and_cough():
    ms = [mass_from_symptom(with_symptom(s), OMEGA, 0.8) for s in ("Fever", "Cough")]
    result, K = combine_all(ms, OMEGA)
    assert K == pytest.approx(0)
    assert result[fs("Influenza", "Tuberculosis", "Measles")] == pytest.approx(0.64)

    bet = pignistic(result, OMEGA)
    assert bet["Measles"] == pytest.approx(0.2898, abs=1e-3)
    assert bet["Influenza"] == pytest.approx(bet["Tuberculosis"])      # D-S cannot separate them
    assert bet["Chickenpox"] == pytest.approx(0.0444, abs=1e-3)
    assert bet["Cold"] == pytest.approx(0.0364, abs=1e-3)
    assert sum(bet.values()) == pytest.approx(1.0)


def test_belief_below_plausibility():
    ms = [mass_from_symptom(with_symptom(s), OMEGA, 0.8) for s in ("Fever", "Cough")]
    result, _ = combine_all(ms, OMEGA)
    for d in OMEGA:
        assert belief(result, {d}) <= pignistic(result, OMEGA)[d] + 1e-9
        assert pignistic(result, OMEGA)[d] <= plausibility(result, {d}) + 1e-9
    assert belief(result, {"Measles"}) == pytest.approx(0.0)
    assert plausibility(result, {"Measles"}) == pytest.approx(1.0)


def test_conflicting_symptoms():
    ms = [mass_from_symptom(with_symptom(s), OMEGA, 0.8) for s in ("Fever", "ShortnessOfBreath")]
    result, K = combine_all(ms, OMEGA)
    assert K == pytest.approx(0.64)
    assert result[fs("Asthma")] == pytest.approx(0.444, abs=1e-3)


# ---------------- Bayes ----------------

def test_bayes_fixed_mode_ties():
    post = bayes_rank(["Fever", "Cough"], DISEASES, "fixed")
    assert post["Measles"] == pytest.approx(0.3149, abs=1e-3)
    assert post["Influenza"] == pytest.approx(post["Measles"])
    assert sum(post.values()) == pytest.approx(1.0)


def test_bayes_size_aware_breaks_the_tie():
    post = bayes_rank(["Fever", "Cough"], DISEASES, "size_aware")
    assert post["Measles"] == pytest.approx(0.531, abs=2e-3)
    assert post["Measles"] > post["Tuberculosis"] > post["Influenza"]
    assert list(post)[0] == "Measles"                                  # sorted, best first


def test_bayes_without_symptoms_returns_the_prior():
    post = bayes_rank([], DISEASES)
    assert all(v == pytest.approx(1 / N) for v in post.values())


def test_bayes_rejects_unknown_mode():
    with pytest.raises(ValueError):
        bayes_rank(["Fever"], DISEASES, "magic")


# ---------------- attention-style weighting ----------------

def test_attention_fever_and_cough():
    w = attention_weights(["Fever", "Cough"], COUNTS, N)
    r = attention_reliabilities(w)
    assert w["Fever"] == pytest.approx(0.556, abs=1e-3)
    assert w["Cough"] == pytest.approx(0.444, abs=1e-3)
    assert r["Fever"] == pytest.approx(0.889, abs=1e-3)
    assert r["Cough"] == pytest.approx(0.711, abs=1e-3)


def test_attention_fever_and_shortness_of_breath():
    w = attention_weights(["Fever", "ShortnessOfBreath"], COUNTS, N)
    r = attention_reliabilities(w)
    assert w["Fever"] == pytest.approx(0.2, abs=1e-3)
    assert w["ShortnessOfBreath"] == pytest.approx(0.8, abs=1e-3)
    assert r["Fever"] == pytest.approx(0.32, abs=1e-3)
    assert r["ShortnessOfBreath"] == pytest.approx(MAX_RELIABILITY)    # capped

    ms = [mass_from_symptom(with_symptom(s), OMEGA, r[s]) for s in r]
    result, K = combine_all(ms, OMEGA)
    assert K == pytest.approx(0.304, abs=1e-3)
    assert result[fs("Asthma")] == pytest.approx(0.928, abs=1e-3)


def test_equal_specificity_gives_the_baseline_reliability():
    # Fever and Headache are both in 4 diseases: attention must change nothing
    r = attention_reliabilities(attention_weights(["Fever", "Headache"], COUNTS, N))
    assert r["Fever"] == pytest.approx(BASE_RELIABILITY)
    assert r["Headache"] == pytest.approx(BASE_RELIABILITY)


def test_attention_weights_sum_to_one_and_skip_unknown():
    w = attention_weights(["Fever", "Cough", "Anxiety"], COUNTS, N)   # Anxiety is in no disease
    assert "Anxiety" not in w
    assert sum(w.values()) == pytest.approx(1.0)


def test_attention_edge_cases():
    assert attention_weights([], COUNTS, N) == {}
    assert attention_reliabilities({}) == {}
    with pytest.raises(ValueError):
        attention_weights(["Fever"], COUNTS, N, temperature=0)
