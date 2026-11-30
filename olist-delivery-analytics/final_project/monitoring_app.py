"""Static monitoring review console; no live scoring or event feed is connected."""
import json
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
METRICS = ROOT / "module4" / "reports" / "metrics.json"

st.set_page_config(page_title="Delivery Model Review Console", layout="wide")
st.title("Delivery model review console")
st.warning("Historical baseline only. No live event feed or post-deployment monitoring is connected.")

if not METRICS.exists():
    st.error("Module 4 metrics.json was not found.")
else:
    data = json.loads(METRICS.read_text(encoding="utf-8"))
    model_metrics = data.get("models", {}).get("Logistic Regression at validation threshold", {})
    st.caption("Use this page to review course hold-out results; it is not a production monitor.")
    cols = st.columns(4)
    confusion = data.get("confusion_matrix", [[0, 0], [0, 0]])
    flagged = confusion[0][1] + confusion[1][1]
    for col, label, value in zip(cols, ["Recall", "Precision", "ROC-AUC", "Flagged orders"],
                                 [model_metrics.get("recall"), model_metrics.get("precision"),
                                  model_metrics.get("roc_auc"), flagged]):
        col.metric(label, f"{value:.3f}" if isinstance(value, float) else str(value))
    st.subheader("Operational release gates")
    st.dataframe(pd.DataFrame([
        {"Gate": "Operations alert capacity", "Status": "Not approved"},
        {"Gate": "Protected-group fairness", "Status": "Not measurable from this dataset"},
        {"Gate": "Fresh temporal validation", "Status": "Required before any pilot"},
        {"Gate": "Live drift and incident monitoring", "Status": "Not connected"},
        {"Gate": "Public API / monitor deployment", "Status": "Not deployed"},
    ]), hide_index=True, use_container_width=True)
    st.subheader("Required live signals before deployment")
    st.write("Matured-order recall and precision, late prevalence, calibration, alert volume, missed delays, input missingness, feature drift, subgroup error gaps, access events, and incident status.")
