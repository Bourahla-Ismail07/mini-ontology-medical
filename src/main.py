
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


if __name__ == "__main__":
    main()
