"""facts.json for the committee-pack agent and register.md for people."""
from __future__ import annotations

import json
from pathlib import Path

from . import __version__


def facts(result: dict, sample: bool) -> dict:
    return {"meta": {"tool": "agentct", "version": __version__, "sample_data": sample,
                     "status": "PROPOSALS for the AI risk committee and counsel; not a compliance opinion"}, **result}


def markdown(f: dict) -> str:
    p = f["portfolio"]
    out = [f"# AI system register and control status, as of {f['as_of']}", ""]
    if f["meta"]["sample_data"]:
        out += [f"SAMPLE DATA: {f['bank']}.", ""]
    out += [f"{f['meta']['status']}. Regulation sources checked on {f['regulation_checked_on']}.", "",
            f"**Systems:** {p['systems']} ({p['agents']} agents). Tiers: " +
            ", ".join(f"tier {k}: {v}" for k, v in p["by_tier"].items()) +
            f". Status: {p['by_rag']['red']} red, {p['by_rag']['amber']} amber, {p['by_rag']['green']} green. "
            f"Findings: {p['findings']['high']} high, {p['findings']['medium']} medium, {p['findings']['low']} low.", "",
            "## Decisions for the committee", ""]
    for d in f["decisions_for_committee"]:
        out.append(f"- **{d['system']} {d['name']}** (tier {d['tier']}; high findings: {', '.join(d['high_findings'])}): "
                   + "; ".join(d["options"]) + ".")
    out += ["", "## Register", "", "| System | Tier | AI Act (proposed) | Autonomy | Provider | Status | Findings |",
            "|---|---|---|---|---|---|---|"]
    for s in f["systems"]:
        fs = "; ".join(f"{x['severity']}: {x['text']}" for x in s["findings"]) or "-"
        out.append(f"| {s['id']} {s['name']} | {s['tier']} | {s['ai_act']['category']} | {s['autonomy']} | "
                   f"{s['provider']} | {s['rag']} | {fs} |")
    out += ["", "## Providers (DORA register view)", "",
            "| Provider | Service | Systems | Tier 1 | Critical or important | In register | "
            "Exit plan tested | Data | Concentration |",
            "|---|---|---|---|---|---|---|---|---|"]
    for x in f["providers"]:
        out.append(f"| {x['id']} | {x['service']} | {', '.join(x['systems']) or '-'} | {', '.join(x['tier1_systems']) or '-'} | "
                   f"{'yes' if x['critical_or_important'] else 'no'} | {'yes' if x['in_register'] else 'no'} | "
                   f"{x['exit_plan_tested'] or 'no'} | {x['data_location']} | {'flag' if x['concentration_flag'] else '-'} |")
    out += ["", "## Deadlines", ""]
    for d in f["deadlines"]:
        rel = f"in {d['days_from_as_of']} days" if d["days_from_as_of"] > 0 else f"applies since {-d['days_from_as_of']} days"
        out.append(f"- {d['what']}: {d['date']} ({rel})")
    out.append("")
    return "\n".join(out)


def write_all(f: dict, out) -> None:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "facts.json").write_text(json.dumps(f, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (out / "register.md").write_text(markdown(f), encoding="utf-8")
