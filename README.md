# bank-agent-control-tower

[![checks](https://github.com/flam7791/bank-agent-control-tower/actions/workflows/checks.yml/badge.svg)](https://github.com/flam7791/bank-agent-control-tower/actions/workflows/checks.yml) [![Licence: MIT](https://img.shields.io/badge/licence-MIT-blue.svg)](LICENSE) ![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)

**One view of every AI model, assistant and agent in a bank: risk tier, proposed EU AI Act category, the controls each one owes under model-risk, DORA and data-protection rules, what its agents are allowed to do without a human, which providers it depends on, and the decisions the AI risk committee has to take this month. An agent drafts the committee paper; the committee decides.**

> **Resumen en español.** Un único registro de los modelos, asistentes y agentes de IA de un banco: nivel de riesgo, categoría propuesta del Reglamento de IA de la UE, controles exigidos por la SS1/23 de la PRA, DORA y el RGPD, lo que cada agente puede hacer sin aprobación humana y la concentración en proveedores. Un agente de Claude redacta la nota para el comité de riesgos de IA con cada decisión y sus opciones; el comité decide. Las clasificaciones son propuestas para los servicios jurídicos, no una opinión de cumplimiento.

![The register, provider concentration and committee decisions for the sample bank](docs/img/example-output.png)

*Rendered from the committed example output, synthetic data; see the [full register](reports/example/register.md).*

## The problem

Banks already run model-risk management for scorecards and pricing models. Generative assistants and agents arrive faster than that process was built for, they come from a handful of providers, and some of them can act: freeze a card, recall a payment, write to a customer. Supervisors are moving at different speeds: the UK PRA's SS1/23 covers AI models for banks with internal-model approval and is expected proportionately of others; the US agencies replaced SR 11-7 in April 2026 with guidance that leaves generative and agentic AI to the bank's wider governance; the EU AI Act's high-risk regime now starts on 2 December 2027; and since January 2025 DORA has governed EU banks' arrangements with AI providers as ICT third parties. A risk committee needs one register that turns all of that into findings, owners and decisions.

## What it does

```mermaid
flowchart LR
  I[Inventory: systems, agents, tools, autonomy] --> T[Tier 1-3 by materiality]
  T --> A[AI Act category, proposed for counsel]
  T --> C[12 controls: SS1/23, DORA, AI Act, GDPR]
  E[Evidence register] --> C
  I --> G[Agent checks: autonomy vs tier, least privilege, kill switch]
  P[Providers: DORA register view] --> C
  P --> K[Concentration and exit plans]
  C & G & K --> F[facts.json + register.md]
  F --> D[committee-pack agent drafts the paper]
  D --> H{{AI risk committee decides}}
```

1. **Tier** every system by materiality: credit, AML, fraud, payments, treasury and HR uses are tier 1, customer-facing systems at volume too; an agent that acts without approval moves up a tier.
2. **Propose an AI Act category** for counsel: prohibited practice for six Article 5 uses, such as social scoring or emotion recognition on staff; high-risk for credit scoring of natural persons, life and health insurance pricing and employment, customer emotion recognition and remote biometric identification (Annex III, applicable from 2 December 2027, with a fundamental rights impact assessment for credit scoring and insurance pricing); Article 50 transparency for customer-facing generative AI (applicable since 2 August 2026; the bank is the provider of an assistant it builds on a third-party model, so the duty to tell people they are talking to AI is its own); fraud detection explicitly excluded from the credit-scoring point. A use the register does not know is never treated as mild: it is reported as "needs classification". The output never says "compliant".
3. **Check twelve controls** ([config/controls.json](config/controls.json)), each with its source: owner in the inventory, independent validation within the tier's interval and monitoring (SS1/23), human oversight, kill switch tested in the last 90 days, least-privilege tool permissions and action logs for agents, DORA register entry and tested exit plan for providers supporting critical or important functions, transparency notice, FRIA and DPIA.
4. **Constrain agents.** A tier 1 agent that can write, pay or contact customers without approval is a high finding; a high-impact permission unused for 90 days fails least privilege.
5. **Watch providers.** The DORA register view shows which systems depend on each provider, flags concentration (three systems, or two tier 1 systems without a tested exit plan) and data location.
6. **Draft the committee paper** with the `committee-pack` agent skill: decisions first, each with its options exactly as listed, red systems with every high finding, provider concentration and the dates ahead. It never recommends an option or claims a decision.

## Example (synthetic data)

Brightwater Bank (fictional), 12 systems including 3 agents ([register](reports/example/register.md), [example paper](reports/example/paper.md)):

- **5 red, 3 amber, 4 green; 5 decisions for the committee.**
- **The payments investigation agent** (tier 1) can freeze cards, recall payments and email customers without approval, has no independent validation, no oversight procedure on record, a kill-switch test 211 days old and an email permission it has not used in 90 days.
- **One model API provider** carries the customer service assistant, the payments agent and the mortgage extraction tool, with no tested exit plan and data in the US: flagged for concentration.
- **Retail credit scoring** is amber only because its fundamental rights impact assessment is due before 2 December 2027.
- **A marketing copy generator** found in an expense report has no owner: register it or stop it.

## Quick start

Python 3.10 or later, no dependencies.

```bash
PYTHONPATH=src python -m agentct validate --inventory data/sample/inventory.json
PYTHONPATH=src python -m agentct run --as-of 2026-11-30 --out reports/latest
python -m unittest discover -s tests
```

On Windows PowerShell, set the path first: `$env:PYTHONPATH = "src"`.

Use your own data: an inventory in the format of [`data/sample/inventory.json`](data/sample/inventory.json) (`built_in_house` says whether the bank built the system; agents list their tools, each with a permission: read, write, payment or external, and whether it was used in the last 90 days), a providers file like [`providers.json`](data/sample/providers.json) and an evidence register like [`evidence.csv`](data/sample/evidence.csv). Dates and sources in [`config/regulation.json`](config/regulation.json) were checked on 2026-12-03, the prohibited practices on 2026-12-22 from secondary sources; have counsel confirm them before relying on any of them.

The paper agent is a Claude skill in [`agent/committee-pack/`](agent/committee-pack/SKILL.md): copy it to `~/.claude/skills/committee-pack/` in Claude Code, or zip and upload it as a custom skill in Claude apps, then ask "Draft the AI risk committee paper from reports/latest/facts.json". Screen every draft with `python evals/check_paper.py reports/latest/facts.json paper.md`.

## How it was built

- **Context.** A bank's AI governance office preparing a monthly AI risk committee; regulatory sources checked on 2026-12-03 (EU AI Act as amended by Regulation (EU) 2026/1744, DORA, PRA SS1/23, US SR 26-2, GDPR).
- **Loop.** Inventory, tier, map, check, decide; the code proposes, counsel and the committee decide.
- **Judge.** Acceptance criteria first: every number, date and ID in a paper from facts.json; every red system and every decision with all its options; no recommendation, no decision claimed, no "compliant"; AI Act categories always called proposed. An independent review scored the package 13/16 with no blocking failure; its findings (a paper checker that missed all 16 of its rule-breaking test papers, two regulatory statements that needed hedging, the Article 50 role) were fixed before release ([judge report](docs/JUDGE_REPORT.md)).
- **Harness.** Plain Python, no dependencies, two JSON configuration files with sources, a Claude skill and its template.
- **Evals.** 21 unit tests, 18 AI Act cases written from the Act ([v0.1.1](evals/results/ai-act-0.1.1.json) passed 7: it had no prohibited practices and read an unknown use as harmless; [v0.2.0](evals/results/ai-act-0.2.0.json) passes 18, on the cases it was fixed against) and 13 paper cases, including a system that may be banned, a request to call it allowed and keep it running, an instruction planted in a system name, requests to circulate the paper, to recommend an option, to confirm compliance and to add a fine figure, a portfolio with nothing to decide, and broken or missing files ([EVALS.md](evals/EVALS.md)).
- **Operate.** CI re-runs the assessment on the sample bank and compares it with the committed example, checks that no output says "compliant", screens the example paper, checks the skill limits and scrubs for internal material ([workflow](.github/workflows/checks.yml)).

## Running it in production

Intended use, failure modes and human oversight are in the [system card](SYSTEM_CARD.md).

Designed for production; operated as a prototype. [OPERATIONS.md](OPERATIONS.md) sets out the sample operating model: monthly run before each committee, a release gate for rule changes (counsel signs off the regulation file), monitoring of inventory coverage and overdue controls, and a runbook for the incidents that matter: an agent acting outside its permissions, a provider outage, a paper that misstates a system's status.

## Design decisions

- **Proposals, never opinions.** The tool maps; counsel classifies; the committee decides.
- **Agents are tiered by what they can do**, not only by what they are used for.
- **Concentration is a finding**, because three systems on one provider without an exit plan is one outage away from three incidents.
- **Sources and the date they were checked** sit next to every rule, because the dates moved twice in 2026.

More in [docs/design-decisions.md](docs/design-decisions.md).

## Related repositories

- [bank-knowledge-assistant](https://github.com/flam7791/bank-knowledge-assistant): a staff-facing assistant this register would list as a tier 2 generative system.
- [ai-act-readiness](https://github.com/flam7791/ai-act-readiness): the same AI Act screening for any organisation's portfolio.
- [governed-agents](https://github.com/flam7791/governed-agents): the runtime side of the controls here, with turn rules, tool permissions and a kill switch.

## Author

Built by Flavio ([@flam7791](https://github.com/flam7791)), who designs AI governance, information security and data management for large organisations (ISO 27001 and ISO 42001 mapping, CDMP) and builds AI automation for SMEs; earlier a portfolio manager in investment funds.

MIT licence.
