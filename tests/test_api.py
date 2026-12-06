"""Flask API of the chatbot, through the test client (no server needed)."""
import pytest


@pytest.fixture(scope="module")
def client(graph, cache):          # the fixtures skip the module if the files are missing
    from api import app
    return app.test_client()


def post(client, question):
    return client.post("/api/ask", json={"question": question})


@pytest.mark.parametrize("text, expected", [
    ("what could patient 4 have", "Patient_004"),
    ("Patient_004", "Patient_004"),
    ("PATIENT_12 has a fever", "Patient_012"),
    ("I have a fever", None),
])
def test_find_patient(graph, cache, text, expected):
    from api import find_patient
    assert find_patient(text) == expected


def test_page_is_served(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Medical ontology assistant" in response.data


def test_answer_and_ranking_table(client):
    response = post(client, "What could Patient 4 have?")
    data = response.get_json()
    assert response.status_code == 200
    assert data["intent"] == "diagnose"
    assert "Patient_004" in data["answer"]
    assert 1 <= len(data["ranking"]) <= 5
    assert set(data["ranking"][0]) == {"disease", "crisp", "bayes", "ds", "att"}


def test_non_diagnosis_has_no_ranking(client):
    data = post(client, "What is the treatment for flu?").get_json()
    assert data["intent"] == "treatment" and data["ranking"] == []


def test_empty_and_too_long_questions_are_rejected(client):
    assert post(client, "   ").status_code == 400
    assert post(client, "x" * 501).status_code == 400
    assert client.post("/api/ask", data="not json").status_code == 400
