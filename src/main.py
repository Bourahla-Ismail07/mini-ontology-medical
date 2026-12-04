
from build_ontology import build

from inspect_ontology import (
    print_class_hierarchy,
    print_individuals,
    print_relations
)


def main():

    # build ontology
    onto = build()

    # inspect ontology
    print_class_hierarchy(onto)
    print_individuals(onto)
    print_relations(onto)


if __name__ == "__main__":
    main()
