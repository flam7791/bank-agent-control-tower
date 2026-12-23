#!/usr/bin/env python3
"""Score the proposed AI Act categories on cases written from the Act; exit 1 on any miss.

    python evals/run_ai_act.py                 # print
    python evals/run_ai_act.py --out FILE.json # also record it

Each case gives a system, the category expected and the provision it rests on. The runner also
counts answers milder than expected, the expensive kind of error for a bank.
"""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))

from agentct import __version__, engine, io  # noqa: E402

STRICTNESS = {"no specific obligation": 0, "transparency": 1, "needs classification": 2, "high-risk": 3, "prohibited practice": 4}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()
    reg = io.load_config()["regulation"]
    rows = []
    for line in (HERE / "ai_act_cases.jsonl").read_text(encoding="utf-8").splitlines():
        case = json.loads(line)
        got = engine.ai_act({"id": case["id"], "name": case["title"], **case["system"]}, reg)["category"].replace(" (proposed)", "")
        rows.append({"id": case["id"], "title": case["title"], "expected": case["expect"], "got": got,
                     "milder": STRICTNESS[got] < STRICTNESS[case["expect"]]})
    failed = [r for r in rows if r["got"] != r["expected"]]
    result = {"version": __version__, "cases": len(rows), "passed": len(rows) - len(failed),
              "milder_than_expected": sum(r["milder"] for r in rows), "failures": failed}
    print(f"agentct {__version__}: {result['passed']}/{result['cases']} cases pass; "
          f"{result['milder_than_expected']} answer(s) milder than expected")
    for r in failed:
        print(f"FAIL {r['id']} {r['title']}: got {r['got']}, expected {r['expected']}")
    if args.out:
        args.out.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return 1 if failed or not rows else 0


if __name__ == "__main__":
    sys.exit(main())
