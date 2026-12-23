# Northwind, chapter 5 of 6: is it under control?

Northwind Group (fictional bank and insurer) runs eight AI use cases. Six tools look at the same eight, each using
what the others produced, as of 2026-11-30. Synthetic data.

- **Takes:** the same eight systems, with their owners, tools, providers and evidence.
- **Finds:** 4 of 8 systems are red, so 4 go to the committee.
- **Gives:** serious control gaps, to chapter 6 and the board page.

Try it in the browser: [Is it under control?](https://flam7791.github.io/bank-agent-control-tower/)

| Chapter | Question | Repository |
|---|---|---|
| 1 | What do the models cost, and what leaves the building? | [governed-llm-gateway](https://github.com/flam7791/governed-llm-gateway) |
| 2 | Do people use it? | [ai-adoption-tracker](https://github.com/flam7791/ai-adoption-tracker) |
| 3 | Is it worth it? | [ai-value-realisation](https://github.com/flam7791/ai-value-realisation) |
| 4 | Is it allowed? | [ai-act-readiness](https://github.com/flam7791/ai-act-readiness) |
| 5 | Is it under control? | this one |
| 6 | Do our own rules work? | [policy-controls-lifecycle](https://github.com/flam7791/policy-controls-lifecycle) |

The board reads all six on [one page](https://flam7791.github.io/governed-ai-platform/). These files are
written by [run_case.py](https://github.com/flam7791/governed-ai-platform/blob/main/northwind/run_case.py), and
its CI fails if two tools contradict each other. Do not edit them by hand.
