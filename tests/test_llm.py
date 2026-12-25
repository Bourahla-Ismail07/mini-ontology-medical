"""Local LLM layer. The model is replaced, so Ollama is not needed."""
import pytest

import llm
from assistant import answer
from generator import DISCLAIMER

DISEASES = ["Influenza", "Cold", "Asthma"]
FACTS = "Dempster-Shafer favours Asthma (46%)."


@pytest.mark.parametrize("reply, accepted", [
    ("Asthma is favoured, at 46%.", True),
    ("Asthma is favoured, at 80%.", False),
    ("Asthma (46%) or maybe flu.", False),
    ("One disease is favoured at 46%.", False),
    ("Asthma (46%). Take some medicine.", False),
    ("", False),
])
def test_guardrail(reply, accepted):
    assert (llm.check(reply, FACTS, DISEASES, ["Asthma"]) is None) is accepted


def test_accepted_reply_keeps_disclaimer(monkeypatch):
    monkeypatch.setattr(llm, "call_ollama", lambda prompt: "Asthma leads with 46%.")
    text, used, _ = llm.reword("q", FACTS + "\n" + DISCLAIMER, DISEASES, ["Asthma"])
    assert used and text.endswith(DISCLAIMER)


def test_server_off_falls_back(monkeypatch):
    def off(prompt):
        raise OSError("connection refused")
    monkeypatch.setattr(llm, "call_ollama", off)
    text, used, note = llm.reword("q", FACTS, DISEASES)
    assert text == FACTS and not used and "unavailable" in note


def test_treatment_never_reaches_the_model(graph, cache, monkeypatch):
    monkeypatch.setattr(llm, "call_ollama", lambda prompt: pytest.fail("model called"))
    result = answer("What is the treatment for flu?", graph, cache=cache, use_llm=True)
    assert result["llm"] is False


def test_model_is_off_by_default(graph, cache, monkeypatch):
    monkeypatch.setattr(llm, "call_ollama", lambda prompt: pytest.fail("model called"))
    assert answer("What are the symptoms of flu?", graph, cache=cache)["llm"] is False
