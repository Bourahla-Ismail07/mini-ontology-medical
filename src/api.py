import re

from flask import Flask, jsonify, request, send_from_directory

from config import ROOT_DIR
from kg_linking import load_cache
from queries import load_local_graph
from assistant import answer

# Run from the project root:  python src/api.py
# The graph and the cache are loaded once, at start-up.
# Needs the inferred ontology and the cache: run src/main.py once first.

WEB_DIR = ROOT_DIR / "web"
app = Flask(__name__, static_folder=str(WEB_DIR), static_url_path="")

GRAPH = load_local_graph()
CACHE = load_cache()

PATIENT_PATTERN = re.compile(r"patient[_ ]?0*(\d{1,3})", re.IGNORECASE)


def find_patient(question):
    """'what could patient 4 have' -> 'Patient_004' (None if not mentioned)."""
    match = PATIENT_PATTERN.search(question)
    return f"Patient_{int(match.group(1)):03d}" if match else None


def ranking(analysis, limit=5):
    """Compact table for the interface: crisp, Bayes, D-S, D-S + attention."""
    if not analysis:
        return []
    ds = analysis["ds"]["betp"]
    att = analysis["ds_att"]["betp"]
    bayes = analysis["bayes"]
    order = sorted(ds, key=lambda d: (-ds[d], -bayes[d]))[:limit]
    rows = []
    for d in order:
        m, t = analysis["crisp"].get(d, (0, 0))
        rows.append({
            "disease": d,
            "crisp": f"{m}/{t}" if t else "-",
            "bayes": round(bayes[d] * 100),
            "ds": round(ds[d] * 100),
            "att": round(att[d] * 100),
        })
    return rows


@app.get("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


@app.post("/api/ask")
def ask():
    data = request.get_json(silent=True) or {}
    question = (data.get("question") or "").strip()

    if not question:
        return jsonify(error="Type a question first."), 400
    if len(question) > 500:
        return jsonify(error="The question is too long (500 characters max)."), 400

    try:
        result = answer(question, GRAPH, find_patient(question), CACHE,
                        use_llm=data.get("llm") is True)
    except Exception as error:  # keep the server alive, tell the user
        return jsonify(error=f"The assistant failed: {error}"), 500

    return jsonify(
        answer=result["answer"],
        intent=result["intent"],
        llm=result["llm"],
        llm_note=result["llm_note"],
        ranking=ranking(result["analysis"]),
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
