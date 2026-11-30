# High-Level Analytics Practices (Group 3)

Assignment parts A–E are the **minimum**. Every module also applies the practices below — the same bar used in serious descriptive analytics work.

## Always do

1. **Stakeholder framing** — State who decides, what decision the analysis informs, and what would change if a finding is true.
2. **Unit of analysis clarity** — Record vs person vs subject; never mix without labelling.
3. **Metric dictionary** — One definition for each KPI, reused in Python, SQL, Power BI, Streamlit.
4. **Reproducibility** — Fixed paths, documented cleaning rules, package versions, seed where randomness appears.
5. **Profile before model/story** — Shape, skew, outliers, rare categories, zero-inflated outcomes, small cells.
6. **Show n with every comparison** — No percentage or mean without sample size; suppress or flag tiny cells.
7. **Effect size + uncertainty** — Not only “higher/lower”; report difference in means, shares, and CIs / spreads where useful.
8. **Sensitivity checks** — Re-run key totals excluding special cases (e.g. `G3 == 0`) and state if the story changes.
9. **Association ≠ causation** — Especially for support flags, paid classes, and lifestyle fields.
10. **Decision-oriented insights** — Prioritise findings by actionability × evidence strength × ethical risk.
11. **Cross-tool reconciliation** — Same filters → same row counts and KPI totals across notebook, SQL, Power BI, Streamlit.
12. **Privacy & fairness** — Aggregate reporting; avoid stigmatising language; watch disparate impact narratives.

## Module expectations

| Module | Extra high-level work |
|--------|------------------------|
| A | Decision questions, risk register, metric defs |
| B | Profiling, outliers, effect sizes, sensitivity, insight ranking |
| C | Integrity constraints, reconciliation queries, documented grain |
| D | KPI glossary on-canvas, drill paths, filter impact notes |
| E | Guardrails on filters, download of *filtered* truth, limitation panel |

## Insight quality bar

A finding is “done” only if it has: **question → evidence (table/figure) → magnitude → caveat → recommended next discussion**.
