# Model Card: Olist Late Delivery Risk

## Model details

- **Version:** registered model version 2 course prototype; selected model: Logistic Regression.
- **Owner:** Sandra Nassif, BAN6800 capstone.
- **Problem:** estimate whether a delivered order will arrive after its checkout promise.
- **Unit:** one order; **prediction moment:** checkout; **target:** actual delivery timestamp later than estimated timestamp.
- **Intended use:** analyst prioritization for service investigation only.
- **Prohibited use:** seller sanctions, customer compensation or eligibility, changed customer treatment, delivery guarantees, or unattended operational actions.

## Data and evaluation

Olist public historical e-commerce tables (2016–2018); 96,470 eligible labeled orders. The chronological split is 70% training, 10% validation, 20% final test. Validation selects an F2 threshold of 0.244; the final test was not used for threshold selection. Predictors are checkout-time planned lead time, item/basket values, category, broad customer/seller regions, and purchase calendar fields. Identifiers, review data, and post-purchase fields are excluded. Preprocessing is fitted within cross-validation folds.

| Test metric at selected threshold | Result |
|---|---:|
| accuracy | 0.370 |
| precision | 0.071 |
| recall | 0.909 |
| f1 | 0.133 |
| roc_auc | 0.698 |
| pr_auc | 0.090 |

The confusion matrix is `[[6220, 12053], [93, 928]]`; the model flags 12,981 test orders. This high alert volume and low precision mean the model is **not approved for operational use**.

## Fairness and explainability

Protected demographic attributes are unavailable. Macroregion comparisons are operational diagnostics only (DP difference 0.359, disparate impact 0.636, equalized-odds gap 0.376), not demographic fairness findings. SHAP outputs aggregate encoded contributions into business-field concepts; they describe model behavior, not causes. Sensitivity and counterfactual perturbations are scenarios, not customer recourse.

## Limitations and monitoring

Historical data, omitted carrier/route/weather/capacity features, geography as a possible proxy, completed-order selection, and temporal drift limit validity. Before any pilot: use fresh time-based data, agree on alert capacity and recall/precision criteria, review false positives and negatives, obtain approved protected-group evidence, assess privacy and lawful use, define human accountability, and approve rollback criteria. Monitor matured-order recall/precision, alert volume, calibration, prevalence, input missingness, category/region mix, and drift.
