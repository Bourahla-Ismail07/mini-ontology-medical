# Mini-Ontology: Medical Domain

University project, topic 6.1: construction of a mini-ontology, with the
extensions 6.2 (OWL reasoner), 6.3 (knowledge graph) and 6.4 (LLM + Knowledge Graph).

## Goal
Model a small part of the medical domain (diseases, symptoms, patients) as an
OWL ontology, then reason over it automatically.

## Tools
- Python 3 with a virtual environment (`venv`)
- Owlready2 (build and reason), rdflib (query), SPARQLWrapper (online graphs)
- Protégé (visual editing and screenshots)
- Java (needed by the HermiT and Pellet reasoners)

## Project structure
- `ontology/`: the OWL files
- `src/`: Python modules
- `reasoning/`: reasoner outputs and inferred results
- `screenshots/`: Protégé and result captures for the report
- `docs/`: progress log, report, notes

## Setup
1. Create and activate the virtual environment
2. Install the dependencies with `pip install -r requirements.txt`
3. Check that Java is installed with `java -version`

## Run
`python src/main.py`

Optional steps (flags in `src/main.py`):
- `ENABLE_KG_LINKING`: links the diseases to Wikidata and DBpedia (network, results cached)
- `ENABLE_ASSISTANT`: runs the knowledge-based assistant test cases

## Tests
From `src/`: `python test_uncertainty.py`, `python test_kg_context.py`, `python test_nlu.py`
(`main.py` must have run once, so the inferred ontology and the cache exist).

## Knowledge-based assistant (6.4)
A deterministic assistant, not an LLM. It reads a question, retrieves facts from the ontology,
ranks candidate diseases with crisp matching, Bayes, Dempster-Shafer and Dempster-Shafer with
attention-style weighting, and answers from templates.

## Disclaimer
The patients are synthetic and all probabilities are illustrative assumptions.
This project is not medical advice.

## Progress
See `docs/progress_log.md`.