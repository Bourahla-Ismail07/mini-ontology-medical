from owlready2 import (
    Thing, DataProperty, FunctionalProperty,
    AllDisjoint, ConstrainedDatatype
)


def create_classes(onto):
    with onto:

        # classes
        class Disease(Thing):
            pass

        class Symptom(Thing):
            pass

        class Patient(Thing):
            pass

        # subclasses
        class InfectiousDisease(Disease):
            pass

        class NonInfectiousDisease(Disease):
            pass

        class PhysicalSymptom(Symptom):
            pass

        class PsychologicalSymptom(Symptom):
            pass

        class AdultPatient(Patient):
            pass

        class ChildPatient(Patient):
            pass


def create_object_properties(onto):
    with onto:
        class hasDisease(onto.Patient >> onto.Disease):
            pass

        class hasSymptom(onto.Patient >> onto.Symptom):
            pass

        class diseaseHasSymptom(onto.Disease >> onto.Symptom):
            pass

        # inverse properties
        class isDiseaseOf(onto.Disease >> onto.Patient):
            pass

        class isSymptomOf(onto.Symptom >> onto.Patient):
            pass

        hasDisease.inverse_property = isDiseaseOf
        hasSymptom.inverse_property = isSymptomOf


def create_data_properties(onto):
    with onto:

        # patient
        class hasId(DataProperty):
            domain = [onto.Patient]
            range = [str]

        class hasName(DataProperty):
            domain = [onto.Patient]
            range = [str]

        class hasAge(DataProperty, FunctionalProperty):
            domain = [onto.Patient]
            range = [int]

        class hasGender(DataProperty):
            domain = [onto.Patient]
            range = [str]

        # disease
        class hasDiseaseName(DataProperty):
            domain = [onto.Disease]
            range = [str]

        class hasDiseaseDescription(DataProperty):
            domain = [onto.Disease]
            range = [str]

        class hasWikidataId(DataProperty) :
            domain = [onto.Disease]
            range = [str]

        class hasICD10Code(DataProperty) :
            domain = [onto.Disease]
            range = [str]

        # symptom
        class hasSymptomName(DataProperty):
            domain = [onto.Symptom]
            range = [str]

        class hasSeverity(DataProperty):
            domain = [onto.Symptom]
            range = [str]


def add_disjointness(onto):
    with onto:
        AllDisjoint([onto.InfectiousDisease, onto.NonInfectiousDisease])
        AllDisjoint([onto.PhysicalSymptom, onto.PsychologicalSymptom])
        AllDisjoint([onto.AdultPatient, onto.ChildPatient])


def add_restrictions(onto):
    with onto:

        # every patient has exactly one id
        onto.Patient.is_a.append(onto.hasId.exactly(1, str))

        # every disease has at least one symptom
        onto.Disease.is_a.append(onto.diseaseHasSymptom.some(onto.Symptom))

        # defined classes: the reasoner classifies a patient from their age
        onto.AdultPatient.equivalent_to.append(
            onto.Patient & onto.hasAge.some(
                ConstrainedDatatype(int, min_inclusive=18)
            )
        )
        onto.ChildPatient.equivalent_to.append(
            onto.Patient & onto.hasAge.some(
                ConstrainedDatatype(int, min_inclusive=0, max_inclusive=17)
            )
        )