from nlu import readable

K_LOW = 0.2      # below: sources agree
K_HIGH = 0.5     # above: symptoms point in different directions
WIDE_INTERVAL = 0.5

DISCLAIMER = ("This is a knowledge-base ranking with illustrative numbers, "
              "not a medical diagnosis.")


def _top_group(scores, tol=1e-6, limit=4):
    """Diseases tied for the best score, and that score."""
    if not scores:
        return [], 0.0
    best = max(scores.values())
    group = sorted(d for d, v in scores.items() if abs(v - best) < tol)
    return group[:limit], best


def _names(diseases):
    return ", ".join(diseases)


def _disease_line(disease, ctx):
    info = ctx["info"].get(disease, {})
    parts = [disease]
    if info.get("qid"):
        parts.append(f"Wikidata {info['qid']}")
    if info.get("icd10"):
        parts.append("ICD-10 " + ", ".join(info["icd10"]))
    line = " (" + "; ".join(parts[1:]) + ")" if len(parts) > 1 else ""
    text = disease + line
    if info.get("description"):
        text += f": {info['description']}"
    return text


def _conflict_sentence(K):
    if K < K_LOW:
        return f"Conflict K = {K:.2f}: the symptoms agree with each other."
    if K < K_HIGH:
        return f"Conflict K = {K:.2f}: moderate conflict between the symptoms."
    return (f"Conflict K = {K:.2f}: the symptoms point in different "
            f"directions, so the result is less reliable.")


def _attention_sentence(ctx, analysis):
    weights = analysis.get("weights") or {}
    if len(weights) < 2:
        return None
    symptom = max(weights, key=weights.get)
    n = ctx["counts"].get(symptom, 0)
    if n == 1:
        owner = next(d for d, s in ctx["disease_symptoms"].items() if symptom in s)
        why = f"only {owner} has it"
    else:
        why = f"{n} diseases have it"
    return (f"Attention gives the most weight to {readable(symptom)} "
            f"({weights[symptom]:.0%}) because {why}.")


def gen_diagnose(ctx, analysis):
    patient, symptoms = ctx["patient"], ctx["symptoms"]

    if not symptoms:
        return (f"No symptom is recorded for {patient}, so there is nothing to rank. "
                f"In an open world this means unknown, not healthy.")

    known = [s for s in symptoms if ctx["counts"].get(s, 0) > 0]
    if not known:
        return (f"None of the symptoms of {patient} ({', '.join(map(readable, symptoms))}) "
                f"is linked to a disease in the knowledge base, so I cannot rank diseases.")

    lines = [f"Observed symptoms of {patient}: {', '.join(map(readable, symptoms))}."]

    ignored = [s for s in symptoms if s not in known]
    if ignored:
        lines.append("Ignored (no disease linked): " + ", ".join(map(readable, ignored)) + ".")

    # Dempster-Shafer (main ranking)
    ds = analysis["ds"]
    top, p = _top_group(ds["betp"])
    if len(top) > 1:
        lines.append(f"Dempster-Shafer cannot separate: {_names(top)} (tied at {p:.0%}).")
    else:
        lines.append(f"Dempster-Shafer favours {top[0]} ({p:.0%}).")

    bel, pl = ds["bel_pl"][top[0]]
    lines.append(f"Belief interval for {top[0]}: [{bel:.2f}, {pl:.2f}]"
                 + (" (wide: the evidence does not single it out)."
                    if pl - bel > WIDE_INTERVAL else "."))
    lines.append(_conflict_sentence(ds["K"]))

    # Bayes and crisp, for comparison
    b_top, b_p = _top_group(analysis["bayes"])
    lines.append(f"Bayes favours {_names(b_top)} ({b_p:.0%}).")

    crisp = sorted(analysis["crisp"].items(), key=lambda kv: (-kv[1][0], kv[1][1]))
    if crisp:
        best = crisp[0][1]
        tied = sorted(d for d, v in crisp if v == best)
        m, t = best
        if len(tied) > 1:
            lines.append(f"Crisp match: {_names(tied)} tie ({m}/{t} of their symptoms observed).")
        else:
            lines.append(f"Crisp match: {tied[0]} ({m}/{t} of its symptoms observed).")

    # Attention
    att = analysis.get("ds_att")
    if att:
        sentence = _attention_sentence(ctx, analysis)
        if sentence:
            lines.append(sentence)
        a_top, a_p = _top_group(att["betp"])
        if a_top != top:
            lines.append(f"With attention the ranking changes: {_names(a_top)} ({a_p:.0%}).")
        else:
            lines.append(f"With attention the top candidates stay the same "
                         f"({_names(a_top)}: {p:.0%} -> {a_p:.0%}).")

    lines.append("")
    lines.append("Details:")
    for disease in top:
        lines.append("  - " + _disease_line(disease, ctx))

    lines.append("")
    lines.append(DISCLAIMER)
    return "\n".join(lines)


def gen_describe(disease, ctx):
    return _disease_line(disease, ctx)


def gen_list_symptoms(disease, ctx):
    symptoms = sorted(ctx["disease_symptoms"].get(disease, []))
    if not symptoms:
        return (f"The knowledge base lists no symptom for {disease}. "
                f"That means unknown, not that it has none.")
    return f"Symptoms of {disease} in the knowledge base: {', '.join(map(readable, symptoms))}."


def gen_treatment(diseases):
    about = f" for {_names(diseases)}" if diseases else ""
    return (f"I cannot answer that: the knowledge base has no treatment data{about}. "
            f"Please ask a health professional.")


def gen_unknown():
    return ("I did not understand the question. I can rank diseases from symptoms, "
            "describe a disease, or list its symptoms.")


def generate(understood, ctx, analysis=None):
    intent = understood["intent"]
    diseases = understood["diseases"]

    if intent == "treatment":
        return gen_treatment(diseases)
    if intent == "list_symptoms":
        return "\n".join(gen_list_symptoms(d, ctx) for d in diseases)
    if intent == "describe_disease":
        return "\n".join(gen_describe(d, ctx) for d in diseases)
    if intent == "diagnose" and analysis is not None:
        return gen_diagnose(ctx, analysis)
    return gen_unknown()