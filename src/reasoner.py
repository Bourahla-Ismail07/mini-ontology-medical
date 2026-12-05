
from owlready2 import (World,sync_reasoner_hermit)
from owlready2.base import OwlReadyInconsistentOntologyError
from pathlib import Path
import tempfile

from config import REASONING_DIR, INFERRED_OWL_FILE


def run_reasoner(onto):

    with onto:
        sync_reasoner_hermit(
            [onto],
            infer_property_values=True
        )


def print_inferred_classes(onto):

    print("\nINFERRED PATIENT CLASSES :")

    for patient in onto.Patient.instances():

        classes = [
            cls.name
            for cls in patient.is_a
            if hasattr(cls, "name")
        ]

        print(f"{patient.name} : {', '.join(classes)}")


def check_consistency(onto):

    print("\nCONSISTENCY CHECK :")

    try:
        with onto:
            sync_reasoner_hermit(
                [onto],
                infer_property_values=True
            )

        print("Ontology is consistent.")

    except OwlReadyInconsistentOntologyError:
        print("Ontology is inconsistent!")


def _make_adult_and_child(test_onto):
    """Wrong individual 1: breaks the Adult / Child disjointness."""
    patient = test_onto.AdultPatient("Test_Adult_And_Child")
    patient.is_a.append(test_onto.ChildPatient)
    patient.hasId = ["T001"]


def _make_two_ids(test_onto):
    """Wrong individual 2: breaks the 'exactly one id' rule."""
    patient = test_onto.Patient("Test_Two_Ids")
    patient.hasId = ["T002", "T003"]


def _expect_inconsistency(ontology_file, label, make_wrong_individual):
    """Load a fresh isolated world, add one wrong individual, run HermiT."""
    test_world = World()
    test_onto = test_world.get_ontology(str(ontology_file.resolve())).load()

    with test_onto:
        make_wrong_individual(test_onto)

    try:
        sync_reasoner_hermit([test_onto], infer_property_values=True)
        print(f"  [FAIL] {label}: inconsistency was not detected.")
        return False

    except OwlReadyInconsistentOntologyError:
        print(f"  [PASS] {label}: HermiT detected the inconsistency.")
        return True


def test_inconsistency(onto):

    print("\nINCONSISTENCY TEST :")

    tests = [
        ("Disjointness (Adult and Child)", _make_adult_and_child),
        ("Cardinality (two ids)", _make_two_ids),
    ]

    with tempfile.TemporaryDirectory() as temp_dir:

        temp_file = Path(temp_dir) / "test_ontology.owl"
        onto.save(file=str(temp_file), format="rdfxml")

        # one fresh world per test: a broken world cannot be reused
        results = [
            _expect_inconsistency(temp_file, label, maker)
            for label, maker in tests
        ]

    print(f"{sum(results)}/{len(results)} inconsistency tests passed.")

def save_inferred(onto):

    REASONING_DIR.mkdir(parents=True, exist_ok=True)

    onto.save(
        file=str(INFERRED_OWL_FILE),
        format="rdfxml"
    )

    print(f"Inferred ontology saved to: {INFERRED_OWL_FILE}")
