# AI system register and control status, as of 2026-11-30

SAMPLE DATA: Northwind Group (fictional bank and insurer).

PROPOSALS for the AI risk committee and counsel; not a compliance opinion. Regulation sources checked on 2026-12-03.

**Systems:** 8 (1 agents). Tiers: tier 1: 4, tier 2: 3, tier 3: 1. Status: 4 red, 4 amber, 0 green. Findings: 8 high, 8 medium, 1 low.

## Decisions for the committee

- **AI-03 Contact-centre voice coaching** (tier 1; high findings: AIACT): stop the use; stop the use while counsel confirms whether the prohibition applies.
- **AI-05 CV screening** (tier 1; high findings: C02): approve a remediation plan with dates; restrict autonomy or scope until fixed; pause the system.
- **AI-06 Payments investigation agent** (tier 1; high findings: AUTONOMY, C04, C05, C06, C08): approve a remediation plan with dates; restrict autonomy or scope until fixed; pause the system.
- **AI-08 Briefing assistant** (tier 3; high findings: C01): assign an owner and register the system; stop its use until registered.

## Register

| System | Tier | AI Act (proposed) | Autonomy | Provider | Status | Findings |
|---|---|---|---|---|---|---|
| AI-01 Customer email drafting | 2 | no specific obligation (proposed) | suggest | P-01 | amber | medium: Exit plan for a provider supporting a critical or important function: no tested exit plan for P-01 |
| AI-02 Claims file summariser | 2 | no specific obligation (proposed) | suggest | P-01 | amber | medium: Exit plan for a provider supporting a critical or important function: no tested exit plan for P-01 |
| AI-03 Contact-centre voice coaching | 1 | prohibited practice (proposed) | suggest | P-02 | red | high: proposed prohibited practice, Article 5(1)(f): emotion recognition at the workplace, medical and safety reasons excepted; applicable since 2025-02-02; medium: Data protection impact assessment: no evidence on record |
| AI-04 Service-desk assistant | 2 | no specific obligation (proposed) | suggest | P-01 | amber | medium: Exit plan for a provider supporting a critical or important function: no tested exit plan for P-01 |
| AI-05 CV screening | 1 | high-risk (proposed) | suggest | P-03 | red | high: Independent validation within the tier's interval: no independent validation on record; medium: Performance and drift monitoring in place: no evidence on record; medium: Provider in the DORA register of information: P-03 not in the register of information; medium: Data protection impact assessment: no evidence on record |
| AI-06 Payments investigation agent | 1 | no specific obligation (proposed) | act | P-01 | red | high: tier 1 agent acts without approval on high-impact tools: freeze_card, recall_payment, email_customer; high: Human oversight defined for the decision: no evidence on record; high: Kill switch in place and tested: no kill-switch test on record; high: Tool permissions least-privilege: high-impact permission granted but unused in 90 days: email_customer; high: Exit plan for a provider supporting a critical or important function: no tested exit plan for P-01 |
| AI-07 Life underwriting score | 1 | high-risk (proposed) | act-with-approval | INTERNAL | amber | medium: Fundamental rights impact assessment: FRIA needed before 2027-12-02 |
| AI-08 Briefing assistant | 3 | no specific obligation (proposed) | suggest | P-01 | red | high: Owner and purpose recorded in the inventory: no accountable owner; low: Exit plan for a provider supporting a critical or important function: no tested exit plan for P-01 |

## Providers (DORA register view)

| Provider | Service | Systems | Tier 1 | Critical or important | In register | Exit plan tested | Data | Concentration |
|---|---|---|---|---|---|---|---|---|
| P-01 | Large language model API | AI-01, AI-02, AI-04, AI-06, AI-08 | AI-06 | yes | yes | no | EU | flag |
| P-02 | Contact-centre voice analytics | AI-03 | AI-03 | no | yes | no | EU | - |
| P-03 | Applicant tracking | AI-05 | AI-05 | no | no | no | US | - |

## Deadlines

- AI Act Article 5 prohibition, proposed for AI-03: 2025-02-02 (applies since 666 days)
- AI Act Article 50 transparency: 2026-08-02 (applies since 120 days)
- AI Act high-risk obligations (Annex III): 2027-12-02 (in 367 days)
