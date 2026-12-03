"""Load configuration and the three inputs (inventory, providers, evidence)."""
from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "config"


class InputError(ValueError):
    pass


def load_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def load_config(d=CONFIG):
    d = Path(d)
    return {"regulation": load_json(d / "regulation.json"), "controls": load_json(d / "controls.json")}


SYSTEM_FIELDS = ("id", "name", "type", "use")
TYPES = {"rules", "ml", "genai", "agent"}
AUTONOMY = {"suggest", "act-with-approval", "act"}
PERMISSIONS = {"read", "write", "payment", "external"}


def validate_inventory(inv: dict) -> list[str]:
    """Problems that stop the run. Messages name the field, never quote free text."""
    out, seen = [], set()
    systems = inv.get("systems")
    if not isinstance(systems, list) or not systems:
        return ["inventory has no systems"]
    for i, s in enumerate(systems, 1):
        missing = [f for f in SYSTEM_FIELDS if not s.get(f)]
        if missing:
            out.append(f"system {i}: missing {', '.join(missing)}")
            continue
        if s["id"] in seen:
            out.append(f"system {i}: duplicate id")
        seen.add(s["id"])
        if s["type"] not in TYPES:
            out.append(f"{s['id']}: type must be one of {', '.join(sorted(TYPES))}")
        if s.get("autonomy") and s["autonomy"] not in AUTONOMY:
            out.append(f"{s['id']}: autonomy must be one of {', '.join(sorted(AUTONOMY))}")
        if s["type"] == "agent" and not s.get("tools"):
            out.append(f"{s['id']}: an agent must list its tools and their permissions")
        for t in s.get("tools", []):
            if t.get("permission") not in PERMISSIONS:
                out.append(f"{s['id']}: tool permission must be one of {', '.join(sorted(PERMISSIONS))}")
    return out


def load_evidence(path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        if not {"system", "control", "status"} <= set(reader.fieldnames or []):
            raise InputError("evidence file needs columns system, control, status (and date)")
        return [{"system": r["system"], "control": r["control"], "status": r["status"].strip().lower(),
                 "date": (r.get("date") or "").strip() or None} for r in reader]
