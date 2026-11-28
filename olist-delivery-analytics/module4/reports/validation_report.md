# Olist Delivery Risk Model Validation Report

**Sandra Nassif | BAN6800 | Module 4 | November 28, 2026**

Repository: https://github.com/snnaim-svg/Nexford/tree/codex/module4-olist-explainability/olist-delivery-analytics/module4

## Executive summary

This report evaluates a purchase-time advisory classifier for late-delivery risk in the Olist Brazilian E-Commerce Public Dataset. It carries forward Module 1’s vision of making delivery performance visible and Module 2’s analyst-support scope, privacy limits, fairness review, and prohibition on automated adverse decisions. Logistic Regression was selected using coarse-to-fine, three-fold expanding time-series cross-validation on the earliest 70% of orders. A separate next 10% validation period set the decision threshold by F2 (beta=2), prioritizing recall; the latest 20% remained untouched until final testing. On that test period, recall is 0.909, precision 0.071, ROC-AUC 0.698, and PR-AUC 0.090. The recall gain comes with many false alerts, so this is not approved for an operational pilot. Results are historical associations, not causal evidence. Olist provides no protected demographics; macroregion checks are operational diagnostics only. This remains a course prototype requiring fresh data, human review, and governance approval.

## 1. Business need and target

The Module 1 vision and Module 2 project overview define the business need as making delivery performance visible so operations teams can investigate delay patterns and improve customer experience. This model supports that same process by estimating, at checkout, whether an order may later arrive after its promised date. The unit is one order; the target is 1 when actual delivery occurs after the estimated timestamp and 0 otherwise. The prediction horizon runs from checkout to the recorded delivery outcome. Training is retrospective because the label is known only after delivery, while the intended use is an early-warning signal for logistics analysts. The data cover 2016–2018 and cannot establish current carrier or marketplace performance (Olist, 2018). The course KPI is useful identification of late orders without overwhelming investigation capacity; recall is therefore emphasized, while precision and alert volume remain essential operational constraints. Module 1’s fairness commitment is continued as a requirement for subgroup review; this dataset cannot verify protected-class fairness.

## 2. Data readiness and feature set

The input is the public Olist multi-table CSV snapshot described in the Module 2 Data Dictionary. Tables were joined at order grain using order, customer, product, and seller keys. The eligible modeling population contains 96,470 delivered orders with usable purchase, actual-delivery, and promised-delivery timestamps and item-level basket data. Each row has checkout-time planned lead days, item count, basket value, freight value, translated product category, broad customer and seller regions, and purchase month, weekday, and hour. Identifiers, customer city/postal address, free text, review scores, payment details, and post-purchase information are excluded. Numeric fields are median-imputed and standardized; categoricals are most-frequent imputed and one-hot encoded with unseen values ignored. The output table is built in memory and is not committed. Only aggregate metrics and the trained model artifact are retained.

Feature choices follow a point-in-time test: a field is retained only if an operations analyst could know it when the order is placed. The promised lead time is the checkout estimate, not the realized delivery duration. Basket totals and item count describe demand/order complexity; product category gives a coarse product-mix signal; broad customer and seller macroregions describe service geography without retaining city or postal precision; calendar fields represent timing patterns. These fields are easy to explain and reproduce, but they can encode commercial and geographic proxies. They are not assumed fair simply because they are available at checkout. Module 2’s governance plan therefore requires restricted access, data minimization, a documented purpose, and a human review before decisions.

Data preparation removes duplicate order keys, validates one-to-many joins through aggregation to one order per row, parses timestamps as UTC, and limits labels to delivered orders with complete actual and promised timestamps. An order with a missing delivery event cannot be labeled as on-time; silently treating it that way would introduce label error. Restricting analysis to completed deliveries also creates outcome-observation selection: the model does not estimate risk for canceled, returned, or still-open orders. Basket value and freight are summed across line items, while the modal category and seller region summarize multi-item or multi-seller orders. These compact summaries lose composition detail and may hide a high-risk line item. The data dictionary and code make these choices explicit so a reviewer can reproduce and challenge them.

## 3. Leakage controls and validation protocol

The split follows time: the earliest 70% (n=67,529) is training, the next 10% (n=9,647) selects the operating threshold, and the latest 20% (n=19,294) is reserved for final testing. Logistic Regression’s regularization was tuned in two stages: a coarse C grid of 0.1, 1, and 10, followed by a narrower grid around the coarse winner. Each stage used three expanding-window TimeSeriesSplit folds and average precision, with all imputation, scaling, and encoding fitted inside the folds. The selected C is 0.03333333333333333. Random Forest provides a second algorithm comparison, using 120 trees, minimum leaf size 12, square-root feature sampling, and balanced subsampling. Logistic Regression was preselected as the final candidate because it is the tuned, more directly inspectable model; the test set does not choose the model or threshold.

The threshold is selected from the validation period by maximizing F2, which weights recall more than precision. This is a transparent course decision rule, not an agreed operating policy: operations must review the resulting alert volume and missed-case costs before any pilot. The majority-class classifier anchors comparison. Actual delivery time is used only to form the retrospective label; order/customer/seller identifiers, reviews, payment data, status, and all post-checkout outcomes are excluded from predictors. Thus the feature set is limited to values available at checkout: planned lead time, basket summary, category, broad macroregions, and purchase calendar. Class weighting addresses imbalance during fitting; precision-recall measures and confusion counts reveal the remaining trade-off. A chronological split better approximates later prediction than random splitting, but this historical sample does not represent current conditions.

## 4. Performance and validation evidence

The latest hold-out late rate is 5.3%. Table 1 compares the majority baseline, both algorithms, and the logistic model at both the conventional 0.50 threshold and the validation-selected threshold (0.244). The operating-point model has test recall 0.909, precision 0.071, F1 0.133, ROC-AUC 0.698, and PR-AUC 0.090. ROC-AUC describes ranking across cutoffs; PR-AUC is more informative than accuracy when late orders are uncommon. Figure 1 shows ROC ranking, Figure 2 shows precision-recall trade-offs, and Figure 3 shows the confusion counts at the selected threshold.

The validation-selected threshold detects 928 of 1021 late orders in the final test but raises 12,053 false alerts among on-time orders. Its precision (7.1%) means about 93% of flagged orders are false positives in this hold-out, and it flags roughly 12,981 orders for review. This recall-oriented choice demonstrates the business trade-off rather than proving operational readiness. At 0.50, recall falls to 0.063; the PR curve makes clear that recall cannot be increased without more false alerts. The majority baseline has high accuracy but zero recall, demonstrating why accuracy alone is unsuitable. The model is therefore not ready for pilot use. Operations must define analyst capacity, acceptable false-alert burden, and the cost of missed delays, then approve a threshold on new validation data. Exact metrics, counts, and time windows are preserved in metrics.json.

| Model | Accuracy | Precision | Recall | F1 | ROC-AUC | PR-AUC |
|---|---:|---:|---:|---:|---:|---:|
| Majority baseline | 0.947 | 0.000 | 0.000 | 0.000 | 0.500 | 0.053 |
| Logistic Regression at 0.50 | 0.912 | 0.080 | 0.063 | 0.070 | 0.698 | 0.090 |
| Logistic Regression at validation threshold | 0.370 | 0.071 | 0.909 | 0.133 | 0.698 | 0.090 |
| Random Forest at 0.50 | 0.924 | 0.067 | 0.033 | 0.045 | 0.679 | 0.086 |

Table 1. Hold-out performance; logistic regression is shown at the selected validation threshold and at 0.50; the random forest uses 0.50.

![ROC curve](figures/roc_curve.png)

Figure 1. ROC ranking of the selected logistic model on the untouched later-period test set.

![Precision-recall curve](figures/precision_recall_curve.png)

Figure 2. Precision-recall trade-off; dashed line is the test prevalence baseline.

![Confusion matrix](figures/confusion_matrix.png)

Figure 3. Test confusion counts at the validation-selected threshold 0.244.

## 5. Explainability and sensitivity

Global SHAP is calculated on a bounded sample of the later test period using LinearExplainer for the selected Logistic Regression. Encoded contributions are aggregated back into the Module 2 source-field concepts: planned promise lead time, basket value and size, freight, category, customer/seller macroregion, and purchase timing. This makes the global chart answer a business question—what information the model relies on—without presenting dozens of fragmented one-hot labels. Contributions are in log-odds space: positive values raise the model score and negative values lower it. SHAP explains the fitted model’s associations; it does not establish that changing a field will change real delivery outcomes (Lundberg & Lee, 2017). The grouped local waterfall applies the same field-level aggregation to one fixed test order. Analysts should read it alongside the field values and report limitations; a top feature is not a causal root cause or a reason to change an order.

Sensitivity analysis varies only the promised lead-time input by −3, −1, 0, +1, and +3 days for 200 held-out orders, then compares average scores. A single counterfactual search varies that same field to find a change that crosses the selected validation threshold. It is a mathematical contrast rather than customer recourse: a checkout promise is not a customer-controlled action, and model perturbation is not evidence of a causal intervention (Mothilal et al., 2020). The selected test example is positional and reproducible, not representative. Reviewers should inspect false positives and false negatives across multiple examples before considering any operational use. The notebook explains how to reproduce explanations and view regional diagnostic slices.

![SHAP global summary](figures/shap_summary.png)

Figure 4. Mean absolute SHAP contribution grouped into business fields; values are log-odds attribution.

![SHAP local waterfall](figures/shap_local.png)

Figure 5. Grouped local SHAP contributions for one hold-out order; this explains a score, not a cause.

## 6. Fairness assessment

Protected-class fairness cannot be measured because Olist does not provide protected demographic attributes. As Module 1’s charter requires, subgroup review remains a release condition. This analysis uses customer macroregions only as operational service slices. At the validation-selected threshold, regional demographic-parity difference is 0.359, disparate-impact ratio is 0.636, and equalized-odds gap is 0.376. These compare prediction rates and error rates but encode different policy assumptions; none alone proves fairness (Fairlearn, n.d.). Groups are also unequal in size, so smaller estimates are less stable. Geography may proxy for infrastructure or service coverage, making these differences a signal to investigate operations and potential proxy effects, not proof of protected-group discrimination. We do not apply mitigation without validated sensitive attributes and governance approval. Before any pilot, obtain lawful representative subgroup data, report uncertainty and minimum sample sizes, review false alerts and missed delays by group, assess mitigation trade-offs, and document an accountable release decision. The model must not drive sanctions, compensation, eligibility, access, or differential customer treatment.

## 7. Model card, risks, and monitoring

The intended use is internal analyst prioritization for human service investigation, consistent with the Module 2 scope. Prohibited uses include seller ranking or penalties, customer eligibility or compensation, changed treatment, delivery promises, or unattended operations. The Module 1 risk register is reflected in the controls here: historical labels, omitted carrier/route/weather/capacity inputs, proxy effects from geography, class imbalance, and temporal drift. High feature attribution is not root-cause evidence. These risks align with NIST’s lifecycle guidance to govern, map, measure, and manage AI risks (NIST, 2023). The final test shows a recall/alert-volume trade-off that operations have not accepted; therefore the model is not approved for a pilot. A future gate requires fresh temporal validation, an agreed alert-capacity limit, minimum precision and recall criteria, calibration, error review across approved groups, privacy review, human accountability, and rollback conditions. Monthly monitoring should track matured-order recall/precision, late prevalence, calibration, alert volume, input missingness, category/region mix, and drift. The run records actual parameters, metrics, figures, and the registered model in MLflow; its version 2 Staging label is a review state, not production approval (MLflow, n.d.). The API returns advisory probability only, with request validation (FastAPI, n.d.). A Model Card documents intended use and limitations (Mitchell et al., 2019).

## References

- Fairlearn. (n.d.). Common fairness metrics. https://fairlearn.org/main/user_guide/assessment/common_fairness_metrics.html
- FastAPI. (n.d.). Request body. https://fastapi.tiangolo.com/tutorial/body/
- MLflow. (n.d.). MLflow Tracking. https://mlflow.org/docs/latest/tracking/
- Mitchell, M., Wu, S., Zaldivar, A., Barnes, P., Vasserman, L., Hutchinson, B., Spitzer, E., Raji, I. D., & Gebru, T. (2019). Model cards for model reporting. Proceedings of the Conference on Fairness, Accountability, and Transparency, 220–229. https://doi.org/10.1145/3287560.3287596
- Mothilal, R. K., Sharma, A., & Tan, C. (2020). Explaining machine learning classifiers through diverse counterfactual explanations. Proceedings of the 2020 Conference on Fairness, Accountability, and Transparency, 607–617. https://doi.org/10.1145/3351095.3372850
- National Institute of Standards and Technology. (2023). Artificial intelligence risk management framework (AI RMF 1.0). https://doi.org/10.6028/NIST.AI.100-1
- Olist. (2018). Brazilian e-commerce public dataset [Data set]. Kaggle. https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce
- Lundberg, S. M., & Lee, S.-I. (2017). A unified approach to interpreting model predictions. Advances in Neural Information Processing Systems, 30. https://proceedings.neurips.cc/paper/2017/hash/8a20a8621978632d76c43dfd28b67767-Abstract.html