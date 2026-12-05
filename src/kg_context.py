from rdflib import RDFS , RDF

from queries import MED
from kg_linking import load_cache

# Everything here describes only what the KG states (closed-world data).
# A symptom not linked to a patient means "unknown", not "absent".
# Names are the local individual names (Fever, SoreThroat, ...), never IRIs.
# Readable names ("Sore throat") are only for text generation.


def _name(uri):
    return str(uri).split("#")[-1]

def all_symptoms(graph):
    """Return every symptom name (physical and psychological)."""
    names = set()
    for cls in (MED.PhysicalSymptom, MED.PsychologicalSymptom):
        names |= {_name(s) for s in graph.subjects(RDF.type, cls)}
    return frozenset(names)

def all_diseases(graph):
    # Individuals are typed with a subclass (Infectious / NonInfectious),
    # so follow rdfs:subClassOf* up to Disease.
    query = """
        SELECT DISTINCT ?d
        WHERE { ?d a/rdfs:subClassOf* med:Disease . }
    """
    rows = graph.query(query, initNs={"med": MED, "rdfs": RDFS})
    names = {_name(row["d"]) for row in rows}

    # Fallback if the subclass chain is not followed by rdflib:
    # merge the two subclasses explicitly.
    if not names:
        for cls in (MED.InfectiousDisease, MED.NonInfectiousDisease):
            names |= {_name(d) for d in graph.subjects(None, cls)}

    return frozenset(names)


def build_disease_symptoms(graph):
    disease_symptoms = {d: set() for d in all_diseases(graph)}

    for disease, symptom in graph.subject_objects(MED.diseaseHasSymptom):
        name = _name(disease)
        if name in disease_symptoms:
            disease_symptoms[name].add(_name(symptom))

    return disease_symptoms


def build_counts(disease_symptoms):
    counts = {}
    for symptoms in disease_symptoms.values():
        for symptom in symptoms:
            counts[symptom] = counts.get(symptom, 0) + 1
    return counts


def patient_symptoms(graph, patient):
    return sorted(_name(s) for s in graph.objects(MED[patient], MED.hasSymptom))


def build_disease_info(cache, diseases):
    info = {}
    for disease in diseases:
        data = cache.get(disease) or {}
        info[disease] = {
            "description": data.get("description"),
            "icd10": data.get("icd10", []),
            "qid": data.get("qid"),
        }
    return info


def build_context(graph, patient, cache=None):
    if cache is None:
        cache = load_cache()

    disease_symptoms = build_disease_symptoms(graph)
    omega = frozenset(disease_symptoms)

    return {
        "patient": patient,
        "omega": omega,
        "disease_symptoms": disease_symptoms,
        "counts": build_counts(disease_symptoms),
        "symptoms": patient_symptoms(graph, patient),
        "all_symptoms": all_symptoms(graph),
        "info": build_disease_info(cache, omega),
    }