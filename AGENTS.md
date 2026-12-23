# AGENTS.md

Instructions for coding agents working in this repository.

## Commands

```bash
python -m unittest discover -s tests
PYTHONPATH=src python -m agentct validate --inventory data/sample/inventory.json
PYTHONPATH=src python -m agentct run --as-of 2026-11-30 --out reports/example --sample
python evals/make_cases.py                      # rebuild eval inputs after a facts.json change
python evals/check_paper.py <facts.json> <paper.md>
python evals/run_ai_act.py                      # AI Act categories, 18 cases; must all pass
python tools/check_limits.py --platform claude-skill agent/committee-pack
python tools/scrub_check.py .
```

## Invariants nobody may weaken

1. No output says a system is compliant, certified or approved; AI Act categories are proposals for counsel. A test and a CI step enforce it.
2. Every rule that cites a regulation carries its source in `config/regulation.json` or `config/controls.json`; a date change updates `checked_on` and is reviewed by counsel.
3. A tier 1 agent acting without approval on a write, payment or external tool is a high finding; never relax it to make the example greener.
4. Input validation messages never quote free text from the inventory.
5. The committee-pack agent drafts; it never recommends an option or claims a decision. Every number, date and ID in a paper comes from facts.json.
6. A use the register does not know is "needs classification", never "no specific obligation".
7. No runtime dependencies and no model calls in the pipeline.
8. A change to the rules or the facts.json format updates `reports/example`, the eval inputs and the CHANGELOG in the same commit, and re-runs the regression set in `evals/EVALS.md`.
