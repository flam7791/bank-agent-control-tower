# Design decisions

| # | Decision | Alternatives considered | Why |
|---|---|---|---|
| D1 | Every classification is a proposal; no output says "compliant" (a test enforces it) | A compliance score | Counsel classifies and the committee decides; a tool that certifies invites reliance it cannot carry |
| D2 | Tier by materiality of use, raised one tier when an agent acts without approval | Tier by model type | A simple model that declines credit matters more than a complex one that drafts emails; autonomy multiplies impact |
| D3 | Agent controls as data: each tool's permission and its use in 90 days | Free-text descriptions | Least privilege and approval rules can then be checked mechanically on every run |
| D4 | Provider concentration is a finding of its own | Track providers only in procurement | Three systems on one provider without a tested exit plan is a single operational-resilience event |
| D5 | Regulation dates and sources in one file with the date they were checked | Dates in code | The EU high-risk date and the US model-risk guidance both changed in 2026; one file is easy for counsel to review |
| D6 | Severity is high only for tier 1 failures of validation, oversight, kill switch, permissions, exit plan or transparency, and for a missing owner | Every gap high | A committee that sees thirty high findings stops reading; FRIA is "due", not overdue, until the regime applies |
| D7 | The paper agent gives options exactly as listed and recommends none | Let the model recommend | The committee owns the decision and the record must show it took it |
| D8 | No dependencies, no model calls in the pipeline | A GRC platform | Runs anywhere, reproducible in CI; the model only drafts the paper |
