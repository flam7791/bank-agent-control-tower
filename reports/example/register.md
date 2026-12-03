# AI system register and control status, as of 2026-11-30

SAMPLE DATA: Brightwater Bank (fictional).

PROPOSALS for the AI risk committee and counsel; not a compliance opinion. Regulation sources checked on 2026-12-03.

**Systems:** 12 (3 agents). Tiers: tier 1: 7, tier 2: 3, tier 3: 2. Status: 5 red, 3 amber, 4 green. Findings: 11 high, 7 medium, 1 low.

## Decisions for the committee

- **AI-03 Customer service assistant** (tier 1; high findings: AUTONOMY, C08): approve a remediation plan with dates; restrict autonomy or scope until fixed; pause the system.
- **AI-04 Payments investigation agent** (tier 1; high findings: AUTONOMY, C02, C04, C05, C06, C08): approve a remediation plan with dates; restrict autonomy or scope until fixed; pause the system.
- **AI-05 AML transaction monitoring** (tier 1; high findings: C02): approve a remediation plan with dates; restrict autonomy or scope until fixed; pause the system.
- **AI-09 CV screening** (tier 1; high findings: C02): approve a remediation plan with dates; restrict autonomy or scope until fixed; pause the system.
- **AI-12 Marketing copy generator** (tier 3; high findings: C01): assign an owner and register the system; stop its use until registered.

## Register

| System | Tier | AI Act (proposed) | Autonomy | Provider | Status | Findings |
|---|---|---|---|---|---|---|
| AI-01 Retail credit scoring | 1 | high-risk (proposed) | act-with-approval | INTERNAL | amber | medium: Fundamental rights impact assessment: FRIA needed before 2027-12-02 |
| AI-02 Mortgage document extraction | 2 | no specific obligation (proposed) | suggest | P-02 | amber | medium: Exit plan for a provider supporting a critical or important function: no tested exit plan for P-02 |
| AI-03 Customer service assistant | 1 | transparency (proposed) | act | P-02 | red | high: tier 1 agent acts without approval on high-impact tools: open_complaint_case; high: Exit plan for a provider supporting a critical or important function: no tested exit plan for P-02 |
| AI-04 Payments investigation agent | 1 | no specific obligation (proposed) | act | P-02 | red | high: tier 1 agent acts without approval on high-impact tools: freeze_card, recall_payment, email_customer; high: Independent validation within the tier's interval: no independent validation on record; high: Human oversight defined for the decision: no evidence on record; high: Kill switch in place and tested: last tested 211 days ago (limit 90); high: Tool permissions least-privilege: high-impact permission granted but unused in 90 days: email_customer; high: Exit plan for a provider supporting a critical or important function: no tested exit plan for P-02 |
| AI-05 AML transaction monitoring | 1 | no specific obligation (proposed) | suggest | P-03 | red | high: Independent validation within the tier's interval: last validation 579 days ago (tier 1 limit 365) |
| AI-06 Card fraud detection | 1 | no specific obligation (proposed) | act | INTERNAL | green | - |
| AI-07 Developer coding assistant | 3 | no specific obligation (proposed) | suggest | P-04 | green | - |
| AI-08 Relationship manager meeting notes | 2 | no specific obligation (proposed) | suggest | P-01 | amber | medium: Independent validation within the tier's interval: no independent validation on record; medium: Performance and drift monitoring in place: no evidence on record |
| AI-09 CV screening | 1 | high-risk (proposed) | suggest | P-05 | red | high: Independent validation within the tier's interval: no independent validation on record; medium: Performance and drift monitoring in place: no evidence on record; medium: Provider in the DORA register of information: P-05 not in the register of information; medium: Data protection impact assessment: no evidence on record |
| AI-10 Liquidity forecasting | 1 | no specific obligation (proposed) | suggest | INTERNAL | green | - |
| AI-11 Complaints drafting agent | 2 | no specific obligation (proposed) | suggest | P-01 | green | - |
| AI-12 Marketing copy generator | 3 | no specific obligation (proposed) | suggest | P-06 | red | high: Owner and purpose recorded in the inventory: no accountable owner; low: Provider in the DORA register of information: P-06 not in the register of information |

## Providers (DORA register view)

| Provider | Service | Systems | Tier 1 | Critical or important | In register | Exit plan tested | Data | Concentration |
|---|---|---|---|---|---|---|---|---|
| P-01 | Cloud AI platform and hosted models | AI-08, AI-11 | - | yes | yes | 2026-06-15 | EU | - |
| P-02 | Large language model API | AI-02, AI-03, AI-04 | AI-03, AI-04 | yes | yes | no | US | flag |
| P-03 | Transaction monitoring software | AI-05 | AI-05 | yes | yes | 2025-03-01 | EU | - |
| P-04 | Coding assistant | AI-07 | - | no | yes | no | EU | - |
| P-05 | Applicant tracking with CV ranking | AI-09 | AI-09 | no | no | no | EU | - |
| P-06 | Marketing copy generation | AI-12 | - | no | no | no | unknown | - |

## Deadlines

- AI Act Article 50 transparency: 2026-08-02 (applies since 120 days)
- AI Act high-risk obligations (Annex III): 2027-12-02 (in 367 days)
