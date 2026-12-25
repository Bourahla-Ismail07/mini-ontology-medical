import json

from config import ASSISTANT_RESULTS_FILE
from kg_context import build_context
from kg_linking import load_cache
from nlu import understand
from generator import generate
from llm import LLM_INTENTS, reword
from queries import load_local_graph
from uncertainty import (
    mass_from_symptom, combine_all, belief, plausibility, pignistic,
    bayes_rank, attention_weights, attention_reliabilities,
)
from config import BASE_RELIABILITY

# size_aware breaks the ties that the fixed likelihood cannot
BAYES_MODE = "size_aware"


def _run_ds(symptoms, reliabilities, ctx):
    """Dempster-Shafer: one mass per symptom, combined, then the measures."""
    omega = ctx["omega"]
    masses = []
    for symptom in symptoms:
        with_it = {d for d, syms in ctx["disease_symptoms"].items() if symptom in syms}
        masses.append(mass_from_symptom(with_it, omega, reliabilities[symptom]))

    combined, K = combine_all(masses, omega)

    return {
        "betp": pignistic(combined, omega),
        "bel_pl": {d: (belief(combined, {d}), plausibility(combined, {d}))
                   for d in omega},
        "K": K,
    }


def analyse(ctx):
    """Build the `analysis` dict that generator.py expects.

    Only symptoms linked to at least one disease are used; the others carry
    no information for the ranking (the generator reports them as ignored).
    """
    symptoms = [s for s in ctx["symptoms"] if ctx["counts"].get(s, 0) > 0]
    if not symptoms:
        return {}

    observed = set(symptoms)
    crisp = {}
    for disease, syms in ctx["disease_symptoms"].items():
        matches = len(observed & syms)
        if matches:
            crisp[disease] = (matches, len(syms))

    # D-S with the fixed reliability (baseline)
    fixed = {s: BASE_RELIABILITY for s in symptoms}

    # D-S with attention-style weighting
    weights = attention_weights(symptoms, ctx["counts"], len(ctx["omega"]))
    attention = attention_reliabilities(weights)

    return {
        "crisp": crisp,
        "bayes": bayes_rank(symptoms, ctx["disease_symptoms"], BAYES_MODE),
        "ds": _run_ds(symptoms, fixed, ctx),
        "ds_att": _run_ds(symptoms, attention, ctx),
        "weights": weights,
    }


def answer(question, graph, patient=None, cache=None, use_llm=False):
    """Layers 1 to 4. `patient` is optional: symptoms can be typed in the question."""
    ctx = build_context(graph, patient or "Anonymous", cache)
    ctx["patient"] = patient or "the user"

    understood = understand(question, ctx, has_patient=patient is not None)

    # symptoms of the patient (KG) + symptoms typed in the question
    ctx["symptoms"] = sorted(set(ctx["symptoms"]) | set(understood["symptoms"]))

    analysis = analyse(ctx) if understood["intent"] == "diagnose" else None
    text = generate(understood, ctx, analysis)

    used_llm, note = False, None
    # treatment and unknown questions never reach the model (nor do empty rankings)
    if use_llm and understood["intent"] in LLM_INTENTS and analysis != {}:
        required = understood["diseases"]
        if analysis:
            betp = analysis["ds"]["betp"]
            best = max(betp.values())
            required = sorted(d for d in betp if best - betp[d] < 1e-6)[:4]
        text, used_llm, note = reword(question, text, ctx["omega"], required)

    return {
        "llm": used_llm,
        "llm_note": note,
        "question": question,
        "patient": patient,
        "intent": understood["intent"],
        "symptoms": ctx["symptoms"],
        "answer": text,
        "analysis": analysis,
    }


def compare_rankers(analysis, limit=6):
    """Print the four rankers side by side."""
    if not analysis:
        return

    ds = analysis["ds"]["betp"]
    att = analysis["ds_att"]["betp"]
    bayes = analysis["bayes"]
    order = sorted(ds, key=lambda d: (-ds[d], -bayes[d]))[:limit]

    print(f"\n  {'Disease':<14}{'Crisp':>7}{'Bayes':>8}{'D-S':>8}{'D-S+att':>9}")
    for d in order:
        m, t = analysis["crisp"].get(d, (0, 0))
        crisp = f"{m}/{t}" if t else "-"
        print(f"  {d:<14}{crisp:>7}{bayes[d]:>8.0%}{ds[d]:>8.0%}{att[d]:>9.0%}")
    print(f"  K (fixed) = {analysis['ds']['K']:.2f}   K (attention) = {analysis['ds_att']['K']:.2f}")


def save_results(results):
    ASSISTANT_RESULTS_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(ASSISTANT_RESULTS_FILE, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=4, ensure_ascii=False)
    print(f"\nAssistant results saved to: {ASSISTANT_RESULTS_FILE}")


TEST_CASES = [
    ("Patient_004 (Fever, Cough)", "What could this patient have?", "Patient_004"),
    ("Patient_002 (Headache, Nausea)", "What could this patient have?", "Patient_002"),
    ("Patient_005 (no symptom)", "What could this patient have?", "Patient_005"),
    ("Conflicting symptoms (typed)", "I have a fever and I am short of breath", None),
    ("Guardrail: treatment", "What is the treatment for flu?", None),
]


def run_test_cases():
    print("\nKNOWLEDGE-BASED ASSISTANT :")
    graph = load_local_graph()
    cache = load_cache()
    results = []

    for label, question, patient in TEST_CASES:
        print(f"\n=== {label} ===")
        print(f"Q: {question}")
        result = answer(question, graph, patient, cache)
        print(result["answer"])
        compare_rankers(result["analysis"])
        result["case"] = label
        results.append(result)

    save_results(results)
    return results