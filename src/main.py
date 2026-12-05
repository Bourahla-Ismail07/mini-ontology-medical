
from build_ontology import build

from inspect_ontology import (
    print_class_hierarchy,
    print_individuals,
    print_relations
)

from reasoner import (
    run_reasoner,
    print_inferred_classes,
    check_consistency,
    test_inconsistency,
    save_inferred
)

from queries import (
    load_local_graph, 
    diseases_by_symptom, 
    candidate_diseases, 
    patients_by_class, 
    print_results
)

from kg_linking import link_diseases
from assistant import run_test_cases

ENABLE_ASSISTANT = True


# Enable external knowledge graph integration when needed.
ENABLE_KG_LINKING = True


def main():

    # build ontology
    onto = build()

    # inspect ontology
    print_class_hierarchy(onto)
    print_individuals(onto)
    print_relations(onto)

    # reasoning
    run_reasoner(onto)

    # inspect inferred classes
    print_inferred_classes(onto)

    # check consistency
    check_consistency(onto)

    # save inferred ontology
    save_inferred(onto)

    # test inconsistency in an isolated world
    test_inconsistency(onto)

     # local SPARQL queries on the inferred ontology
    graph = load_local_graph()
    print_results("DISEASES WITH FEVER", diseases_by_symptom(graph, "Fever"))
    print_results("CANDIDATES FOR Patient_004", candidate_diseases(graph, "Patient_004"))
    print_results("ADULT PATIENTS", patients_by_class(graph, "AdultPatient"))

    # optional: external knowledge graph integration
    if ENABLE_KG_LINKING:
        link_diseases(onto)

        # save ontology with external identifiers
        save_inferred(onto)

    if ENABLE_ASSISTANT:
        run_test_cases()


if __name__ == "__main__":
    main()
