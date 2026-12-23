"""Tier every AI system, map its obligations, check its controls and agent permissions.

Everything here is a proposal for the AI risk committee and counsel: the code never concludes that
a system is "compliant". Findings say which control is missing and why it applies.
"""
from __future__ import annotations

from collections import Counter
from datetime import date

HIGH_MATERIALITY_USES = {"creditworthiness", "aml", "fraud_detection", "payments", "treasury", "employment",
                         "life_health_insurance_pricing", "customer_emotion_recognition", "remote_biometric_identification"}
GENERATIVE = {"genai", "agent"}


def _days(a: str | None, as_of: date) -> int | None:
    if not a:
        return None
    try:
        return (as_of - date.fromisoformat(a)).days
    except ValueError:
        return None


def tier(s: dict) -> tuple[int, str]:
    """Model-risk tier 1 (most material) to 3, with the reason."""
    if s.get("use") in HIGH_MATERIALITY_USES:
        t, why = 1, f"material use ({s['use']})"
    elif s.get("customer_facing") and s.get("decisions_per_month", 0) >= 10000:
        t, why = 1, "customer-facing at volume"
    elif s.get("personal_data") or s.get("customer_facing") or s.get("decisions_per_month", 0) >= 1000:
        t, why = 2, "personal data, customers or volume"
    else:
        t, why = 3, "internal, no personal data, low volume"
    if s.get("type") == "agent" and s.get("autonomy") == "act" and t > 1:
        t, why = t - 1, why + "; raised one tier because the agent acts without approval"
    return t, why


def ai_act(s: dict, reg: dict) -> dict:
    a = reg["ai_act"]
    # The bank is the provider of a system it builds and puts into service under its own name, even on a
    # third-party model (Article 3(3)); for a vendor's system it is the deployer.
    role = "provider and deployer" if s.get("built_in_house") or s.get("provider") == "INTERNAL" else "deployer"
    use = s.get("use")
    if use in a["prohibited_uses"]:
        p = a["prohibited_uses"][use]
        return {"category": "prohibited practice (proposed)", "basis": p["basis"], "role": role, "applies_from": p["applies_from"]}
    if use in a["high_risk_uses"]:
        hr = a["high_risk_uses"][use]
        return {"category": "high-risk (proposed)", "basis": hr["basis"], "role": role,
                "applies_from": a["high_risk_annex_iii_applies_from"]}
    if use not in a["other_known_uses"]:
        # An unknown or misspelt use must never read as a mild one.
        return {"category": "needs classification (proposed)", "basis": "the use is not one the register knows",
                "role": role, "applies_from": None}
    if s.get("customer_facing") and s.get("type") in GENERATIVE:
        basis = ("Article 50(1): as provider, design the system so people are told they interact with AI"
                 if "provider" in role else "Article 50: transparency duties of the deployer; the provider informs users")
        return {"category": "transparency (proposed)", "basis": basis,
                "role": role, "applies_from": a["transparency_art50_applies_from"]}
    basis = "not a listed high-risk use"
    if use == "fraud_detection":
        basis = "fraud detection is excluded from Annex III point 5(b)"
    return {"category": "no specific obligation (proposed)", "basis": basis, "role": role, "applies_from": None}


def required_controls(s: dict, t: int, act: dict, providers: dict, reg: dict) -> list[str]:
    """The controls a system owes, from its tier, its category, its provider and what it can do."""
    volume, agent = s.get("decisions_per_month", 0), s.get("type") == "agent"
    generative_for_customers = bool(s.get("customer_facing")) and s.get("type") in GENERATIVE
    high_risk = act["category"].startswith("high-risk")
    provider = providers.get(s.get("provider"))
    owed = [
        ("C01", True),
        ("C02", t in (1, 2)),
        ("C03", t in (1, 2)),
        ("C04", volume > 0 or agent),
        ("C05", agent or generative_for_customers),
        ("C06", agent),
        ("C07", provider is not None),
        ("C08", provider is not None and bool(provider.get("critical_or_important"))),
        ("C09", generative_for_customers),
        ("C10", high_risk and s.get("use") in reg["ai_act"]["fria_for_uses"]),
        ("C11", bool(s.get("personal_data")) and (volume >= 1000 or high_risk)),
        ("C12", agent),
    ]
    return [control for control, needed in owed if needed]


def _dated(e: dict | None, limit: int | None, as_of: date, words: dict) -> tuple[str, str]:
    """A control whose evidence goes out of date after `limit` days."""
    if e is None or e["status"] != "done":
        return "missing", words["missing"]
    age = _days(e["date"], as_of)
    if limit and age is not None and age > limit:
        return "expired", words["expired"].format(age=age, limit=limit)
    return "ok", words["ok"].format(date=e["date"])


def _least_privilege(s: dict, reg: dict) -> tuple[str, str]:
    unused = [x["name"] for x in s.get("tools", [])
              if x["permission"] in reg["agents"]["high_impact_permissions"] and not x.get("used_90d")]
    if unused:
        return "missing", "high-impact permission granted but unused in 90 days: " + ", ".join(unused)
    return "ok", "every high-impact permission in use"


def _provider_control(cid: str, p: dict) -> tuple[str, str]:
    if cid == "C07":
        if p.get("in_register"):
            return "ok", f"{p['id']} in the register"
        return "missing", f"{p['id']} not in the register of information"
    if p.get("exit_plan_tested"):
        return "ok", f"exit plan tested {p['exit_plan_tested']}"
    return "missing", f"no tested exit plan for {p['id']}"


def check_control(cid: str, s: dict, t: int, ev: dict, providers: dict, reg: dict, as_of: date) -> tuple[str, str]:
    """Return (status, detail): status is ok, missing, expired or due."""
    e = ev.get((s["id"], cid))
    evidence = e["date"] if e is not None and e["status"] == "done" else None
    done = e is not None and e["status"] == "done"
    if cid == "C01":
        return ("ok", "owner recorded") if s.get("owner") else ("missing", "no accountable owner")
    if cid == "C02":
        return _dated(e, reg["mrm"]["validation_max_age_days"].get(str(t)), as_of, {
            "missing": "no independent validation on record", "ok": "validated {date}",
            "expired": f"last validation {{age}} days ago (tier {t} limit {{limit}})"})
    if cid == "C05":
        return _dated(e, reg["agents"]["kill_switch_test_max_age_days"], as_of, {
            "missing": "no kill-switch test on record", "ok": "tested {date}", "expired": "last tested {age} days ago (limit {limit})"})
    if cid == "C06":
        return _least_privilege(s, reg)
    if cid in ("C07", "C08"):
        return _provider_control(cid, providers[s["provider"]])
    if cid == "C10":
        due = f"FRIA needed before {reg['ai_act']['high_risk_annex_iii_applies_from']}"
        return ("ok", f"FRIA {evidence}") if done else ("due", due)
    return ("ok", f"evidence {evidence or 'on record'}") if done else ("missing", "no evidence on record")


SEVERE_TIER1 = {"C02", "C04", "C05", "C06", "C08", "C09"}
SEVERITY = {"high": 0, "medium": 1, "low": 2}


def _severity(cid: str, t: int, status: str) -> str:
    if cid == "C01" or (t == 1 and cid in SEVERE_TIER1 and status != "due"):
        return "high"
    return "low" if t == 3 else "medium"


def _category_findings(act: dict, as_of: date) -> list[dict]:
    if act["category"].startswith("prohibited"):
        when = "since" if date.fromisoformat(act["applies_from"]) <= as_of else "from"
        return [{"severity": "high", "control": "AIACT",
                 "text": f"proposed prohibited practice, {act['basis']}; applicable {when} {act['applies_from']}"}]
    if act["category"].startswith("needs"):
        return [{"severity": "medium", "control": "AIACT",
                 "text": "AI Act category open: the use is not one the register knows; classify it with counsel"}]
    return []


def _autonomy_findings(s: dict, t: int, reg: dict) -> list[dict]:
    if s.get("type") != "agent" or s.get("autonomy") != "act" or t != 1:
        return []
    tools = [x["name"] for x in s.get("tools", []) if x["permission"] in reg["agents"]["high_impact_permissions"]]
    return [{"severity": "high", "control": "AUTONOMY",
             "text": "tier 1 agent acts without approval on high-impact tools: " + ", ".join(tools)}] if tools else []


def _assess_system(s: dict, providers: dict, controls: dict, ev: dict, reg: dict, as_of: date) -> dict:
    act = ai_act(s, reg)
    t, why = (1, "proposed prohibited practice") if act["category"].startswith("prohibited") else tier(s)
    findings, checks = _category_findings(act, as_of), []
    for cid in required_controls(s, t, act, providers, reg):
        status, detail = check_control(cid, s, t, ev, providers, reg, as_of)
        name = controls[cid]["name"]
        checks.append({"control": cid, "name": name, "status": status, "detail": detail})
        if status != "ok":
            findings.append({"severity": _severity(cid, t, status), "control": cid, "text": f"{name}: {detail}"})
    findings += _autonomy_findings(s, t, reg)
    if s.get("provider") not in providers and s.get("provider") != "INTERNAL":
        findings.append({"severity": "medium", "control": "C07", "text": "provider not known to the register"})
    findings.sort(key=lambda f: (SEVERITY[f["severity"]], f["control"]))
    severities = {f["severity"] for f in findings}
    return {"id": s["id"], "name": s["name"], "owner": s.get("owner") or None, "type": s["type"],
            "use": s.get("use"), "autonomy": s.get("autonomy"), "provider": s.get("provider"),
            "tier": t, "tier_reason": why, "ai_act": act,
            "rag": "red" if "high" in severities else "amber" if "medium" in severities else "green",
            "controls": checks, "findings": findings}


def _concentration(p: dict, systems: list[dict]) -> dict:
    """Who depends on one provider: three systems, or two material ones with no tested way out."""
    users = [x for x in systems if x["provider"] == p["id"]]
    tier1 = [x["id"] for x in users if x["tier"] == 1]
    return {"id": p["id"], "service": p["service"], "systems": [x["id"] for x in users],
            "tier1_systems": tier1, "critical_or_important": p.get("critical_or_important", False),
            "in_register": p.get("in_register", False), "exit_plan_tested": p.get("exit_plan_tested"),
            "data_location": p.get("data_location"),
            "concentration_flag": len(users) >= 3 or (len(tier1) >= 2 and not p.get("exit_plan_tested"))}


def _deadlines(systems: list[dict], reg: dict, as_of: date) -> list[dict]:
    prohibited: dict[str, list[str]] = {}
    for x in systems:
        if x["ai_act"]["category"].startswith("prohibited"):
            prohibited.setdefault(x["ai_act"]["applies_from"], []).append(x["id"])
    dates = [(f"AI Act Article 5 prohibition, proposed for {', '.join(ids)}", day) for day, ids in sorted(prohibited.items())]
    dates += [("AI Act Article 50 transparency", reg["ai_act"]["transparency_art50_applies_from"]),
              ("AI Act high-risk obligations (Annex III)", reg["ai_act"]["high_risk_annex_iii_applies_from"])]
    return [{"what": what, "date": day, "days_from_as_of": (date.fromisoformat(day) - as_of).days} for what, day in dates]


def _decisions(systems: list[dict]) -> list[dict]:
    out = []
    for x in systems:
        if x["rag"] != "red":
            continue
        highs = [f["control"] for f in x["findings"] if f["severity"] == "high"]
        if "AIACT" in highs:
            options = ["stop the use", "stop the use while counsel confirms whether the prohibition applies"]
        elif "C01" in highs:
            options = ["assign an owner and register the system", "stop its use until registered"]
        else:
            options = ["approve a remediation plan with dates", "restrict autonomy or scope until fixed", "pause the system"]
        out.append({"system": x["id"], "name": x["name"], "tier": x["tier"], "high_findings": highs, "options": options})
    # A use that may already be unlawful is the first thing a committee should see; the rest keep the register's order.
    return sorted(out, key=lambda d: "AIACT" not in d["high_findings"])


def _summary(systems: list[dict]) -> dict:
    findings = [f["severity"] for x in systems for f in x["findings"]]
    colours = [x["rag"] for x in systems]
    return {"systems": len(systems),
            "by_tier": {str(k): v for k, v in sorted(Counter(x["tier"] for x in systems).items())},
            "by_rag": {k: colours.count(k) for k in ("red", "amber", "green")},
            "by_ai_act_category": dict(sorted(Counter(x["ai_act"]["category"] for x in systems).items())),
            "agents": sum(x["type"] == "agent" for x in systems),
            "findings": {k: findings.count(k) for k in ("high", "medium", "low")}}


def assess(inventory: dict, providers_doc: dict, evidence: list[dict], cfg: dict, as_of: date) -> dict:
    reg, controls = cfg["regulation"], {c["id"]: c for c in cfg["controls"]["controls"]}
    providers = {p["id"]: p for p in providers_doc["providers"]}
    ev = {(e["system"], e["control"]): e for e in evidence}
    systems = [_assess_system(s, providers, controls, ev, reg, as_of) for s in inventory["systems"]]
    return {"as_of": as_of.isoformat(), "bank": inventory.get("bank", ""), "regulation_checked_on": reg["checked_on"],
            "portfolio": _summary(systems), "deadlines": _deadlines(systems, reg, as_of),
            "providers": [_concentration(p, systems) for p in providers.values()],
            "decisions_for_committee": _decisions(systems), "systems": systems}
