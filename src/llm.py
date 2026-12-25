"""Optional local LLM (Ollama). It only rewords the answer of the assistant.

The ontology and the uncertainty engine still decide everything. A reply that
adds a number, a disease or treatment advice is rejected and the template
answer is kept.
"""
import json
import re
import urllib.request

from config import LLM_URL, LLM_MODEL, LLM_TIMEOUT
from generator import DISCLAIMER
from nlu import DISEASE_SYNONYMS, TREATMENT_WORDS

LLM_INTENTS = ("diagnose", "describe_disease", "list_symptoms")

SYSTEM_PROMPT = (
    "You reword the output of a medical knowledge base in clear, simple English. "
    "Use only the facts in FACTS. Do not add diseases, symptoms, numbers or advice. "
    "Copy every number exactly. Name the favoured diseases. "
    "If the result is tied or unreliable, say so. "
    "Write one short paragraph, without lists or headings."
)


def call_ollama(prompt):
    """Send one request to the local Ollama server and return the text."""
    body = json.dumps({
        "model": LLM_MODEL,
        "system": SYSTEM_PROMPT,
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": 0},
    }).encode("utf-8")
    request = urllib.request.Request(
        LLM_URL, data=body, headers={"Content-Type": "application/json"})
    # no proxy: the server is on this machine
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    with opener.open(request, timeout=LLM_TIMEOUT) as response:
        return json.load(response).get("response", "").strip()


def _numbers(text):
    return set(re.findall(r"\d+(?:\.\d+)?", text))


def _mentions(text, term):
    return re.search(r"\b" + re.escape(term) + r"\b", text, re.IGNORECASE) is not None


def check(reply, facts, diseases, required=()):
    """Return why the reply is rejected, or None if it is accepted."""
    if not reply:
        return "empty reply"
    if _numbers(reply) - _numbers(facts):
        return "it added a number"

    names = {d.lower(): d for d in diseases}
    names.update(DISEASE_SYNONYMS)
    in_facts = {d for term, d in names.items() if _mentions(facts, term)}
    in_reply = {d for term, d in names.items() if _mentions(reply, term)}
    if in_reply - in_facts:
        return "it added a disease"
    if set(required) - in_reply:
        return "it dropped a favoured disease"

    for word in TREATMENT_WORDS:
        pattern = r"\b" + word
        if re.search(pattern, reply, re.IGNORECASE) and not re.search(pattern, facts, re.IGNORECASE):
            return "it added treatment advice"
    return None


def reword(question, facts, diseases, required=()):
    """Return (text, used_llm, note). Never raises: falls back to `facts`."""
    source = facts.replace(DISCLAIMER, "").strip()
    try:
        reply = call_ollama(f"QUESTION: {question}\n\nFACTS:\n{source}")
    except (OSError, ValueError):  # server off, timeout, model missing, bad JSON
        return facts, False, "Local model unavailable, template answer shown."

    reason = check(reply, source, diseases, required)
    if reason:
        return facts, False, f"Model reply rejected ({reason}), template answer shown."

    if DISCLAIMER in facts:
        reply += "\n\n" + DISCLAIMER
    return reply, True, f"Reworded by {LLM_MODEL}, running locally."
