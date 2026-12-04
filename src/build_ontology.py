
from owlready2 import get_ontology
from config import ONTOLOGY_IRI, OUTPUT_DIR, OWL_FILE

from schema import (
    create_classes,
    create_object_properties,
    create_data_properties,
    add_disjointness,
    add_restrictions
)

from individuals import (
    create_symptoms,
    create_diseases,
    link_diseases_to_symptoms,
    create_patients
)


def build():

    # create empty ontology
    onto = get_ontology(ONTOLOGY_IRI)

    # schema
    create_classes(onto)
    create_object_properties(onto)
    create_data_properties(onto)
    add_disjointness(onto)
    add_restrictions(onto)

    # individuals
    create_symptoms(onto)
    create_diseases(onto)
    link_diseases_to_symptoms(onto)
    create_patients(onto)

    # save ontology
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    onto.save(file=str(OWL_FILE), format="rdfxml")

    return onto
