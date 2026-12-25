
import os
from pathlib import Path

APP_NAME = "mini-medical-ontology"
APP_VERSION = "1.0.1"

BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parent

ONTOLOGY_IRI = "http://example.org/medical-ontology.owl"

OUTPUT_DIR = ROOT_DIR / "ontology" / "out"
OWL_FILE = OUTPUT_DIR / "medical_ontology.owl"

REASONING_DIR = ROOT_DIR / "reasoning"
INFERRED_OWL_FILE = REASONING_DIR / "medical_ontology_inferred.owl"

WIKIDATA_URI = "https://query.wikidata.org/sparql"
DBPEDIA_URI = "https://dbpedia.org/sparql"

USER_AGENT = f"{APP_NAME}/{APP_VERSION} (student project; iaa.bourahla@esi-sba.dz)"

TIMEOUT = 30  # seconds

CACHE_DIR = REASONING_DIR / "cache"
CACHE_FILE = CACHE_DIR / "kg_cache.json"

# probability constants 
BASE_RELIABILITY = 0.8      # fixed reliability of one symptom (D-S baseline)
MAX_RELIABILITY = 0.95      # cap: no symptom ever gets full certainty
ATTENTION_TEMPERATURE = 1.0
LIKELIHOOD_PRESENT = 0.9    # Bayes: P(symptom | disease has it)
LIKELIHOOD_ABSENT = 0.05    # Bayes: P(symptom | disease lacks it)

ASSISTANT_RESULTS_FILE = REASONING_DIR / "assistant_results.json"

# optional local LLM (Ollama): it only rewords the answers
LLM_URL = os.getenv("LLM_URL", "http://127.0.0.1:11434/api/generate")
LLM_MODEL = os.getenv("LLM_MODEL", "llama3.2:3b")
LLM_TIMEOUT = int(os.getenv("LLM_TIMEOUT", "90"))  # seconds, first load is slow
