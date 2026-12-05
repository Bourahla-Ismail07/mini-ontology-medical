from pathlib import Path

APP_NAME = "mini-medical-ontology"
APP_VERSION = "1.0.0"

BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parent

ONTOLOGY_IRI = "http://example.org/medical-ontology.owl"
OUTPUT_DIR = ROOT_DIR / "ontology" / "out"
OWL_FILE = OUTPUT_DIR / "medical_ontology.owl"
REASONING_DIR = ROOT_DIR / "reasoning"
INFERRED_OWL_FILE = REASONING_DIR / "medical_ontology_inferred.owl"