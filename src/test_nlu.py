from queries import load_local_graph
from kg_context import build_context
from nlu import understand

ctx = build_context(load_local_graph(), "Patient_004")

def check(text, intent, symptoms=(), diseases=(), has_patient=False):
    u = understand(text, ctx, has_patient)
    assert u["intent"] == intent, (text, u)
    assert u["symptoms"] == sorted(symptoms), (text, u)
    assert u["diseases"] == sorted(diseases), (text, u)

def test_nlu():
    check("What could this patient have?", "diagnose", has_patient=True)
    check("I have a fever and a bad cough", "diagnose", ["Cough", "Fever"])
    check("What are the symptoms of flu?", "list_symptoms", diseases=["Influenza"])
    check("Tell me about asthma", "describe_disease", diseases=["Asthma"])
    check("What is the treatment for flu?", "treatment", diseases=["Influenza"])
    check("I feel tired and short of breath", "diagnose", ["Fatigue", "ShortnessOfBreath"])
    check("hello there", "unknown")

if __name__ == "__main__":
    test_nlu()
    print("[PASS] test_nlu")