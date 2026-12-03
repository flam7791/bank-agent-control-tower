"""agentct command line: validate, run."""
from __future__ import annotations

import argparse
import sys
from datetime import date

from . import engine, io, report


def _load(args):
    inv = io.load_json(args.inventory)
    problems = io.validate_inventory(inv)
    return inv, problems


def cmd_validate(args) -> int:
    _, problems = _load(args)
    for p in problems:
        print(f"error: {p}")
    print("inventory ok" if not problems else f"{len(problems)} problem(s)")
    return 1 if problems else 0


def cmd_run(args) -> int:
    inv, problems = _load(args)
    if problems:
        for p in problems:
            print(f"error: {p}")
        print("Fix the inventory first: nothing was assessed.")
        return 1
    try:
        evidence = io.load_evidence(args.evidence)
    except (OSError, io.InputError) as exc:
        print(f"Cannot read evidence: {exc}")
        return 1
    cfg = io.load_config(args.config)
    result = engine.assess(inv, io.load_json(args.providers), evidence, cfg, date.fromisoformat(args.as_of))
    f = report.facts(result, sample=args.sample)
    report.write_all(f, args.out)
    p = f["portfolio"]
    print(f"{p['systems']} systems: {p['by_rag']['red']} red, {p['by_rag']['amber']} amber, {p['by_rag']['green']} green; "
          f"{len(f['decisions_for_committee'])} decision(s) for the committee. Reports in {args.out}")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="agentct", description=__doc__)
    ap.add_argument("--config", default=str(io.CONFIG))
    sp = ap.add_subparsers(dest="cmd", required=True)
    for name, fn in (("validate", cmd_validate), ("run", cmd_run)):
        p = sp.add_parser(name)
        p.add_argument("--inventory", default="data/sample/inventory.json")
        p.set_defaults(fn=fn)
        if name == "run":
            p.add_argument("--providers", default="data/sample/providers.json")
            p.add_argument("--evidence", default="data/sample/evidence.csv")
            p.add_argument("--as-of", default=date.today().isoformat())
            p.add_argument("--out", default="reports/latest")
            p.add_argument("--sample", action="store_true")
    args = ap.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
