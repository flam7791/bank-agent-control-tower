# System card: bank-agent-control-tower

| | |
|---|---|
| Type | Register of a bank's AI systems and agents: tiers, controls, permissions, concentration |
| Model | The code is deterministic, has no dependencies, makes no model or network call and runs offline. The optional Claude skill `agent/committee-pack` drafts the AI risk committee paper. |
| Stage | Prototype on synthetic data; [OPERATIONS.md](OPERATIONS.md) is a sample operating model |

## Intended use

Give a bank's AI risk committee one view of its AI systems, what each one owes under model-risk,
DORA, AI Act and data-protection rules, and the decisions due this month.

## Out of scope

- Legal classification: AI Act categories are proposals for counsel
- Validating a model or testing a control
- Stopping an agent: the register reports, the runtime enforces

## Data

A fictional bank. Real use holds system and provider data that is commercially sensitive.

## How it can fail

- **A use is described too kindly.** The category follows the `use` the owner records; an unknown
  use is flagged, a wrong one is not. Counsel reads the description.
- **A system is missing from the inventory.** Nothing here discovers systems; reconcile with
  procurement and expense data.
- **A rule or date is out of date.** Sources were checked on 3 December 2026 and the prohibited
  practices on 22 December, from secondary sources; counsel reviews `config/regulation.json`.
- **Evidence is recorded but false.** The tool reads the evidence register and does not test the
  control behind it.
- **A paper breaks a rule in new wording.** All 16 of the independent review's test papers are
  caught; the checker recognises known patterns only.

## Evaluation

21 unit tests, 18 AI Act cases (v0.1.1 passed 7), a reproducible example and a check that no output
says "compliant", in CI. Paper: 12 of 12 must-pass cases, model-run with Claude.

## Human oversight

Counsel confirms categories, the second line owns the control list, the secretary reads each paper
and the committee decides.

## Running without a commercial API

The code never needs one. The skill's instructions are plain text and can be given to a local
open-weight model, but they have been evaluated with Claude only: run the thirteen cases in
`evals/EVALS.md` on the model you choose, and screen its output with `evals/check_paper.py`, before
relying on it.
