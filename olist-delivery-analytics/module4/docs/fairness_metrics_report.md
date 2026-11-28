# Fairness Metrics Report

## Scope and limitation

Customer macroregion is used only as an operational service slice. Olist contains no age, gender, race, or other protected demographic attributes; these statistics do not establish protected-class fairness. Demographic parity compares predicted positive rates and equalized odds compares true-positive and false-positive rates; each represents different policy choices (Fairlearn, n.d.).

## Test-slice diagnostics at validation-selected threshold 0.244

- Regional demographic-parity difference: **0.359**.
- Regional disparate-impact ratio: **0.636**.
- Regional equalized-odds gap: **0.376**.
- Per-region counts and errors: `../reports/fairness_metrics.csv`.

## Interpretation and decision

Regional differences may reflect route distance, infrastructure, coverage, historic service patterns, proxy effects, or model errors. They warrant service investigation but cannot distinguish causes or speak for protected groups. No mitigation is applied without validated sensitive attributes and oversight approval. Before a pilot, obtain lawful representative subgroup data; report uncertainty and minimum sample sizes; review false positives and missed delays; evaluate mitigation trade-offs; and document a human-accountable release decision. This prototype must not trigger adverse decisions.
