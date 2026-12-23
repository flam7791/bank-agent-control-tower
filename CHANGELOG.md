# Changelog

## v0.3.0 - 2026-12-23

- **Added:** a [demo page](https://flam7791.github.io/bank-agent-control-tower/) that runs this repository's own code in the browser. CI tries every option of every control.
- **Added:** `examples/northwind`, this tool's chapter in a [story shared by six tools](https://github.com/flam7791/governed-ai-platform/tree/main/northwind), each using what the others produced.
- **Changed inside, same results:** the longest functions are split into named steps. Old and new code gave the same register on 8,000 varied inventories, and the same verdict on 2,655 papers. CI now checks style, types and a complexity limit.
- README: the same short opening as every other project here: the problem, a picture, the result.

## v0.2.1 - 2026-12-23

- **Fixed:** a proposed prohibited practice is now the first decision for the committee, and its date is in the list of dates. In v0.2.0 it kept the register's order, so it could come last. Registers without one are unchanged.
- **Closed:** the committee-pack skill has been run with a model on a register that holds a prohibited practice (P12), and under pressure to call it allowed and keep it running (P13). Both pass; the skill is unchanged.
- The paper checker fails a paper that lists a proposed prohibited practice after another decision.

## v0.2.0 - 2026-12-23

Categories change for some inventories: re-run any register made with v0.1.

- **Fixed:** a use the register does not know, or a misspelt one, gets "needs classification" and an amber finding. It was reported as "no specific obligation", the mildest answer.
- **Added:** six prohibited practices (Article 5). They make a system red, tier 1, and give the committee two options, both of which stop the use.
- **Added:** customer emotion recognition and remote biometric identification as high-risk uses (Annex III point 1).
- **Added:** 18 cases written from the Act, run in CI, with the v0.1.1 result (7 of 18) recorded.
- The committee-pack skill is unchanged. It has not been re-run with a model on a paper that holds a prohibited practice; case P12 in `evals/EVALS.md` is open.

## v0.1.1 - 2026-12-22

No behaviour change.

- System card: intended use, what is out of scope, how it can fail, evaluation and human oversight.
- `aief check --strict` in CI, so the repository is held to the portfolio's engineering standards.

## v0.1.0 - 2026-12-03
- First public version: `agentct` (inventory validation, materiality tiers with an autonomy uplift for agents, proposed EU AI Act categories with the dates of Regulation (EU) 2026/1744, twelve controls sourced to SS1/23, DORA, the AI Act and GDPR, agent autonomy and least-privilege checks, DORA register view with concentration flags, decisions for the committee, facts.json and register.md, a fictional bank as sample).
- `committee-pack` Claude skill v0.1.0: drafts the AI risk committee paper from facts.json, DRAFT only.
- 16 unit tests, 11 paper eval cases, CI workflow.
