

def print_class_hierarchy(onto):

    def print_tree(cls, level=0):
        print("    " * level + cls.name)

        for subclass in cls.subclasses():
            print_tree(subclass, level + 1)

    print("\nCLASS HIERARCHY :")

    root_classes = [
        onto.Disease,
        onto.Symptom,
        onto.Patient
    ]

    for cls in root_classes:
        print_tree(cls)


def print_individuals(onto):

    print("\nINDIVIDUALS :")

    for individual in onto.individuals():
        classes = [
            cls.name
            for cls in individual.is_a
            if hasattr(cls, "name")
        ]

        print(f"{individual.name} : {', '.join(classes)}")


def print_relations(onto):

    print("\nOBJECT RELATIONS :")

    for prop in onto.object_properties():

        for subject in onto.individuals():

            values = prop[subject]

            for obj in values:
                print(
                    f"{subject.name} --{prop.name}--> {obj.name}"
                )
