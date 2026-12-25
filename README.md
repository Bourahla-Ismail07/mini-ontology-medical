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

## Tests
The tests are in `tests/` and use pytest.

```
pip install -r requirements-dev.txt
python src/main.py        # once: creates the inferred ontology and the cache
pytest                    # all tests
pytest -m "not slow"      # skip the HermiT test (needs Java)
```

| File | What it checks |
|---|---|
| `test_uncertainty.py` | Dempster-Shafer, Bayes and attention-style weighting, with the course example |
| `test_queries.py` | Local SPARQL queries and the reasoner results in the saved file |
| `test_kg_context.py` | Conversion of the graph and the cache into engine data |
| `test_nlu.py` | Intent detection and entity extraction |
| `test_generator.py` | The answer wording follows the numbers (ties, conflict K) |
| `test_assistant.py` | The five demo cases end to end |
| `test_api.py` | The chatbot API routes |
| `test_reasoner.py` | HermiT classification and contradiction detection (slow) |

Tests that need the ontology or the cache are skipped if the files do not exist yet.

## Run
`python src/main.py`

Optional steps (flags in `src/main.py`):
- `ENABLE_KG_LINKING`: links the diseases to Wikidata and DBpedia (network, results cached)
- `ENABLE_ASSISTANT`: runs the knowledge-based assistant test cases

## Knowledge-based assistant (6.4)
A deterministic assistant, not an LLM. It reads a question, retrieves facts from the ontology,
ranks candidate diseases with crisp matching, Bayes, Dempster-Shafer and Dempster-Shafer with
attention-style weighting, and answers from templates.

## Local LLM (v1.0.1, optional)
A model running on your machine with [Ollama](https://ollama.com) can reword the answers.
It does not rank diseases; a reply that adds a number, a disease or treatment advice is rejected.

```
ollama pull llama3.2:3b
python src/api.py
```

Then tick "Reword with local LLM" in the page. Other model: set the `LLM_MODEL` variable.

## Disclaimer
The patients are synthetic and all probabilities are illustrative assumptions.
This project is not medical advice.

## Progress
See `docs/progress_log.md`.