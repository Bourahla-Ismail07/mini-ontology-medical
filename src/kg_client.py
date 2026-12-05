
import requests
import json

from config import (
    WIKIDATA_URI,
    DBPEDIA_URI,
    USER_AGENT,
    TIMEOUT
)

def run_sparql(endpoint, query):
    headers = {
        "User-Agent": USER_AGENT,
        "Accept": "application/sparql-results+json"
    }

    params = {
        "query": query
    }

    try:
        response = requests.get(
            endpoint,
            params=params,
            headers=headers,
            timeout=TIMEOUT
        )

        response.raise_for_status()

        return response.json()["results"]["bindings"]

    except requests.exceptions.Timeout:
        print(f"SPARQL request timed out: {endpoint}")

    except requests.exceptions.ConnectionError:
        print(f"Could not connect to endpoint: {endpoint}")

    except requests.exceptions.HTTPError as error:
        print(f"HTTP error: {error}")

    except (requests.exceptions.RequestException, ValueError, KeyError) as error:
        print(f"SPARQL request failed: {error}")

    return None

def find_wikidata_entity(label):
    url = "https://www.wikidata.org/w/api.php"

    params = {
        "action": "wbsearchentities",
        "search": label,
        "language": "en",
        "format": "json",
        "limit": 5
    }

    headers = {
        "User-Agent": USER_AGENT
    }

    try:
        response = requests.get(
            url,
            params=params,
            headers=headers,
            timeout=TIMEOUT
        )

        response.raise_for_status()

        results = response.json().get("search", [])

        if not results:
            print(f"No Wikidata entity found for: {label}")
            return None

        # Return the first search result
        entity = results[0]

        return entity["id"]

    except requests.exceptions.RequestException as error:
        print(f"Wikidata search failed: {error}")

    except (ValueError, KeyError) as error:
        print(f"Invalid Wikidata response: {error}")

    return None

def fetch_wikidata_facts(qid):

    query = f"""
        PREFIX wd: <http://www.wikidata.org/entity/>
        PREFIX wdt: <http://www.wikidata.org/prop/direct/>
        PREFIX schema: <http://schema.org/>

        SELECT ?description ?icd10 ?symptomLabel
        WHERE {{
            BIND(wd:{qid} AS ?disease)

            OPTIONAL {{
                ?disease schema:description ?description .
                FILTER(LANG(?description) = "en")
            }}

            OPTIONAL {{
                ?disease wdt:P494 ?icd10 .
            }}

            OPTIONAL {{
                ?disease wdt:P780 ?symptom .
                ?symptom rdfs:label ?symptomLabel .
                FILTER(LANG(?symptomLabel) = "en")
            }}
        }}
    """

    rows = run_sparql(WIKIDATA_URI, query)

    if rows is None:
        return None

    facts = {
        "qid": qid,
        "description": None,
        "icd10": set(),
        "symptoms": set()
    }

    for row in rows:
        if "description" in row:
            facts["description"] = row["description"]["value"]

        if "icd10" in row:
            facts["icd10"].add(row["icd10"]["value"])

        if "symptomLabel" in row:
            facts["symptoms"].add(row["symptomLabel"]["value"])

    facts["icd10"] = sorted(facts["icd10"])
    facts["symptoms"] = sorted(facts["symptoms"])

    return facts

def fetch_dbpedia_uri(label):
    """Return the DBpedia resource URI if the resource exists, else None."""

    title = label[0].upper() + label[1:]
    resource = "http://dbpedia.org/resource/" + title.replace(" ", "_")

    query = f"SELECT ?p WHERE {{ <{resource}> ?p ?o }} LIMIT 1"
    rows = run_sparql(DBPEDIA_URI, query)

    if rows:
        return resource

    print(f"No DBpedia resource found for: {label}")
    return None


def fetch_abstract(label):
    """Return the English Wikipedia summary of a label, or None."""

    title = label[0].upper() + label[1:]
    url = "https://en.wikipedia.org/api/rest_v1/page/summary/" + title.replace(" ", "_")

    try:
        response = requests.get(
            url,
            headers={"User-Agent": USER_AGENT},
            timeout=TIMEOUT
        )
        response.raise_for_status()
        return response.json().get("extract")

    except requests.exceptions.RequestException as error:
        print(f"Wikipedia summary failed for {label}: {error}")

    except ValueError as error:
        print(f"Invalid Wikipedia response for {label}: {error}")

    return None