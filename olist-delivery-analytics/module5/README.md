# Module 5 — Stakeholder Presentation and Interactive Dashboard

This addition carries the Module 1 vision (“make delivery performance visible”) and Module 2 analyst-support scope into a non-technical dashboard and stakeholder presentation. It consumes the Module 4 Logistic Regression artifact, validation metrics, grouped SHAP output, regional service diagnostics, and `/predict` handler. The previously submitted Module 1–4 materials are not edited by this module.

## Run the dashboard locally

From the `olist-delivery-analytics` project directory:

```powershell
python -m pip install -r module5/requirements.txt
streamlit run module5/app.py
```

The dashboard calls the Module 4 prediction handler in-process by default. To call a separately hosted Module 4 API instead, set `MODULE4_API_URL` to its full `/predict` URL. The dashboard loads the operating threshold from the recorded Module 4 metrics (`0.2445`); the API’s returned probability is what the interface displays.

## Streamlit Community Cloud

The app entrypoint is `module5/app.py`; its dependency file is `module5/requirements.txt`, beside the entrypoint. In Streamlit Community Cloud, create an app from repository `snnaim-svg/Nexford`, branch `codex/module4-olist-explainability`, and main file path `olist-delivery-analytics/module5/app.py`. The model artifact and metrics are loaded from the adjacent `module4/` directory in the same repository. Streamlit Community Cloud supports app entrypoints and requirements files in a subdirectory; an authenticated owner must create the live app and grant it repository access. The platform assigns the public app URL after deployment ([file organization](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/file-organization), [deployment steps](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy)).

## Presentation files

- `presentation/output/Module5_Delivery_Risk_Stakeholder_Story_v4.pptx` — 14-slide stakeholder story.
- `presentation/output/Module5_Delivery_Risk_QA_Backup_v4.pptx` — five-slide technical Q&A backup.
- `presentation/build_decks.mjs` — editable-source deck builder using the bundled Artifact Tool.

## Important interpretation limits

The test set contains 19,294 orders and a 5.3% late-delivery rate. At the validation-selected F2 threshold, the model finds 928 of 1,021 late orders (90.9% recall), while flagging 12,981 orders; precision is 7.1%. Operations have not approved this alert volume, so the dashboard explicitly says the model is not ready for a pilot. Regional metrics compare operational macroregions only: no protected demographic attributes are present, so demographic fairness cannot be concluded. Sample predictions in the dashboard are hypothetical feature combinations, not observed Olist records.

## Sources

- Olist Brazilian E-Commerce Public Dataset — https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce
- Lundberg & Lee (2017), SHAP — https://proceedings.neurips.cc/paper/2017/hash/8a20a8621978632d76c43dfd28b67767-Abstract.html
- Fairlearn, common fairness metrics — https://fairlearn.org/main/user_guide/assessment/common_fairness_metrics.html
- NIST AI Risk Management Framework 1.0 — https://doi.org/10.6028/NIST.AI.100-1
