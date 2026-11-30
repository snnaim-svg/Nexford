# Module 4 Feedback Review: Performance and MLflow

**Feedback:** “The modeling is okay, but there are a few elements that need a review - model performance and management (MLflow). Kindly address these before submitting the final project.”

## Performance review

The current model is not approved for a pilot. The later-period test set contains 19,294 orders, including 1,021 late deliveries (5.3%). The validation-selected threshold of 0.2445 detects 928 late deliveries (90.9% recall), but flags 12,981 orders (67.3% of the test set). Only 928/12,981 alerts are late (7.1% precision); 12,053 on-time orders are false alerts and 93 late orders are missed.

At 0.50, the model flags only 796 orders (4.1%), yet detects 64/1,021 late deliveries (6.3% recall), misses 957, and reaches only 8.0% precision. This comparison shows threshold selection alone does not resolve weak precision: the high-recall setting overloads review; the conventional setting misses most late cases. The ROC-AUC of 0.698 indicates moderate ranking ability; PR-AUC is 0.090 against a 0.053 prevalence baseline. These numbers support investigation, not an operational claim of useful service improvement.

**Action before any pilot:** Operations must set a review-capacity limit and define the cost of a false alert versus a missed delay. On a recent time-ordered validation sample, select the threshold that maximizes recall under the capacity limit or minimizes a pre-approved cost function. Freeze it before a separate later test. Report recall, precision, false alerts per work period, missed delays, calibration, PR-AUC, and subgroup metrics with sample counts. Do not tune from the final test set. If results cannot meet the pre-agreed operational criteria, decline the pilot and reconsider data/features/model.

## MLflow review

The recorded experiment is `Olist Delivery Risk — Module 4`, run ID `d91dc4248b0a4251a01d135bbd4b899c`. It records parameters, metrics, model artifact, plots, and test/validation results. `OlistDeliveryRisk` version 2 is labeled Staging. The tracking backend is a local SQLite file (`module4/mlflow.db`) and artifacts are in local `module4/mlruns/`; neither is in GitHub. The run ID is traceable locally, but there is no shareable tracking UI, screenshot, or independent reviewer access. Staging is not approval.

MLflow’s current documentation describes a remote tracking server for shared experiments, UI/API access, and centralized access controls (MLflow, n.d.-a). It also marks fixed model stages deprecated and promotes model aliases and version tags for lifecycle references (MLflow, n.d.-b). The local stage label therefore remains a historical record; future model management should use approved aliases, not imply production status.

**Management actions:**

1. Preserve the recorded run and artifact as evidence; do not rebuild or alter the graded Module 4 records.
2. Configure a secured, shared tracking server with database-backed metadata and approved artifact storage. Restrict access by role and keep secrets outside the repository.
3. Add Git commit, locked dependencies, data-manifest hash, feature schema, time split, threshold policy, model signature, fairness results, and intended-use tags to future runs. Never log raw order rows or secrets.
4. Register candidates with explicit metadata and aliases such as `candidate` and `champion`; require human approval before a release alias changes.
5. Require fresh time-based performance checks, accepted alert capacity, fairness/privacy review, and rollback ownership before model promotion.
6. Export a sanitized MLflow screenshot or report for assessment. The existing database remains local; do not claim a public MLflow link.

**Status:** This feedback is addressed in the Final Project report with the measured threshold trade-off and concrete MLflow controls. The shared tracking server, operational capacity threshold, refreshed validation, and public evidence are still outstanding. No Module 4 submitted files were modified.

## Sources

MLflow. (n.d.-a). *MLflow Tracking Server*. https://mlflow.org/docs/latest/tracking/server/

MLflow. (n.d.-b). *Model Registry Workflows*. https://mlflow.org/docs/latest/ml/model-registry/workflow/
