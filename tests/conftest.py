"""Shared fixtures. The graph and the cache come from files produced by
`python src/main.py`; if they are missing the dependent tests are skipped."""
import pytest

from config import INFERRED_OWL_FILE, CACHE_FILE


@pytest.fixture(scope="session")
def graph():
    if not INFERRED_OWL_FILE.exists():
        pytest.skip("Inferred ontology missing: run `python src/main.py` once")
    from queries import load_local_graph
    return load_local_graph()


@pytest.fixture(scope="session")
def cache():
    if not CACHE_FILE.exists():
        pytest.skip("KG cache missing: run main.py once with ENABLE_KG_LINKING = True")
    from kg_linking import load_cache
    return load_cache()


@pytest.fixture(scope="session")
def ctx(graph, cache):
    from kg_context import build_context
    return build_context(graph, "Patient_004", cache)
