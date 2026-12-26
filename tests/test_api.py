from fastapi.testclient import TestClient

from app import agent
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
