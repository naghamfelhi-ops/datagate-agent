import json
import logging
import os

import httpx
from opentelemetry import trace

from app.tools import TOOLS

tracer = trace.get_tracer("datagate.agent")
DECISIONS = {"accept", "reject", "human_review"}


def ask_llm(prompt: str) -> dict:
    response = httpx.post(
        f"{os.environ['LLM_BASE_URL']}/chat/completions",
        headers={"Authorization": f"Bearer {os.environ['LLM_API_KEY']}"},
        json={"model": os.environ["LLM_MODEL"], "temperature": 0,
              "messages": [{"role": "user", "content": prompt}]},
        timeout=30,
    )
    response.raise_for_status()
    text = response.json()["choices"][0]["message"]["content"]
    return json.loads(text[text.find("{"): text.rfind("}") + 1])


def choose_tools(df) -> list:
    with tracer.start_as_current_span("agent.choose_tools"):
        profile = {"rows": len(df), "columns": df.dtypes.astype(str).to_dict()}
        answer = ask_llm(f"Data profile: {profile}. Choose the quality checks among {list(TOOLS)}. "
                         'Reply only with JSON: {"tools": [...]}')
        return [t for t in answer["tools"] if t in TOOLS] or list(TOOLS)


def decide(results: dict) -> dict:
    with tracer.start_as_current_span("agent.decide"):
        answer = ask_llm(f"Quality results: {results}. Decide: accept, reject or human_review. "
                         'Reply only with JSON: {"decision": "...", "reason": "..."}')
        if answer.get("decision") not in DECISIONS:
            raise ValueError("invalid decision")
        return {"decision": answer["decision"], "reason": str(answer.get("reason", ""))}


def run_agent(df) -> dict:
    try:
        selected = choose_tools(df)
    except Exception:
        logging.exception("LLM unavailable, running all checks")
        selected = list(TOOLS)
    results = {}
    for name in selected:
        with tracer.start_as_current_span(f"tool.{name}"):
            results[name] = TOOLS[name](df)
    try:
        verdict = decide(results)
    except Exception:
        logging.exception("LLM decision failed")
        verdict = {"decision": "human_review", "reason": "LLM unavailable or invalid answer"}
    return {**verdict, "checks": results}
