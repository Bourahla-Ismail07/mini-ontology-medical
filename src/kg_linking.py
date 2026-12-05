
import json
import time 
# from pathlib import Path
# from owlready2 import Thing
from config import CACHE_FILE

from kg_client import (
    find_wikidata_entity,
    fetch_wikidata_facts,
    fetch_dbpedia_uri,
    fetch_abstract
)

# Local label -> better search label for the external graphs
SEARCH_LABELS = {
    "Cold": "Common cold"
}

REQUEST_PAUSE = 1  # seconds between network calls (rate limits)

def load_cache():
    if not CACHE_FILE.exists():
        return {}

    try:
        with open(CACHE_FILE, "r", encoding="utf-8") as file:
            return json.load(file)

    except (json.JSONDecodeError, OSError) as error:
        print(f"Could not load knowledge graph cache: {error}")
        return {}

def save_cache(data):
    try:
        CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)

        temp_file = CACHE_FILE.with_suffix(".tmp")

        with open(temp_file, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4, ensure_ascii=False)

        temp_file.replace(CACHE_FILE)

        print("Knowledge graph cache saved.")

    except OSError as error:
        print(f"Could not save knowledge graph cache: {error}")

def compare_symptoms(disease, facts):

    local_symptoms = {
        symptom.hasSymptomName[0]
        for symptom in disease.diseaseHasSymptom
        if symptom.hasSymptomName
    }

    wikidata_symptoms = set(facts.get("symptoms", []))

    # Case-insensitive comparison
    local_normalized = {
        symptom.lower(): symptom for symptom in local_symptoms
    }

    wikidata_normalized = {
        symptom.lower(): symptom for symptom in wikidata_symptoms
    }

    common = set(local_normalized) & set(wikidata_normalized)
    local_only = set(local_normalized) - set(wikidata_normalized)
    wikidata_only = set(wikidata_normalized) - set(local_normalized)

    print(f"\n{disease.name} SYMPTOM COMPARISON :")

    print("Matching symptoms:")
    for symptom in sorted(common):
        print(f"  - {local_normalized[symptom]}")

    print("Only in local ontology:")
    for symptom in sorted(local_only):
        print(f"  - {local_normalized[symptom]}")

    print("Only in Wikidata:")
    for symptom in sorted(wikidata_only):
        print(f"  - {wikidata_normalized[symptom]}")

def link_diseases(onto):

    cache = load_cache()

    print("\nKNOWLEDGE GRAPH LINKING :")

    for disease in onto.Disease.instances():

        if not disease.hasDiseaseName:
            print(f"Skipping {disease.name}: missing disease name.")
            continue

        label = disease.hasDiseaseName[0]
        search_label = SEARCH_LABELS.get(label, label)

        print(f"\nProcessing: {label}")

        # Check cache first (the cache key stays the local label)
        if label in cache:
            print("Using cached knowledge graph data.")
            data = cache[label]

        else:
            print(f"Searching Wikidata for: {search_label}")

            qid = find_wikidata_entity(search_label)
            time.sleep(REQUEST_PAUSE)

            if not qid:
                print(f"No Wikidata entity found for {label}.")
                continue

            facts = fetch_wikidata_facts(qid)
            time.sleep(REQUEST_PAUSE)

            if facts is None:
                print(f"Could not retrieve Wikidata facts for {label}.")
                continue

            dbpedia_uri = fetch_dbpedia_uri(search_label)
            time.sleep(REQUEST_PAUSE)

            abstract = fetch_abstract(search_label)
            time.sleep(REQUEST_PAUSE)

            data = {
                "qid": qid,
                "description": facts.get("description"),
                "icd10": facts.get("icd10", []),
                "symptoms": facts.get("symptoms", []),
                "dbpedia_uri": dbpedia_uri,
                "abstract": abstract
            }

            cache[label] = data
            save_cache(cache)

        # Fill local ontology properties
        disease.hasWikidataId = [data["qid"]]
        disease.hasICD10Code = data.get("icd10", [])

        # Compare local symptoms with Wikidata
        compare_symptoms(disease, data)

        print(f"Wikidata ID: {data['qid']}")
        print(f"Description: {data.get('description')}")
        print(f"ICD-10 codes: {data.get('icd10', [])}")
        print(f"DBpedia resource: {data.get('dbpedia_uri')}")
        print(f"Abstract (Wikipedia): {data.get('abstract')}")

    print("\nKnowledge graph linking completed.")