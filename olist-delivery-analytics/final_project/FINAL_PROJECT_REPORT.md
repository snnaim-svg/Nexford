# Olist Delivery Risk Analytics: Final Project Report

**Sandra Nassif | BAN6800 | Nexford University | November 30, 2026**

**Executive summary.** This capstone assesses whether historical delivery signals can help logistics teams investigate potential delays. It connects the five course modules: vision, project plan, privacy-aware pipeline, time-split model with XAI/fairness checks, and stakeholder dashboard. The evidence supports evaluation, not deployment. On a 19,294-order test set, the selected threshold found 928 of 1,021 late orders (90.9% recall) but flagged 12,053 on-time orders; only 7.1% of alerts were late. Operations has not approved that volume. Demographic fairness is unverified because protected attributes are absent. The dashboard is live, but the API and monitoring feed are not publicly deployed.

## 1. Business process, problem, and ethical vision

The process is e-commerce delivery-service monitoring. Late orders can require investigation across promised dates, product mix, geography, and order complexity. This historical dataset cannot establish current performance for a particular marketplace or carrier. Module 1 therefore bounds the problem: make past delivery performance visible for investigation, not automated dispatch, seller rating, compensation, or eligibility.

Module 1’s “Make delivery performance visible” vision supports service improvement while retaining human judgment. The charter requires minimization, explainability, fairness review, accountability, and no automated adverse action. Measures include late-order recall, alert precision and volume, regional diagnostics, and traceability. High recall alone is insufficient; operations must accept alert workload and missed-case rates before a pilot.

**Ethical AI Charter.** Use analytics only to investigate and improve delivery service. Protect privacy by using the minimum fields needed and reporting aggregated results. Explain model outputs and limitations in plain language. Review group-level errors and representation before release. Keep a named human accountable for every operational decision. Do not use scores for seller sanctions, customer eligibility, compensation, differential treatment, or unattended action. Pause the system if data, fairness, privacy, or performance controls fail. This charter operationalizes the NIST AI Risk Management Framework’s lifecycle approach to govern, map, measure, and manage risks (NIST, 2023).

## 2. Project overview, stakeholders, and evidence status

The project follows the Module 2 overview: prepare order-level inputs, produce an explainable risk signal, and give operations stakeholders a cautious interface for reviewing historical patterns. The real source is Olist’s public Brazilian E-Commerce dataset, a multi-table historical snapshot covering approximately 2016–2018; it is not synthetic data (Olist, 2018). The modeling population contains 96,470 delivered orders with usable purchase, promised-delivery, and actual-delivery timestamps. Raw source CSVs are not committed to the repository. The data dictionary, source manifest, governance plan, ethical risk register, and KPI definitions document the selection and use.

Stakeholders are the operations sponsor (workload and service goals), business analyst (scope and traceability), analytics/data engineering (data and model evidence), seller support/customer service (operational challenge), and privacy/ethics reviewers (data use and release review). The instructor/reviewer is the documented oversight body for this course prototype. Live use would require named privacy, model, and independent review owners.

The repository’s current branch and module artifacts are at [GitHub: Nexford / olist-delivery-analytics](https://github.com/snnaim-svg/Nexford/tree/codex/module4-olist-explainability/olist-delivery-analytics). It contains code and documentation from Modules 2–5, including Prefect orchestration, Great Expectations validation, unit tests, Module 4 modeling and explanation artifacts, and Module 5 app and slide deck. The Module 2 board image is a sprint-planning snapshot: all listed tickets show “Ready,” and the project documentation says the live GitHub Projects board was not configured. It is not evidence of sprint completion. Likewise, Module 4 MLflow records identify a local run and model version, but the database and artifacts are not published. The live dashboard URL is [Make delivery risk visible](https://olist-delivery-risk-sandra.streamlit.app/); the currently deployed revision and its display text must be checked by its owner because a prior report noted stale dashboard wording.

Milestones cover vision/scope, data and architecture planning, pipeline construction, model/XAI/fairness assessment, and stakeholder communication. The board proposed five one-week sprints but does not verify completion. The image below is planning evidence only: all tickets are marked Ready, not complete. This package adds a local advisory API and review console, Docker Compose, and GitHub Actions CI. Local addresses are `http://localhost:8000` and `http://localhost:8502`; neither is public. Cloud deployment still needs authorized hosting and configuration.

![Module 2 sprint planning snapshot](../reports/project_board.png)

*Figure 1. The repository board image records proposed sprints and Ready tickets; it is not a completed-sprint screenshot.*

## 3. Data pipeline, quality, and governance

The source is a one-time snapshot of multi-table CSVs; it has no continuing refresh frequency. The pipeline implements Module 3’s flow: Olist CSV tables → ingestion → cleaning and joins → order-level transformation → quality and bias checks → aggregate reporting/modeling table. Prefect orchestrates the tasks in `orchestration/flow.py`; preparation and validation logic is organized under `src/`. The flow deduplicates order keys, parses timestamps, aggregates line items to the order grain, excludes undelivered or unlabelable orders, derives delivery-lateness labels and checkout-time predictors, and checks schema, unique grain, bounds, and minimum cell sizes. The documented run reported three Great Expectations checks passing, including non-empty data, bounded late rates, and minimum group size. The aggregate feed preserves reconciliation while pooling cells below 100 orders.

These results describe the snapshot, not current operations. Of 99,441 source orders, 96,470 delivered orders were eligible. The aggregate table has 201 rows: 200 detailed cells (39,223 records; 40.7%) and one pooled residual (57,247; 59.3%). Late rate was 8.11%; delivery averaged 11.18 days before estimate. Numeric review share was 12.77%, coverage 99.33%, and regional coverage ranged 99.05–99.51% (0.46-point gap). These are review-score coverage diagnostics, not protected-group outcomes.

Use is limited to course analysis and reviewers. Published outputs exclude direct IDs, city/postal detail, review text, payments, and precise location; only broad regions and aggregates remain. Raw files stay local and should be deleted when no longer needed. Metadata logs record run, actor, action, file hash, row count, and status, not cell values or secrets. Aggregation does not eliminate re-identification risk. Live use needs an approved purpose, access controls, retention schedule, security review, and jurisdiction-specific privacy process.

**Technical stack by phase.** Source and storage: public Olist CSV snapshot, local-only raw files. Orchestration and preparation: Python, pandas, Prefect. Quality: Great Expectations and pytest. Modeling and experiment records: scikit-learn, SHAP, Fairlearn, and local MLflow. User-facing outputs: Streamlit, Plotly figures, FastAPI. Packaging and collaboration: Docker Compose, Git, and GitHub Actions. This stack follows the Modules 1–3 proposal; the CI workflow builds an image and runs the existing tests, but does not deploy to a cloud host.

**Data flow.** `Olist CSV snapshot → Prefect ingestion → clean order-grain features → Great Expectations and representation checks → aggregate performance feed + model input → report/dashboard`. In the model path, the outcome timestamp is used only to label historical lateness and is excluded from predictors. A future live service would need fresh operational event data and a separate governed feature store; the historical snapshot is not a production feed.

## 4. Model development and performance

The task is binary classification at checkout: estimate whether an order will arrive after its promise. Logistic Regression is the tuned candidate; Random Forest is the comparator and majority class the baseline. The unit is one delivered order. Training is retrospective because the label becomes known only after delivery.

The chronological split used 67,529 training, 9,647 validation, and 19,294 test orders. Three expanding-window folds supported coarse-to-fine regularization tuning with preprocessing inside each fold. The latest period was held out. Validation F2 selected threshold 0.2445 to prioritize recall; this reproducible rule is not an approved operating policy.

At the selected threshold, test recall was 90.9%, precision 7.1%, F1 0.133, accuracy 37.0%, ROC-AUC 0.698, and PR-AUC 0.090 versus a 5.3% late-order prevalence. PR-AUC exceeds the 0.053 prevalence baseline but remains low in absolute terms. The confusion matrix contains 6,220 true on-time classifications, 12,053 false alerts, 93 missed late deliveries, and 928 detected late deliveries. It flags 12,981 of 19,294 orders (67.3%). At the conventional 0.50 threshold, it flags 796 orders (4.1%), but detects only 64 of 1,021 late orders (6.3% recall; 8.0% precision) and misses 957. Neither threshold is operationally acceptable on current evidence: lowering it gains recall but floods review; raising it sharply increases missed delays while precision remains low. Accuracy alone hides this trade-off.

**Performance decision.** Keep the model at “no pilot.” Operations must set weekly review capacity and the relative cost of false alerts and missed delays. On a new time-ordered validation period, choose a threshold that maximizes recall under the alert cap (or minimizes an approved cost), then freeze it before final testing. Report precision, recall, alert volume, misses, calibration, PR-AUC, and subgroup counts. No new model was trained for this review.

The figures show hold-out threshold costs, ranking performance, and model score drivers. Read them with the sample, threshold, and limitations.

![Confusion matrix at the validation-selected threshold](../module4/reports/figures/confusion_matrix.png)

*Figure 2. Hold-out confusion counts at threshold 0.244; 12,053 on-time orders were flagged, while 93 late orders were missed.*

![ROC curve](../module4/reports/figures/roc_curve.png)

*Figure 3. ROC curve on the later-period hold-out; ROC-AUC is 0.698.*

The local MLflow run `d91dc4248b0a4251a01d135bbd4b899c` records parameters, metrics, model, and figures; `OlistDeliveryRisk` version 2 is labeled Staging. Its SQLite database and artifacts are local, so GitHub reviewers cannot open it. MLflow documents remote tracking for shared UI/API access (MLflow, n.d.-a); its current documentation deprecates fixed stages in favor of aliases and version tags (MLflow, n.d.-b). “Staging” is a historical course label, not production approval.

**MLflow corrective action.** Preserve the run and artifact as course evidence. Future runs should use a secured shared server and approved artifact store (MLflow, n.d.-a), logging Git SHA, locked environment, data-manifest hash, feature schema, time split, threshold policy, metrics, fairness results, and model signature—but no raw rows or secrets. Register candidates with owner, intended use, and review metadata; use aliases/tags rather than fixed stages (MLflow, n.d.-b). Promotion requires an accepted workload threshold, fresh temporal test, fairness/privacy review, reproducibility, human approval, and rollback owner. Shared tracking and public evidence are not yet configured.

## 5. Explainability, fairness, and model limitations

Global SHAP analysis groups encoded variables into business concepts. Purchase month, planned lead time, and customer macroregion were among the leading contributors. SHAP values explain how features contribute to the fitted model’s score; they do not prove what causes late deliveries (Lundberg & Lee, 2017). A local SHAP example supports inspection of one order. The sensitivity analysis varies planned lead time and compares scores; the counterfactual search found no threshold-crossing change in the tested range. Such perturbations are mathematical scenarios, not causal interventions or customer recourse (Mothilal et al., 2020). The repository includes the SHAP summary and local explanation figures; these should be described in business language and always paired with the warning that a high contribution is not a root cause.

Olist does not provide protected demographic attributes. The project therefore cannot substantiate demographic parity, equalized odds, or disparate impact by race, gender, or age. It reports regional operational diagnostics only: demographic-parity difference 0.359, disparate-impact ratio 0.636, and equalized-odds gap 0.376. These metrics quantify different group-rate or error-rate gaps but do not by themselves determine fairness (Fairlearn, n.d.). Geography can proxy for unequal infrastructure or service availability. The correct interpretation is a signal requiring investigation, not proof of demographic discrimination. No bias mitigation was applied because representative protected-class data and a review-approved intervention were unavailable. Before any pilot, an authorized reviewer must assess data availability and lawful use, uncertainty and group sample sizes, operational causes, mitigation trade-offs, and the impact of false alerts and missed delays.

**Explanation store and audit.** The reproducible global and local SHAP figures, grouped feature importance, sensitivity results, and fairness metrics are stored as versioned course artifacts under `module4/reports/`; model/run metadata are described in `module4/docs/experiment_tracking.md`. The pipeline’s privacy audit is metadata-only. No per-request explanation store is operating because the API is not deployed. Before a pilot, the service should retain only approved, pseudonymous decision records: model version, input schema version, score/threshold, explanation summary, timestamp, human action, and review outcome, under role-based access and a documented retention period. Raw feature values should not be copied into logs without a separate privacy review.

The Module 4 Model Card records intended/prohibited uses, evaluation, and limitations using the model-reporting format proposed by Mitchell et al. (2019). It restricts use to analyst prioritization and prohibits seller penalties, customer eligibility or compensation decisions, changed treatment, delivery guarantees, and unattended action. Further limitations include historical 2016–2018 observations, omission of route, carrier, weather, and current capacity signals, selection of completed orders only, class imbalance, and temporal drift. Macroregions are coarse but can still act as proxies. Explanations do not turn a weak or outdated prediction into a trustworthy decision. The model should be withdrawn if users treat scores as findings of fault or if data and monitoring controls fail.

![Global SHAP summary](../module4/reports/figures/shap_summary.png)

*Figure 4. Grouped SHAP feature contributions. Top-ranked inputs describe associations in the fitted model, not causal levers.*

## 6. Stakeholder dashboard and communication

Module 5 translates the model into a stakeholder-facing dashboard at [https://olist-delivery-risk-sandra.streamlit.app/](https://olist-delivery-risk-sandra.streamlit.app/). It presents model results, lets a reviewer explore an order, and provides a fairness and responsible-use view. The dashboard is an educational interface for historical analysis, not an operational monitoring system. It communicates the core decision: high sensitivity can be achieved only with a large alert burden in this test period. Its responsible-use language should tell users to investigate, not act automatically. Since a previous review saw stale text about operational review volume, the app owner must verify the currently deployed build and update/redeploy as needed before submission. The code repository is the authoritative source for the intended wording; deployment can lag code.

The visuals answer what the threshold flags/misses, how well scores rank cases, and what information the model uses. The fairness tab should state that only regional operational diagnostics are available. The Module 5 presentation in `module5/presentation/output/` includes Q&A backup slides. No separate explainability-dashboard URL exists; SHAP outputs are in repository figures and the app.

## 7. Implementation, monitoring, and incident response

Before a pilot, operations must set alert capacity and error costs. The model owner must validate on recent data, confirm the API threshold, repeat quality and subgroup checks, and obtain privacy, ethics, security, and operations sign-off. Do not reuse this threshold without approval.

Monitor matured-order recall/precision, late prevalence, calibration, alert volume, misses, missingness, feature distributions, regional/category mix, and fairness diagnostics. Review volume and data health weekly; review performance monthly after labels mature. Where lawful representative group data exist, compare error and alert rates, record uncertainty, and suppress small cells. Otherwise demographic fairness is “not measured,” not “passed.” Drift triggers include material score/input shifts, prevalence changes, subgroup gaps, or missingness; intervention limits must be agreed before use.

For group harm, privacy leakage, score-based penalties, alert surges, or pipeline errors, disable scoring, preserve audit logs, notify ethics/privacy and operations owners, investigate impact, correct the cause, and document approval before restart. If harm cannot be bounded or criteria fail, retire the API/dashboard scoring, revoke credentials, retain only required audit records, delete operational data under policy, and notify affected parties where required (NIST, 2023).

The package includes a GitHub Actions workflow for dependency installation, existing unit tests, and image builds. On a successful push to `main`, it also publishes a container image to GitHub Container Registry. Docker Compose runs the local advisory API and monitoring review console. That console is a static prototype using historical metrics, not a live monitoring feed. Container publication is not service deployment; a public API/monitor still needs an approved host, environment protection, and deployment workflow. Those public URLs cannot be supplied until configured. The current CI workflow does not yet retrain or promote models; model release remains a separate, human-approved gate.

## 8. Ethical AI framework and compliance position

The project’s framework combines purpose limitation, data minimization, transparency, group-impact assessment, human accountability, controlled access, documentation, incident response, and retirement. The Algorithmic Impact Assessment identifies a moderate-to-high potential for operational overreliance: the 67.3% alert rate could overwhelm teams, a regional proxy can shape outcomes, and false alerts could prompt inappropriate blame. Current mitigations are human-review-only presentation, no adverse use, broad geography, aggregation, explicit limitation statements, and no pilot approval. Residual risks remain substantial because model evidence is historical and demographic fairness is unverified.

The regulatory checklist is a scoping review, not a legal-compliance certification. GDPR applicability depends on the processing context and territorial conditions, including establishment or offering/monitoring involving people in the EU (European Parliament & Council, 2016, art. 3). CCPA/CPRA applicability depends on covered-business criteria and thresholds, which change over time (California Privacy Protection Agency, 2025). HIPAA applies to covered entities and business associates in the health-information context, not to this ordinary e-commerce prototype merely because a checklist names it (U.S. Department of Health and Human Services, n.d.). Given the Brazilian dataset context, LGPD should also be assessed if personal-data processing falls within its territorial scope (Brazil, 2018, art. 3). The course work does not establish that any law applies or that the project is compliant; counsel or a qualified privacy officer must make that determination before live data use.

**Public trust statement.** This prototype uses historical, public, aggregated analysis to explore delivery service patterns. It is not a verdict about a customer, seller, or carrier. No person should receive different treatment because of this score. Its regional differences are not demographic fairness results, and the available dataset does not prove that the model improves delivery outcomes. We will disclose limitations, keep humans accountable, and pause use if safeguards or agreed performance conditions fail.

## References

Brazil. (2018). *Law No. 13,709 of August 14, 2018: Lei Geral de Proteção de Dados Pessoais (LGPD)*, art. 3. [https://www.gov.br/mj/pt-br/assuntos/sua-protecao/sedigi/Lei13709.pdf](https://www.gov.br/mj/pt-br/assuntos/sua-protecao/sedigi/Lei13709.pdf)

California Privacy Protection Agency. (2025). *Monetary thresholds in the CCPA*. [https://privacy.ca.gov/laws-and-regulations/monetary-thresholds-in-the-ccpa/](https://privacy.ca.gov/laws-and-regulations/monetary-thresholds-in-the-ccpa/)

European Parliament and Council of the European Union. (2016). *Regulation (EU) 2016/679 (General Data Protection Regulation)*, art. 3. [https://eur-lex.europa.eu/eli/reg/2016/679/oj/](https://eur-lex.europa.eu/eli/reg/2016/679/oj/)

Fairlearn. (n.d.). *Common fairness metrics*. [https://fairlearn.org/main/user_guide/assessment/common_fairness_metrics.html](https://fairlearn.org/main/user_guide/assessment/common_fairness_metrics.html)

Lundberg, S. M., & Lee, S.-I. (2017). A unified approach to interpreting model predictions. *Advances in Neural Information Processing Systems, 30*. [https://proceedings.neurips.cc/paper/2017/hash/8a20a8621978632d76c43dfd28b67767-Abstract.html](https://proceedings.neurips.cc/paper/2017/hash/8a20a8621978632d76c43dfd28b67767-Abstract.html)

Mitchell, M., Wu, S., Zaldivar, A., Barnes, P., Vasserman, L., Hutchinson, B., Spitzer, E., Raji, I. D., & Gebru, T. (2019). Model cards for model reporting. *Proceedings of the Conference on Fairness, Accountability, and Transparency*, 220–229. [https://doi.org/10.1145/3287560.3287596](https://doi.org/10.1145/3287560.3287596)

Mothilal, R. K., Sharma, A., & Tan, C. (2020). Explaining machine learning classifiers through diverse counterfactual explanations. *Proceedings of the 2020 Conference on Fairness, Accountability, and Transparency*, 607–617. [https://doi.org/10.1145/3351095.3372850](https://doi.org/10.1145/3351095.3372850)

MLflow. (n.d.-a). *MLflow Tracking Server*. [https://mlflow.org/docs/latest/tracking/server/](https://mlflow.org/docs/latest/tracking/server/)

MLflow. (n.d.-b). *Model Registry Workflows*. [https://mlflow.org/docs/latest/ml/model-registry/workflow/](https://mlflow.org/docs/latest/ml/model-registry/workflow/)

National Institute of Standards and Technology. (2023). *Artificial intelligence risk management framework (AI RMF 1.0)* (NIST AI 100-1). [https://doi.org/10.6028/NIST.AI.100-1](https://doi.org/10.6028/NIST.AI.100-1)

Olist. (2018). *Brazilian e-commerce public dataset* [Data set]. Kaggle. [https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)

U.S. Department of Health and Human Services. (n.d.). *Covered entities and business associates*. [https://www.hhs.gov/hipaa/for-professionals/covered-entities/index.html](https://www.hhs.gov/hipaa/for-professionals/covered-entities/index.html)

## Submission links and evidence checklist

- **Repository:** https://github.com/snnaim-svg/Nexford/tree/codex/module4-olist-explainability/olist-delivery-analytics
- **Live stakeholder dashboard:** https://olist-delivery-risk-sandra.streamlit.app/
- **Local API (not publicly hosted):** http://localhost:8000
- **Local monitoring review console (historical prototype, not live monitoring):** http://localhost:8502
- **Public API URL:** Not available; deploy and verify before claiming a public endpoint.
- **Public monitoring URL:** Not available; deploy and connect a real event feed before claiming monitoring.
- **Project board screenshot:** repository image is sprint planning with Ready statuses; completion screenshot is not available.
- **MLflow screenshot/public tracking link:** not available; run metadata are local.
- **AI Disclosure Form:** [Module 4 AI Disclosure Form](https://github.com/snnaim-svg/Nexford/blob/codex/module4-olist-explainability/olist-delivery-analytics/module4/docs/ai_disclosure_form.docx).
- **Final Project code additions:** `final_project/`, `.github/workflows/final-project-ci.yml`, and root `docker-compose.final.yml`.
- **Module 4 feedback review:** [Performance and MLflow corrective-action note](https://github.com/snnaim-svg/Nexford/blob/codex/final-project-integration/olist-delivery-analytics/final_project/MODULE4_FEEDBACK_REVIEW.md).
