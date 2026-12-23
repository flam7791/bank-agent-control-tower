"""Tier every AI system, map its obligations, check its controls and agent permissions.

Everything here is a proposal for the AI risk committee and counsel: the code never concludes that
a system is "compliant". Findings say which control is missing and why it applies.
"""
from __future__ import annotations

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
    req = ["C01"]
    if t in (1, 2):
        req += ["C02", "C03"]
    if s.get("decisions_per_month", 0) > 0 or s.get("type") == "agent":
        req.append("C04")
    gen_customer = s.get("customer_facing") and s.get("type") in GENERATIVE
    if s.get("type") == "agent" or gen_customer:
        req.append("C05")
    if s.get("type") == "agent":
        req.append("C06")
    p = providers.get(s.get("provider"))
    if p:
        req.append("C07")
        if p.get("critical_or_important"):
            req.append("C08")
    if gen_customer:
        req.append("C09")
    if act["category"].startswith("high-risk") and s.get("use") in reg["ai_act"]["fria_for_uses"]:
        req.append("C10")
    if s.get("personal_data") and (s.get("decisions_per_month", 0) >= 1000 or act["category"].startswith("high-risk")):
        req.append("C11")
    if s.get("type") == "agent":
        req.append("C12")
    return req


def check_control(cid: str, s: dict, t: int, ev: dict, providers: dict, reg: dict, as_of: date) -> tuple[str, str]:
    """Return (status, detail): status is ok, missing, expired or due."""
    e = ev.get((s["id"], cid))
    done = e is not None and e["status"] == "done"
    age = _days(e["date"], as_of) if e else None
    if cid == "C01":
        return ("ok", "owner recorded") if s.get("owner") else ("missing", "no accountable owner")
    if cid == "C02":
        limit = reg["mrm"]["validation_max_age_days"].get(str(t))
        if not done:
            return "missing", "no independent validation on record"
        if limit and age is not None and age > limit:
            return "expired", f"last validation {age} days ago (tier {t} limit {limit})"
        return "ok", f"validated {e['date']}"
    if cid == "C05":
        limit = reg["agents"]["kill_switch_test_max_age_days"]
        if not done:
            return "missing", "no kill-switch test on record"
        if age is not None and age > limit:
            return "expired", f"last tested {age} days ago (limit {limit})"
        return "ok", f"tested {e['date']}"
    if cid == "C06":
        unused = [x["name"] for x in s.get("tools", [])
                  if x["permission"] in reg["agents"]["high_impact_permissions"] and not x.get("used_90d")]
        if unused:
            return "missing", "high-impact permission granted but unused in 90 days: " + ", ".join(unused)
        return "ok", "every high-impact permission in use"
    if cid in ("C07", "C08"):
        p = providers[s["provider"]]
        if cid == "C07":
            return ("ok", f"{p['id']} in the register") if p.get("in_register") else ("missing", f"{p['id']} not in the register of information")
        return ("ok", f"exit plan tested {p['exit_plan_tested']}") if p.get("exit_plan_tested") else ("missing", f"no tested exit plan for {p['id']}")
    if cid == "C10":
        if done:
            return "ok", f"FRIA {e['date']}"
        return "due", f"FRIA needed before {reg['ai_act']['high_risk_annex_iii_applies_from']}"
    if not done:
        return "missing", "no evidence on record"
    return "ok", f"evidence {e['date'] or 'on record'}"


SEVERE_TIER1 = {"C02", "C04", "C05", "C06", "C08", "C09"}


def assess(inventory: dict, providers_doc: dict, evidence: list[dict], cfg: dict, as_of: date) -> dict:
    reg, controls = cfg["regulation"], {c["id"]: c for c in cfg["controls"]["controls"]}
    providers = {p["id"]: p for p in providers_doc["providers"]}
    ev = {(e["system"], e["control"]): e for e in evidence}
    systems = []
    for s in inventory["systems"]:
        t, why = tier(s)
        act = ai_act(s, reg)
        findings = []
        checks = []
        if act["category"].startswith("prohibited"):
            t, why = 1, "proposed prohibited practice"
            when = "since" if date.fromisoformat(act["applies_from"]) <= as_of else "from"
            findings.append({"severity": "high", "control": "AIACT",
                             "text": f"proposed prohibited practice, {act['basis']}; applicable {when} {act['applies_from']}"})
        elif act["category"].startswith("needs"):
            findings.append({"severity": "medium", "control": "AIACT",
                             "text": "AI Act category open: the use is not one the register knows; classify it with counsel"})
        for cid in required_controls(s, t, act, providers, reg):
            status, detail = check_control(cid, s, t, ev, providers, reg, as_of)
            checks.append({"control": cid, "name": controls[cid]["name"], "status": status, "detail": detail})
            if status == "ok":
                continue
            if cid == "C01" or (t == 1 and cid in SEVERE_TIER1 and status != "due"):
                sev = "high"
            elif t == 3:
                sev = "low"
            else:
                sev = "medium"
            findings.append({"severity": sev, "control": cid, "text": f"{controls[cid]['name']}: {detail}"})
        if s.get("type") == "agent" and s.get("autonomy") == "act" and t == 1:
            hi = [x["name"] for x in s.get("tools", []) if x["permission"] in reg["agents"]["high_impact_permissions"]]
            if hi:
                findings.append({"severity": "high", "control": "AUTONOMY",
                                 "text": "tier 1 agent acts without approval on high-impact tools: " + ", ".join(hi)})
        if s.get("provider") not in providers and s.get("provider") != "INTERNAL":
            findings.append({"severity": "medium", "control": "C07", "text": "provider not known to the register"})
        sev = {f["severity"] for f in findings}
        rag = "red" if "high" in sev else "amber" if "medium" in sev else "green"
        order = {"high": 0, "medium": 1, "low": 2}
        findings.sort(key=lambda f: (order[f["severity"]], f["control"]))
        systems.append({"id": s["id"], "name": s["name"], "owner": s.get("owner") or None, "type": s["type"],
                        "use": s.get("use"), "autonomy": s.get("autonomy"), "provider": s.get("provider"),
                        "tier": t, "tier_reason": why, "ai_act": act, "rag": rag,
                        "controls": checks, "findings": findings})

    prov_rows = []
    for p in providers.values():
        users = [x for x in systems if x["provider"] == p["id"]]
        tier1 = [x["id"] for x in users if x["tier"] == 1]
        concentration = len(users) >= 3 or (len(tier1) >= 2 and not p.get("exit_plan_tested"))
        prov_rows.append({"id": p["id"], "service": p["service"], "systems": [x["id"] for x in users],
                          "tier1_systems": tier1, "critical_or_important": p.get("critical_or_important", False),
                          "in_register": p.get("in_register", False), "exit_plan_tested": p.get("exit_plan_tested"),
                          "data_location": p.get("data_location"), "concentration_flag": concentration})

    a = reg["ai_act"]
    deadlines = [
        {"what": "AI Act Article 50 transparency", "date": a["transparency_art50_applies_from"],
         "days_from_as_of": -_days(a["transparency_art50_applies_from"], as_of)},
        {"what": "AI Act high-risk obligations (Annex III)", "date": a["high_risk_annex_iii_applies_from"],
         "days_from_as_of": -_days(a["high_risk_annex_iii_applies_from"], as_of)},
    ]
    for when in sorted({x["ai_act"]["applies_from"] for x in systems if x["ai_act"]["category"].startswith("prohibited")}, reverse=True):
        ids = ", ".join(x["id"] for x in systems if x["ai_act"]["category"].startswith("prohibited") and x["ai_act"]["applies_from"] == when)
        deadlines.insert(0, {"what": f"AI Act Article 5 prohibition, proposed for {ids}", "date": when, "days_from_as_of": -_days(when, as_of)})
    decisions = []
    for x in systems:
        if x["rag"] == "red":
            highs = [f["control"] for f in x["findings"] if f["severity"] == "high"]
            options = ["approve a remediation plan with dates", "restrict autonomy or scope until fixed", "pause the system"]
            if "AIACT" in highs:
                options = ["stop the use", "stop the use while counsel confirms whether the prohibition applies"]
            elif "C01" in highs:
                options = ["assign an owner and register the system", "stop its use until registered"]
            decisions.append({"system": x["id"], "name": x["name"], "tier": x["tier"], "high_findings": highs, "options": options})
    # A use that may already be unlawful is the first thing a committee should see; the rest keep the register's order.
    decisions.sort(key=lambda d: "AIACT" not in d["high_findings"])

    from collections import Counter
    return {
        "as_of": as_of.isoformat(),
        "bank": inventory.get("bank", ""),
        "regulation_checked_on": reg["checked_on"],
        "portfolio": {
            "systems": len(systems),
            "by_tier": {str(k): v for k, v in sorted(Counter(x["tier"] for x in systems).items())},
            "by_rag": {k: Counter(x["rag"] for x in systems).get(k, 0) for k in ("red", "amber", "green")},
            "by_ai_act_category": dict(sorted(Counter(x["ai_act"]["category"] for x in systems).items())),
            "agents": sum(x["type"] == "agent" for x in systems),
            "findings": {k: sum(f["severity"] == k for x in systems for f in x["findings"]) for k in ("high", "medium", "low")},
        },
        "deadlines": deadlines,
        "providers": prov_rows,
        "decisions_for_committee": decisions,
        "systems": systems,
    }
