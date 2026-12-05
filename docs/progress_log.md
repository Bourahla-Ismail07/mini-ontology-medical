# Progress Log

## Step 5: OWL reasoner (6.2)
- **Date:** 05/12/2026
- **Status:** Done
- **What was done:**
  - `config.py`: added `REASONING_DIR` and `INFERRED_OWL_FILE`
  - `reasoner.py`:
    - `run_reasoner`: runs HermiT with `infer_property_values=True`
    - `print_inferred_classes`: prints the classes of each patient after reasoning
    - `check_consistency`: runs HermiT and reports whether the ontology is consistent
    - `test_inconsistency`: runs two tests, each with one deliberately wrong individual
      in its own isolated copy (disjointness, and exactly one id)
    - `save_inferred`: saves the post-reasoning ontology
  - `main.py`: calls the reasoner functions after the inspection functions
- **Decisions (and why):**
  - Each inconsistency test saves the ontology to a temporary file and loads it in a separate `World()`,
    so the broken individual never touches the real ontology or the saved files,
    and a broken world is never reused
  - Test 1 is an AdultPatient that is also a ChildPatient, which breaks the disjointness axiom
  - Test 2 is a patient with two different ids, which breaks the "exactly one id" restriction
  - Each wrong individual breaks only one rule, so a result can be traced to its cause
  - A patient with no id is not tested as an error: under the open-world assumption
    a missing id is "unknown", so only too many ids is inconsistent
  - HermiT was used first; Pellet is kept for a later comparison
- **Problems met and how they were solved:**
  - The first version of `test_inconsistency` only covered the disjointness rule:
    the cardinality rule was added as a second test, with a helper that creates
    one isolated world per test
- **Result / proof:**
  - Java 17.0.12 detected, HermiT ran in about 1 second
  - Automatic classification: Patient_004 (age 40) was reparented from Patient to AdultPatient,
    and Patient_005 (age 7) from Patient to ChildPatient, from their age alone
  - Patients 1 to 3 kept their asserted classes
  - Consistency check: the ontology is consistent
  - Inconsistency tests: 2/2 passed (disjointness and cardinality), HermiT detected both contradictions
  - File produced: `reasoning/medical_ontology_inferred.owl`
  - Screenshot: (name of the console capture)

---

## Step 4: Assembly, inspection and first run
- **Date:** 04/12/2026
- **Status:** Done
- **What was done:**
  - `build_ontology.py`: `build()` creates the ontology, calls the schema functions,
    then the individuals functions, and saves `ontology/out/medical_ontology.owl` (RDF/XML)
  - `inspect_ontology.py`: `print_class_hierarchy`, `print_individuals`, `print_relations`
  - `main.py`: one command rebuilds and prints everything
- **Decisions (and why):**
  - Generated files go in `ontology/out/`, to separate them from the sources
  - `main.py` is run from `src/` so the modules import each other directly
- **Problems met and how they were solved (05/12/2026):**
  - The IRI and the output path were hardcoded in `build_ontology.py` while `config.py`
    held unused or outdated values: `config.py` now holds `ONTOLOGY_IRI`, `OUTPUT_DIR`
    and `OWL_FILE`, and `build_ontology.py` reads them from there
  - Unused `import os` in `config.py`: removed
- **Result / proof:** the run printed the 3 root class trees (6 subclasses in total),
  24 individuals (10 symptoms, 9 diseases, 5 patients) and all the object relations,
  including the inverse relations `isDiseaseOf` and `isSymptomOf`,
  which Owlready2 filled in automatically.
  Screenshot: (name of the console capture)

---

## Step 3: Individuals (the facts)
- **Date:** 04/12/2026
- **Status:** Done
- **What was done:**
  - 10 symptoms: 8 physical (Fever, Cough, Headache, Fatigue, Nausea, SoreThroat,
    ShortnessOfBreath, MusclePain) and 2 psychological (Anxiety, DepressedMood),
    each with a name and a severity
  - 9 diseases: 5 infectious (Influenza, Cold, Tuberculosis, Chickenpox, Measles)
    and 4 non-infectious (Diabetes, Hypertension, Asthma, Migraine),
    each with a name and a description
  - Disease to symptom links (`diseaseHasSymptom`), e.g. Influenza: Fever, Cough,
    Headache, Fatigue, MusclePain
  - 5 patients:
    - Ahmed (25, AdultPatient, Influenza)
    - Sarah (32, AdultPatient, Migraine)
    - Yacine (12, ChildPatient, Cold)
    - Meriem (40, plain Patient, symptoms but no known disease)
    - Lina (7, plain Patient, healthy: no disease, no symptom)
- **Decisions (and why):**
  - Diseases and symptoms are created directly in their subclass (e.g. Influenza is an InfectiousDisease)
  - Patients 1 to 3 get their class directly, so both age rules can be checked in 6.2
  - Patients 4 and 5 are plain `Patient`, so the reasoner can classify them from their age
  - Patient_005 has no disease and no symptom, to prove that a healthy patient is valid
  - Anxiety and DepressedMood are not linked to any disease yet (psychological branch, kept for extension)
- **Problems met and how they were solved (05/12/2026):**
  - Typo in a variable name (`cought`): renamed to `cough`
  - Unused `from owlready2 import *`: removed
  - `hasSymptomName` was defined but never filled: filled for all 10 symptoms
  - `hasAge` became functional, so an age is now assigned as a single value instead of a list
- **Result / proof:** `individuals.py`, and the individuals list in the Step 4 output

---

## Step 2: Schema (the structure)
- **Date:** 04/12/2026
- **Status:** Done
- **What was done:**
  - `config.py`: paths and IRI for the ontology
  - Classes: Disease, Symptom, Patient, each with two subclasses
    (Infectious / NonInfectious, Physical / Psychological, Adult / Child)
  - Object properties: `hasDisease`, `hasSymptom`, `diseaseHasSymptom`,
    with inverses `isDiseaseOf` and `isSymptomOf`
  - Data properties: `hasId`, `hasName`, `hasAge` (functional), `hasGender` (Patient);
    `hasDiseaseName`, `hasDiseaseDescription` (Disease); `hasSymptomName`, `hasSeverity` (Symptom)
  - Disjointness: Infectious / NonInfectious, Physical / Psychological, Adult / Child
  - Restrictions: a patient has exactly one id; a disease has some symptom
  - Defined classes (`equivalent_to`): AdultPatient = Patient with age ≥ 18,
    ChildPatient = Patient with age 0 to 17
- **Decisions (and why):**
  - Sibling classes are disjoint, so the reasoner can detect modelling errors
  - Age rules are defined classes, so the reasoner classifies a patient from their age alone
  - Only the id is mandatory for a patient, so a patient with no disease or symptom stays valid
  - Open-world assumption accepted: "not stated" means "unknown", not "false".
    Absence questions will be handled with a closed-world check in Python or SPARQL
- **Problems met and how they were solved (05/12/2026):**
  - Inverse property names had inconsistent capitals (`isDiseaseof`): renamed to `isDiseaseOf` and `isSymptomOf`
  - Redundant `only` restrictions (range already declared): removed
  - A mandatory disease and symptom on every patient made a healthy patient invalid: removed
  - Age rules were necessary conditions only, so there was no automatic classification:
    converted to defined classes and `hasAge` made functional
  - Missing disjointness between Physical and Psychological symptoms: added
- **Result / proof:** `schema.py`, and the class hierarchy in the Step 4 output

---

## Step 1: Project setup
- **Date:** 04/12/2026
- **Status:** Done
- **What was done:**
  - Created the folder structure (ontology, reasoning, screenshots, docs)
  - Created the virtual environment and installed owlready2, rdflib, SPARQLWrapper
  - Generated requirements.txt and filled .gitignore
  - Initialised Git on branch master, first commit
- **Decisions:** medical domain chosen because the course examples (flu, fever, cough) fit it
- **Problems met:** None
- **Result / proof:** first commit "Initial commit: project structure and environment"

---