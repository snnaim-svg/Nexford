# Final Project Package

This package adds the BAN6800 final report and local service scaffolding while leaving the earlier module files in place.

## Deliverables

- `Olist_Delivery_Risk_Final_Project_Report.docx`: 2,500–3,000 word report with embedded performance and SHAP visuals.
- `FINAL_PROJECT_REPORT.md`: editable report source, with in-body citations and NXU/APA-style references.
- `MODULE4_FEEDBACK_REVIEW.md`: performance trade-off analysis and MLflow management corrective actions.
- `api.py`: local FastAPI advisory service using Module 4's saved model and validation-selected threshold. That threshold has not been approved for operations.
- `monitoring_app.py`: historical metric review console. It is not a live monitor and has no event feed.
- `Dockerfile` and root `docker-compose.final.yml`: local two-service launch.
- `.github/workflows/final-project-ci.yml`: CI runs existing repository tests and builds the service image; on successful pushes to `main`, it publishes the image to GitHub Container Registry. It does not deploy a running API or monitor.

## Run locally

From the repository's `olist-delivery-analytics` directory:

```bash
docker compose -f docker-compose.final.yml up --build
```

The API is available at `http://localhost:8000` and its interactive schema at `http://localhost:8000/docs`. The review console is at `http://localhost:8502`. These addresses are local to the computer running Docker. A public API URL and true monitoring URL do not exist until hosting is configured and connected to live, governed event data.

Raw data, generated tables, local MLflow records, and audit logs are excluded from the Docker build context. Do not add source data or secrets to the image.

## Evidence still needed for a complete submission

- Screenshot showing completed sprint statuses from a configured GitHub Projects board; current repository image is planning-only.
- MLflow run and registry screenshot/export; current run database is local.
- Public API and monitoring deployment URLs, if the instructor requires public services.
- Owner confirmation that the deployed Streamlit app reflects the current repository revision.
