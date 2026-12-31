import pandas as pd
from fastapi.testclient import TestClient

from app import agent, tools
from app.main import app

client = TestClient(app)


def post(content: str):
    return client.post("/validate", files={"file": ("data.csv", content, "text/csv")})


def test_health():
    assert client.get("/health").status_code == 200


def test_agent_decision(monkeypatch):
    answers = iter([{"tools": ["duplicates"]}, {"decision": "reject", "reason": "duplicates"}])
    monkeypatch.setattr(agent, "ask_llm", lambda prompt: next(answers))
    body = post("a,b\n1,2\n1,2\n").json()
    assert body["decision"] == "reject"
    assert body["checks"]["duplicates"]["duplicate_ratio"] == 0.5


def test_llm_down_goes_to_human(monkeypatch):
    def fail(prompt):
        raise RuntimeError("down")
    monkeypatch.setattr(agent, "ask_llm", fail)
    assert post("a\n1\n").json()["decision"] == "human_review"


def test_empty_file():
    assert post("").status_code == 400


def test_file_too_large():
    assert post("a\n" + "1\n" * 2_500_001).status_code == 413


def test_invalid_csv():
    assert post('a,b\n"1,2\n').status_code == 400


def test_anomalies_detected():
    df = pd.DataFrame({"x": [10] * 20 + [10_000]})
    assert tools.anomalies(df)["anomaly_ratio"] > 0


def test_anomalies_not_enough_data():
    df = pd.DataFrame({"x": [1, 2, 3]})
    assert tools.anomalies(df)["note"] == "not enough numeric data"


def test_missing_values():
    df = pd.DataFrame({"a": [1, None], "b": [1, 2]})
    assert tools.missing_values(df) == {"missing_ratio": 0.25, "by_column": {"a": 0.5}}


def test_unknown_decision_goes_to_human(monkeypatch):
    answers = iter([{"tools": ["duplicates"]}, {"decision": "maybe"}])
    monkeypatch.setattr(agent, "ask_llm", lambda prompt: next(answers))
    assert post("a\n1\n").json()["decision"] == "human_review" 
