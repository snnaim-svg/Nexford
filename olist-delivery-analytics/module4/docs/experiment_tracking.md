# MLflow Experiment Tracking

## Latest recorded run

- **Experiment:** Olist Delivery Risk — Module 4
- **Run ID:** `d91dc4248b0a4251a01d135bbd4b899c`
- **Tracking store:** local SQLite database at `module4/mlflow.db`
- **Artifacts:** local files under `module4/mlruns/`
- **Registered model:** `OlistDeliveryRisk`, version 2, stage Staging
- **Threshold rule:** maximize validation F2 (beta 2); threshold 0.2445
- **Data split:** chronological 70% train / 10% validation / 20% test
- **Tuning:** coarse-to-fine regularization grid, three expanding time-series folds, training partition only

The run records dataset identity, features, split, threshold policy, validation and test metrics, grouped SHAP figures, fairness diagnostics, the model artifact, and figures. The latest 20% was not used to choose the model or threshold. No raw or row-level order data is logged as an artifact. Version 2 is registered in Staging for review only; this is not approval for production.

The test recall is 0.909, precision is 0.071, and 12,981 of 19,294 test orders are flagged. This alert volume has not been approved by operations. Treat the experiment as evidence for the course report, not as a live decision system.

## Open the experiment locally

From the repository root, install `module4/requirements.txt`, then run:

```powershell
mlflow ui --backend-store-uri "sqlite:///C:/path/to/repository/olist-delivery-analytics/module4/mlflow.db" --host 127.0.0.1 --port 5001
```

Open `http://127.0.0.1:5001`, select the experiment, and search the run ID above. This address is local to the computer, not a public tracking link. The SQLite database and artifacts are ignored by Git; the run ID and instructions preserve the traceable reference.
