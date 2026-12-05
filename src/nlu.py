import re

# Intent detection by keywords, entity extraction by name matching.
# Not a language model: only the question types designed here are understood.

# Extra words people use -> individual names in the KG
SYMPTOM_SYNONYMS = {
    "temperature": "Fever", "feverish": "Fever",
    "tired": "Fatigue", "tiredness": "Fatigue", "exhausted": "Fatigue",
    "throat pain": "SoreThroat",
    "myalgia": "MusclePain", "muscle ache": "MusclePain",
    "short of breath": "ShortnessOfBreath", "breathless": "ShortnessOfBreath",
    "nauseous": "Nausea",
    "thirsty": "Polydipsia", "thirst": "Polydipsia",
    "anxious": "Anxiety", "depressed": "DepressedMood", "sad": "DepressedMood",
}

DISEASE_SYNONYMS = {
    "flu": "Influenza", "common cold": "Cold", "tb": "Tuberculosis",
    "varicella": "Chickenpox", "rubeola": "Measles",
    "high blood pressure": "Hypertension", "diabetes mellitus": "Diabetes",
}

TREATMENT_WORDS = ("treat", "cure", "medicine", "medication", "drug",
                   "therapy", "prescri", "dose", "dosage", "vaccine")
SYMPTOM_LIST_WORDS = ("symptom", "signs")
DESCRIBE_WORDS = ("what is", "what's", "describe", "tell me about",
                  "explain", "definition", "icd")
DIAGNOSE_WORDS = ("diagnos", "what could", "might have", "may have",
                  "which disease", "what disease", "what does", "could have")


def readable(name):
    return re.sub(r"(?<!^)(?=[A-Z])", " ", name).lower()


def _normalize(text):
    return re.sub(r"[^a-z0-9' ]+", " ", text.lower())


def _contains(text, term):
    return re.search(r"\b" + re.escape(term) + r"(?:s|es|ing|ed)?\b", text) is not None


def extract_entities(text, ctx):
    text = _normalize(text)

    symptom_names = ctx.get("all_symptoms") or ctx["counts"].keys()
    symptom_terms = {readable(s): s for s in symptom_names}
    symptom_terms.update(SYMPTOM_SYNONYMS)

    disease_terms = {d.lower(): d for d in ctx["omega"]}
    disease_terms.update(DISEASE_SYNONYMS)

    symptoms = {name for term, name in symptom_terms.items()
                if name in symptom_names and _contains(text, term)}
    diseases = {name for term, name in disease_terms.items()
                if name in ctx["omega"] and _contains(text, term)}

    return {"symptoms": sorted(symptoms), "diseases": sorted(diseases)}


def detect_intent(text, entities, has_patient=False):
    text = _normalize(text)
    has = lambda words: any(w in text for w in words)

    if has(TREATMENT_WORDS):
        return "treatment"                      # the KG has no treatment data

    if entities["diseases"] and has(SYMPTOM_LIST_WORDS):
        return "list_symptoms"

    if entities["diseases"] and has(DESCRIBE_WORDS):
        return "describe_disease"

    if has_patient or entities["symptoms"] or has(DIAGNOSE_WORDS):
        return "diagnose"

    return "unknown"


def understand(text, ctx, has_patient=False):
    entities = extract_entities(text, ctx)
    entities["intent"] = detect_intent(text, entities, has_patient)
    return entities