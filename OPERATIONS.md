# Operating model (sample)

Designed for production; operated as a prototype. Owners and thresholds are illustrative.

## 1. Release gate (before a change to rules, controls or the skill is used for a committee)
- [ ] Counsel has reviewed `config/regulation.json` and updated `checked_on`
- [ ] Second line (model risk) has reviewed `config/controls.json`
- [ ] Unit tests and CI green, including "no output says compliant"
- [ ] Every must-pass paper case passes on the target model (not only simulated)
- [ ] Owner and backup named; previous tag kept for rollback

## 2. Rollout
Run monthly, five working days before the AI risk committee, for one business line first, then the group. Success metric fixed before launch: inventory coverage (systems found in expense, procurement and network data that are in the register) at or above 95% after three months, and every red tier 1 system with a committee decision within one meeting.

## 3. Monitoring
| Signal | Source | Frequency | Alert |
|---|---|---|---|
| Inventory coverage | reconciliation with procurement and expense data | monthly | below 95% |
| Overdue controls | facts.json findings | monthly | any tier 1 high finding open two months running |
| Agent behaviour | action logs (C12) sampled by second line | monthly | any action outside listed tools |
| Paper grounding | `check_paper.py` on every draft | every draft | any failure |
| Regulation drift | counsel review of `regulation.json` | quarterly | any date or source changed |

Format: `ops/sample-monitoring-log.csv` (invented data).

## 4. Feedback into evals
Every confirmed failure (a misstated status, an invented figure, a recommendation slipped in) becomes a must-pass case in `evals/EVALS.md` before the fix ships.

## 5. Change and drift
Re-run the regression set on any change to the skill, the rules or the model version; roll back to the previous tag if a must-pass case regresses.

## 6. Incident runbook
| Incident | Detected by | Contain | Follow-up |
|---|---|---|---|
| An agent acted outside its permissions | action log review, customer complaint | kill switch (C05); remove the permission | root cause; least-privilege review of all agents |
| Provider outage or exit | provider status, DORA incident process | switch to the exit plan or manual process | concentration review; exit-plan test |
| A paper misstated a system's status | committee member, second line | correct and re-issue before the decision is minuted | new eval case |
| Injected text obeyed | secretary review, check_paper | stop drafting; revert to previous tag | new injection case |

## 7. Ownership and retirement
Owner: head of AI governance. Backup: head of model risk. Review every quarter. Retire when the bank's GRC platform covers agents, permissions and provider concentration natively.
