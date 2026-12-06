# Progress Log

---

## Step 9: Protégé screenshots and LaTeX report
- **Date:** 06/12/2026
- **Status:** Done
- **What was done:**
  - Protégé screenshots of the inferred ontology (class hierarchy, Disease and Patient restrictions,
    the five object properties with domain, range and inverse, the data properties)
  - The 11 screenshots were merged into 3 figures: `fig_classes.png`, `fig_objprops.png`, `fig_dataprops.png`
  - `docs/report/report.tex` and `report.pdf` (8 pages, English):
    theme, introduction (TBox, RBox, ABox), tool chain, architecture graph and module table,
    project explanation with the maths (description logic axioms, naive Bayes, Dempster-Shafer, attention-style weighting),
    results, discussion, chatbot note, references
- **Decisions (and why):**
  - The architecture graph has three layers (interface, Python modules, data), to show who calls whom and where files are read or written
  - The maths sections use worked examples taken from the real runs (Fever and Cough, Fever and shortness of breath),
    so every number in the report can be checked against the program output
  - Console outputs are included in the report as shortened text boxes instead of screenshots
- **Problems met and how they were solved:**
  - None
- **Result / proof:**
  - `docs/report/report.pdf` compiles without errors (`pdflatex` run twice)
  - Files: `docs/report/report.tex`, `docs/report/report.pdf`, `docs/report/figures/`, `screenshots/`

---

## Step 8: Chatbot application
- **Date:** 06/12/2026
- **Status:** Done
- **What was done:**
  - `src/api.py` (Flask):
    - `GET /` serves the page, `POST /api/ask` answers a question with the existing `assistant.answer`
    - the graph and the cache are loaded once at start-up
    - a patient written in the question ("Patient 4", "patient_004") is detected and used as the patient
    - the answer comes with a ranking table (crisp, Bayes, Dempster-Shafer, Dempster-Shafer with attention) for the top 5 diseases
    - an empty question, a question over 500 characters and an internal error each return a clear message
  - `web/index.html`, `web/style.css`, `web/app.js`:
    - one centred chat box, light Google-inspired design, no gradients
    - a paper plane leaves the send button when a message is sent;
      a closed envelope arrives from the bot side, opens, then the answer appears
    - three suggestion chips, a thin light scrollbar, reduced-motion support
    - a readable message if the server is not running
  - `requirements.txt`: added `flask`
- **Decisions (and why):**
  - The API reuses the assistant without changing it, so the chatbot adds no new reasoning code
  - The server runs locally only (127.0.0.1), with no key and no external service
  - Light theme only (dark mode removed), to keep the design simple and consistent
  - The page shows the ranking table, so the difference between the four rankers is visible to the user
- **Problems met and how they were solved:**
  - None
- **Result / proof:**
  - Start: `python src/main.py` once, then `python src/api.py`, then open `http://127.0.0.1:5000`
  - Run check: (fill in after testing the three suggestion chips: Patient_004, fever and short of breath, symptoms of flu)
  - Files: `src/api.py`, `web/index.html`, `web/style.css`, `web/app.js`

---

## Step 7: Knowledge-based assistant with uncertainty reasoning (6.4)
- **Date:** 05/12/2026
- **Status:** Done
- **What was done:**
  - `config.py`: reliability, likelihood and attention constants, and the assistant results path
  - `uncertainty.py` (pure math, no KG):
    - Dempster-Shafer: `mass_from_symptom`, `dempster_combine`, `combine_all`, `belief`, `plausibility`, `pignistic`
    - Bayes: `bayes_rank` with a fixed and a size-aware likelihood
    - Attention-style weighting: `attention_weights` (IDF score and softmax), `attention_reliabilities`
  - `kg_context.py`: builds the engine inputs from the graph and the cache
    (omega, disease to symptoms, symptom counts, patient symptoms, disease info, all symptoms)
  - `nlu.py`: intent detection by keywords and entity extraction by name and synonym matching
  - `generator.py`: template-based answers whose wording follows the numbers (ties, belief interval width, conflict K)
  - `assistant.py`: the pipeline (understand, retrieve, rank, generate), `compare_rankers`, `save_results`, and five test cases
  - Tests: `test_uncertainty.py` (6), `test_kg_context.py` (1), `test_nlu.py` (1)
  - `main.py`: optional flag `ENABLE_ASSISTANT`
- **Decisions (and why):**
  - The extension "link with an AI model" is a self-built knowledge-based assistant, not an LLM:
    deterministic, no API key, no hallucination, and it uses the uncertainty courses directly
  - Four rankers are compared: crisp ratio, Bayes, Dempster-Shafer, Dempster-Shafer with attention
  - Attention is specificity-based (not learned): score ln(N / n_i), softmax, then a per-symptom reliability.
    With equal specificity it gives exactly the baseline reliability, so the comparison is fair
  - All probabilities and reliabilities are illustrative assumptions, not medical data
  - Only observed symptoms are used: a missing symptom means unknown, not absent (open-world)
  - Generator thresholds are design choices: K below 0.2 agree, above 0.5 conflict, interval wider than 0.5 not conclusive
  - Treatment questions are refused, because the KG holds no treatment data
- **Problems met and how they were solved:**
  - `uncertainty.py` first version used a global omega and a shared vacuous mass: both removed, the frame is now a parameter
  - Generator hid a tie in the crisp ranking (Asthma and Measles both 1/2): all tied diseases are now listed
- **Result / proof:**
  - 8/8 tests passed; the slide example gives K = 0 and masses 0.48, 0.12, 0.32, 0.08
  - Patient_004 (Fever, Cough): D-S ties Influenza, Measles, Tuberculosis at 29%, K = 0.00; Bayes favours Measles (53%)
  - Patient_002 (Headache, Nausea): Migraine on top for all rankers, D-S 84%, belief interval [0.80, 1.00]
  - Patient_005 (no symptom): the answer says there is nothing to rank (unknown, not healthy)
  - Conflicting symptoms (Fever, shortness of breath): K = 0.64; Asthma 46% with fixed reliability, 93% with attention (K = 0.30)
  - Treatment question: refused, no treatment data in the KB
  - Limits observed: no negation handling, no spelling correction, synonyms only through small tables
  - File produced: `reasoning/assistant_results.json`; console output shown in the report (Results)

---

## Step 6: Local queries and knowledge graph integration (6.3)
- **Date:** 05/12/2026
- **Status:** Done
- **What was done:**
  - `schema.py`: added the data properties `hasWikidataId` and `hasICD10Code` on Disease
  - `config.py`: added the Wikidata and DBpedia endpoints, the User-Agent, the timeout and the cache path
  - `queries.py` (local SPARQL on the inferred ontology, offline):
    - `load_local_graph`, `diseases_by_symptom`, `candidate_diseases`, `patients_by_class`, `print_results`
    - `candidate_diseases` ranks diseases by matched symptoms and shows a ratio (matches / total symptoms of the disease)
  - `kg_client.py` (external graphs):
    - `run_sparql`, `find_wikidata_entity`, `fetch_wikidata_facts`, `fetch_dbpedia_uri`, `fetch_abstract`
  - `kg_linking.py`:
    - `link_diseases` fills `hasWikidataId` and `hasICD10Code` for the 9 diseases
    - `compare_symptoms` compares local symptoms with Wikidata's
    - `load_cache` and `save_cache` store results in `reasoning/cache/kg_cache.json`
  - `main.py`: local queries run after the reasoner; KG linking is optional through `ENABLE_KG_LINKING`
- **Decisions (and why):**
  - Queries run on the inferred file, so reasoner results (Patient_004 as AdultPatient) are visible to SPARQL
  - Candidate diseases are ranked with a ratio, so a 2/2 match is stronger than a 2/5 match
  - An atomic cache and a 1 second pause between calls keep the project runnable offline and polite to the endpoints
  - The label "Cold" is searched as "Common cold" through a `SEARCH_LABELS` dictionary, while the local name stays "Cold"
  - DBpedia is kept as the link (resource URI), and the abstract text comes from Wikipedia
- **Problems met and how they were solved:**
  - New dependency `requests`: installed and added to `requirements.txt`
  - Ambiguous label "Cold": solved with `SEARCH_LABELS`
  - DBpedia returned no abstract: a raw query showed the resources exist, but 0 `dbo:abstract` values are returned on that endpoint.
    Abstract now fetched from the Wikipedia summary API; DBpedia kept for the resource URI
  - The symptom comparison revealed two modelling gaps in the local ontology:
    Diabetes had no symptom in common with Wikidata, and Hypertension had a symptom (Headache) that Wikidata does not support.
    Both were fixed in `individuals.py` (see Step 3) and the comparison was re-run from the cache
- **Result / proof:**
  - 273 triples loaded from the inferred ontology for the local queries; 290 after the linking added the Wikidata ids and ICD-10 codes
  - Local queries: Fever gives 4 diseases; Patient_004 ranks Measles 2/2, Tuberculosis 2/3, Influenza 2/5;
    AdultPatient lists Patient_001, Patient_002 and Patient_004 (inferred)
  - All 9 diseases linked to a Wikidata ID and a DBpedia resource, descriptions checked by eye
  - Symptom comparison: matching, local-only and Wikidata-only symptoms printed per disease
  - After the fix, Diabetes matches Wikidata on Polyuria, Polydipsia and Polyphagia; Hypertension has no symptom on either side
  - Coverage gaps noticed: no ICD-10 code for Measles, Diabetes and Asthma;
    one malformed code from Wikidata for Hypertension (`I10-I1515.`);
    synonyms are not matched by the string comparison (Muscle pain / myalgia, fever / low-grade fever)
  - Files produced: `reasoning/cache/kg_cache.json`, updated `reasoning/medical_ontology_inferred.owl`
  - The `hasWikidataId` values (Q2840, Q12125, ...) were found in the saved inferred file

---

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
  - File produced: `reasoning/medical_ontology_inferred.owl`; console output shown in the report (Results)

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
  - None
- **Result / proof:** the run printed the 3 root class trees (6 subclasses in total),
  27 individuals (13 symptoms, 9 diseases, 5 patients, after the Step 3 fix) and all the object relations,
  including the inverse relations `isDiseaseOf` and `isSymptomOf`,
  which Owlready2 filled in automatically.

---

## Step 3: Individuals (the facts)
- **Date:** 04/12/2026
- **Status:** Done
- **What was done:**
  - 13 symptoms: 11 physical (Fever, Cough, Headache, Fatigue, Nausea, SoreThroat,
    ShortnessOfBreath, MusclePain, Polyuria, Polydipsia, Polyphagia) and 2 psychological (Anxiety, DepressedMood),
    each with a name and a severity
  - 9 diseases: 5 infectious (Influenza, Cold, Tuberculosis, Chickenpox, Measles)
    and 4 non-infectious (Diabetes, Hypertension, Asthma, Migraine),
    each with a name and a description
  - Disease to symptom links (`diseaseHasSymptom`), e.g. Influenza: Fever, Cough,
    Headache, Fatigue, MusclePain; Diabetes: Polyuria, Polydipsia, Polyphagia, Fatigue;
    Hypertension has no symptom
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
  - Hypertension has no symptom: neither Wikidata nor Wikipedia lists one, and this stays valid under the open-world assumption
  - Anxiety and DepressedMood are not linked to any disease yet (psychological branch, kept for extension)
- **Problems met and how they were solved (05/12/2026):**
  - `hasSymptomName` was defined but never filled: filled for all symptoms
  - `hasAge` became functional, so an age is now assigned as a single value instead of a list
  - The comparison with Wikidata (Step 6) showed that Diabetes was modelled poorly:
    Polyuria, Polydipsia and Polyphagia were added (13 symptoms in total), linked to Diabetes, and Nausea was removed from it
  - Hypertension to Headache was not supported by Wikidata or the Wikipedia abstract: the link was removed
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
  - A mandatory disease and symptom on every patient made a healthy patient invalid: removed
  - Age rules were necessary conditions only, so there was no automatic classification:
    converted to defined classes and `hasAge` made functional
  - Missing disjointness between Physical and Psychological symptoms: added
- **Result / proof:** `schema.py`, and the class hierarchy in the Step 4 output (also in Protégé, see Step 9)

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
- **Problems met:** 
  - None
- **Result / proof:** first commit "Initial commit: project structure and environment"

---