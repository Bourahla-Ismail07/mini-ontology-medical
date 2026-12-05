from rdflib import Graph, Namespace
from config import INFERRED_OWL_FILE, ONTOLOGY_IRI

MED = Namespace(ONTOLOGY_IRI + "#")


def _name(uri):
    return str(uri).split("#")[-1]


def load_local_graph():
    graph = Graph()
    graph.parse(str(INFERRED_OWL_FILE), format="xml")

    if len(graph) == 0:
        raise ValueError("No triples were loaded from the inferred ontology.")

    print(f"Triples loaded: {len(graph)}")
    return graph


def diseases_by_symptom(graph, symptom):
    query = f"""
        SELECT DISTINCT ?disease
        WHERE {{ ?disease med:diseaseHasSymptom {MED[symptom].n3()} . }}
        ORDER BY ?disease
    """
    rows = graph.query(query, initNs={"med": MED})
    return [(_name(row["disease"]),) for row in rows]


def candidate_diseases(graph, patient):
    query = f"""
        SELECT ?disease
               (COUNT(DISTINCT ?symptom) AS ?matches)
               (COUNT(DISTINCT ?any) AS ?total)
        WHERE {{
            {MED[patient].n3()} med:hasSymptom ?symptom .
            ?disease med:diseaseHasSymptom ?symptom .
            ?disease med:diseaseHasSymptom ?any .
        }}
        GROUP BY ?disease
        ORDER BY DESC(?matches) ASC(?total)
    """
    rows = graph.query(query, initNs={"med": MED})

    results = []
    for row in rows:
        matches = int(row["matches"])
        total = int(row["total"])
        results.append((_name(row["disease"]), f"{matches}/{total}"))
    return results


def patients_by_class(graph, class_name):
    query = f"""
        SELECT ?patient
        WHERE {{ ?patient a {MED[class_name].n3()} . }}
        ORDER BY ?patient
    """
    rows = graph.query(query)
    return [(_name(row["patient"]),) for row in rows]


def print_results(title, rows):
    print(f"\n{title} :")

    if not rows:
        print("  No results found.")
        return

    for row in rows:
        print("  " + "  |  ".join(row))