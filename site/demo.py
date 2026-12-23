"""What the page about this tool lets a visitor change, and how the answer is worked out."""
from __future__ import annotations

import copy
from datetime import date
from pathlib import Path

from agentct.engine import assess
from agentct.io import load_config, load_evidence, load_json

REPO = "bank-agent-control-tower"
FILES = ["src", "config", "examples/northwind"]
ABOUT = "Eight AI systems, one of them an agent that can freeze a card: the controls each one owes, what is missing, and what the committee decides."
CONTROLS_TITLE = "Fix a system, or break it"
CASE = Path(__file__).resolve().parents[1] / "examples/northwind"
INVENTORY, PROVIDERS = load_json(CASE / "inventory.json"), load_json(CASE / "providers.json")
EVIDENCE, CONFIG, AS_OF = load_evidence(CASE / "evidence.csv"), load_config(), date(2026, 11, 30)
RAG = {"red": "bad", "amber": "warn", "green": "good"}
SEVERITY = {"high": "bad", "medium": "warn", "low": ""}
RECENT = "2026-11-10"
STRICT = {"prohibited practice (proposed)": "prohibited", "high-risk (proposed)": "high-risk"}


def _today(s: dict) -> dict:
    done = {e["control"] for e in EVIDENCE if e["system"] == s["id"]}
    provider = next((p for p in PROVIDERS["providers"] if p["id"] == s["provider"]), None)
    return {"owner": bool(s["owner"]), "alone": s.get("autonomy") == "act", "validated": "C02" in done, "oversight": "C04" in done,
            "kill_switch": "C05" in done, "tidy": all(t.get("used_90d") for t in s.get("tools", [])),
            "exit_plan": bool(provider and provider["exit_plan_tested"])}


PRESETS = {"system": {s["id"]: _today(s) for s in INVENTORY["systems"]}}
AGENTS = {"name": "system", "values": [s["id"] for s in INVENTORY["systems"] if s["type"] == "agent"]}
BOUGHT = {"name": "system", "values": [s["id"] for s in INVENTORY["systems"] if s["provider"] != "INTERNAL"]}
STATE = {"system": "AI-06", **PRESETS["system"]["AI-06"]}
CONTROLS = [
    {"name": "system", "type": "select", "label": "System", "options": [{"value": s["id"], "text": s["name"]} for s in INVENTORY["systems"]]},
    {"name": "alone", "type": "toggle", "label": "It acts without asking a person", "only": AGENTS,
     "hint": "This agent can freeze a card and recall a payment."},
    {"name": "owner", "type": "toggle", "label": "It has a named owner"},
    {"name": "validated", "type": "toggle", "label": "Someone independent has validated it"},
    {"name": "oversight", "type": "toggle", "label": "Human oversight is defined"},
    {"name": "kill_switch", "type": "toggle", "label": "Its kill switch was tested this month", "only": AGENTS},
    {"name": "tidy", "type": "toggle", "label": "It has no permission it does not use", "only": AGENTS},
    {"name": "exit_plan", "type": "toggle", "label": "We have tested how to leave its provider", "only": BOUGHT},
]


def _run(state: dict) -> dict:
    inventory, providers = copy.deepcopy(INVENTORY), copy.deepcopy(PROVIDERS)
    s = next(x for x in inventory["systems"] if x["id"] == state["system"])
    today = PRESETS["system"][s["id"]]
    s["owner"] = (s["owner"] or "Named owner") if state["owner"] else ""
    evidence = list(EVIDENCE)
    for name, control in (("validated", "C02"), ("oversight", "C04"), ("kill_switch", "C05")):
        if state[name] != today[name]:
            evidence = [e for e in evidence if (e["system"], e["control"]) != (s["id"], control)]
            if state[name]:
                evidence.append({"system": s["id"], "control": control, "status": "done", "date": RECENT})
    if s["type"] == "agent":
        s["autonomy"] = "act" if state["alone"] else "act-with-approval"
        if state["tidy"] != today["tidy"]:
            s["tools"] = [t for t in s["tools"] if t.get("used_90d")] if state["tidy"] else [{**t, "used_90d": False} for t in s["tools"]]
    for p in providers["providers"]:
        if p["id"] == s["provider"] and state["exit_plan"] != today["exit_plan"]:
            p["exit_plan_tested"] = RECENT if state["exit_plan"] else None
    return assess(inventory, providers, evidence, CONFIG, AS_OF)


def view(state: dict) -> dict:
    result = _run(state)
    s = next(x for x in result["systems"] if x["id"] == state["system"])
    decision = next((d for d in result["decisions_for_committee"] if d["system"] == s["id"]), None)
    counts = result["portfolio"]["by_rag"]
    high = sum(f["severity"] == "high" for f in s["findings"])
    gaps = f"{high} serious gap{'' if high == 1 else 's'}" if high else "no serious gap"
    title = f"{s['name']}: {s['rag']}, {gaps}"
    text = f"For the committee: {'; or '.join(decision['options'])}." if decision else "Nothing for the committee to decide."
    blocks: list[dict] = [{"type": "verdict", "tone": RAG[s["rag"]], "title": title, "text": text}]
    if s["findings"]:
        blocks.append({"type": "table", "title": "What is missing", "columns": [{"text": "Finding"}, {"text": "Severity"}],
                       "rows": [{"cells": [f["text"][0].upper() + f["text"][1:], {"text": f["severity"], "tone": SEVERITY[f["severity"]]}]}
                                for f in s["findings"]]})
    blocks.append({"type": "table", "title": "All eight systems", "columns": [
        {"text": "System"}, {"text": "Tier", "num": True}, {"text": "EU AI Act"}, {"text": "Status"}],
        "rows": [{"picked": x["id"] == s["id"], "cells": [
            {"text": x["name"], "set": {"system": x["id"]}}, x["tier"], STRICT.get(x["ai_act"]["category"], "not restricted"),
            {"text": x["rag"], "tone": RAG[x["rag"]]}]} for x in result["systems"]]})
    red = f"{counts['red']} of 8 systems {'is' if counts['red'] == 1 else 'are'} red."
    if state == STATE:
        answer = (f"{red} The payments agent is popular and worth its cost, but it can move money without asking anyone. "
                  "Tick the fixes and watch what the committee still has to decide.")
    elif s["ai_act"]["category"].startswith("prohibited"):
        answer = f"{red} No control can fix this one: what it does looks prohibited, so both of the committee's options stop it."
    elif decision:
        answer = f"{red} {s['name']} still goes to the committee, with {gaps}."
    else:
        answer = f"{red} {s['name']} no longer needs the committee."
    return {"answer": answer, "blocks": blocks}
