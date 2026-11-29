"""Stakeholder dashboard for Module 5; uses the saved Module 4 model and API."""
from __future__ import annotations
import json
import os
from pathlib import Path

import joblib
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
M4 = ROOT / "module4"
METRICS = json.loads((M4 / "reports" / "metrics.json").read_text(encoding="utf-8"))
MODEL_PATH = M4 / "model_artifacts" / "delivery_risk_model.joblib"
MODEL = joblib.load(MODEL_PATH)
import sys
sys.path.insert(0, str(M4))
import api as module4_api
THRESHOLD = float(METRICS["threshold"])
API_URL = os.getenv("MODULE4_API_URL", "").strip()
try:
    API_URL = str(st.secrets.get("MODULE4_API_URL", API_URL)).strip()
except Exception:
    pass

st.set_page_config(page_title="Make Delivery Risk Visible", page_icon="📦", layout="wide")
st.markdown("""
<style>
.stApp {background:#F5F3EE;color:#123044}
[data-testid="stHeader"] {background:rgba(245,243,238,0.95)}
.hero {background:#10283F;color:white;padding:1.35rem 1.6rem;border-radius:12px;margin:0 0 1rem 0}
.hero h1 {margin:0 0 .35rem 0;font-size:2.0rem}
.hero p {margin:0;color:#D5E4EE;font-size:1.02rem}
.callout {border-left:5px solid #D99859;background:#FFF7EA;padding:.8rem 1rem;border-radius:4px;margin:.5rem 0 1rem}
.smallnote {color:#54697B;font-size:.88rem}
</style>
""", unsafe_allow_html=True)

st.markdown("<div class='hero'><h1>Make delivery risk visible</h1><p>Late-delivery signals for logistics review · Olist historical orders · BAN6800</p></div>", unsafe_allow_html=True)

with st.sidebar:
    st.header("How to read this dashboard")
    st.write("It estimates a late-delivery probability from information available at checkout. The score is a prompt for investigation, not a promise or a decision.")
    st.caption(f"Current operating threshold: {THRESHOLD:.3f} (chosen on the validation period using F2).")
    st.caption("Human review only. Do not use for seller penalties, customer eligibility, compensation, or altered treatment.")
    st.divider()
    st.caption("Model service: Module 4 /predict API" if API_URL else "Prediction source: Module 4 saved model artifact. Set MODULE4_API_URL to route requests through the Module 4 /predict endpoint.")

model_metrics = METRICS["models"]["Logistic Regression at validation threshold"]
cm = METRICS["confusion_matrix"]
alerts = cm[0][1] + cm[1][1]
test_late = sum(cm[1])
missed = cm[1][0]

tabs = st.tabs(["Results", "Explore an order", "Fairness & responsible use"])

with tabs[0]:
    st.subheader("What the test period says")
    st.write("Module 1’s goal is to help operations see where service investigation may be useful. This model catches most late orders only when it raises a large number of alerts.")
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Late orders found", f"{model_metrics['recall']:.1%}", help="Recall on the later chronological test period")
    k2.metric("Alerts that were late", f"{model_metrics['precision']:.1%}", help="Precision on the later chronological test period")
    k3.metric("Orders flagged", f"{alerts:,} / {METRICS['test_rows']:,}", help="At the threshold chosen from validation")
    k4.metric("Late orders missed", f"{missed:,} / {test_late:,}")

    left, right = st.columns([1.05, 1])
    with left:
        threshold_rows = [
            {"Operating point": "Conventional 0.50", "Recall": METRICS["models"]["Logistic Regression at 0.50"]["recall"], "Precision": METRICS["models"]["Logistic Regression at 0.50"]["precision"]},
            {"Operating point": f"Validation F2 ({THRESHOLD:.3f})", "Recall": model_metrics["recall"], "Precision": model_metrics["precision"]},
        ]
        df = pd.DataFrame(threshold_rows).melt(id_vars="Operating point", var_name="Measure", value_name="Rate")
        fig = px.bar(df, x="Operating point", y="Rate", color="Measure", barmode="group", range_y=[0, 1], color_discrete_map={"Recall":"#167F78","Precision":"#E29A5B"}, title="Recall rises as alert precision stays low")
        fig.update_layout(yaxis_tickformat=".0%", legend_title_text="", margin=dict(t=50,b=10), plot_bgcolor="white", paper_bgcolor="white")
        st.plotly_chart(fig, use_container_width=True)
    with right:
        st.image(M4 / "reports" / "figures" / "confusion_matrix.png", caption=f"Test confusion counts at the validation-selected threshold ({THRESHOLD:.3f})", use_container_width=True)
    st.markdown(f"<div class='callout'><b>Business readout:</b> the recall-focused threshold finds {test_late-missed:,} of {test_late:,} late deliveries, but flags {alerts:,} of {METRICS['test_rows']:,} orders. No operational review-capacity limit has been documented. The model is not ready for a pilot.</div>", unsafe_allow_html=True)
    st.image(M4 / "reports" / "figures" / "precision_recall_curve.png", caption="Across thresholds, finding more late orders requires accepting more false alerts. The dashed line is the test late-order prevalence.", use_container_width=True)
    with st.expander("Plain-language model explanation"):
        st.write("The model learned patterns from historical orders. For a new order, it compares checkout details with those past patterns and returns a probability. A higher probability means the order resembles examples that were late in the training data. It does not know the true cause of a delay and cannot predict current carrier conditions unless those inputs are added and validated.")

with tabs[1]:
    st.subheader("Explore a checkout scenario")
    st.write("Change the fields below to see how the Module 4 model score changes. These are illustrative inputs, not a customer record or a causal promise.")
    categories = ["bed_bath_table", "computers_accessories", "health_beauty", "sports_leisure", "Unknown"]
    regions = ["Southeast", "Northeast", "South", "North", "Central-West", "Unknown"]
    c1, c2, c3 = st.columns(3)
    with c1:
        lead = st.slider("Promised lead time (days)", 1, 60, 18)
        items = st.slider("Number of items", 1, 10, 2)
        month = st.select_slider("Purchase month", options=[str(i) for i in range(1,13)], value="6")
    with c2:
        basket = st.number_input("Basket value (R$)", min_value=0.0, max_value=100000.0, value=180.0, step=10.0)
        freight = st.number_input("Freight value (R$)", min_value=0.0, max_value=100000.0, value=24.0, step=2.0)
        category = st.selectbox("Main product category", categories)
    with c3:
        customer_region = st.selectbox("Customer macroregion", regions, index=0)
        seller_region = st.selectbox("Seller macroregion", regions, index=0)
        weekday = st.select_slider("Purchase weekday", options=[str(i) for i in range(7)], value="2")
        hour = st.select_slider("Purchase hour", options=[str(i) for i in range(24)], value="12")

    payload = {"estimated_lead_days":float(lead),"item_count":int(items),"basket_value":float(basket),"freight_value":float(freight),"category":category,"customer_region":customer_region,"seller_region":seller_region,"purchase_month":month,"purchase_weekday":weekday,"purchase_hour":hour}
    probability = None
    if API_URL:
        try:
            response = requests.post(API_URL, json=payload, timeout=8)
            response.raise_for_status()
            probability = float(response.json()["late_delivery_probability"])
        except Exception as exc:
            st.warning(f"Module 4 API could not be reached; using the bundled Module 4 model for this session. ({type(exc).__name__})")
    if probability is None:
        try:
            api_prediction = module4_api.predict(module4_api.OrderFeatures(**payload))
            probability = float(api_prediction["late_delivery_probability"])
        except Exception:
            probability = float(MODEL.predict_proba(pd.DataFrame([payload]))[0,1])
    a,b = st.columns([1,2])
    with a:
        st.metric("Estimated late-delivery probability", f"{probability:.1%}")
        flag = probability >= THRESHOLD
        st.write(f"At the validation threshold: **{'flag for analyst review' if flag else 'below review threshold'}**")
        st.caption("This is a prioritization signal, not an outcome guarantee.")
    with b:
        st.progress(min(max(probability,0.0),1.0), text="Model score (0–100%)")
        st.write(f"The current validation threshold is {THRESHOLD:.1%}. The choice of threshold changes how many orders are flagged; it does not change the underlying model score.")

    st.markdown("#### Three illustrative examples")
    examples = [
        {"Example":"A · short promise, nearby regions","estimated_lead_days":12,"item_count":1,"basket_value":85.0,"freight_value":18.0,"category":"bed_bath_table","customer_region":"Southeast","seller_region":"Southeast","purchase_month":"3","purchase_weekday":"2","purchase_hour":"14"},
        {"Example":"B · longer promise, regions differ","estimated_lead_days":25,"item_count":2,"basket_value":240.0,"freight_value":32.0,"category":"computers_accessories","customer_region":"Northeast","seller_region":"Southeast","purchase_month":"11","purchase_weekday":"5","purchase_hour":"19"},
        {"Example":"C · short promise, southern regions","estimated_lead_days":8,"item_count":3,"basket_value":160.0,"freight_value":14.0,"category":"health_beauty","customer_region":"South","seller_region":"South","purchase_month":"6","purchase_weekday":"1","purchase_hour":"10"},
    ]
    ex_df = pd.DataFrame(examples)
    ex_probs = MODEL.predict_proba(ex_df[MODEL.feature_names_in_] if hasattr(MODEL,"feature_names_in_") else ex_df.drop(columns="Example"))[:,1]
    ex_df["Estimated probability"] = [f"{x:.1%}" for x in ex_probs]
    ex_df["Plain-language reading"] = [
        (f"Above the {THRESHOLD:.1%} review threshold; prioritize for human review. This is not a delivery guarantee." if score >= THRESHOLD
         else f"Below the {THRESHOLD:.1%} review threshold; lower review priority, not a guarantee of on-time delivery.")
        for score in ex_probs
    ]
    st.dataframe(ex_df[["Example","Estimated probability","Plain-language reading"]],hide_index=True,use_container_width=True)
    st.caption("The three examples are made-up feature combinations for demonstration only; they are scored by the saved Module 4 model and are not rows from the Olist data.")

with tabs[2]:
    st.subheader("What the model uses, and where it may mislead")
    shap_df = pd.read_csv(M4 / "reports" / "shap_group_importance.csv").sort_values("mean_abs_log_odds_contribution")
    fig = px.bar(shap_df, x="mean_abs_log_odds_contribution", y="feature_group", orientation="h", color_discrete_sequence=["#167F78"], title="Fields that most influence the model score")
    fig.update_layout(xaxis_title="Average contribution size (model score scale)",yaxis_title="",plot_bgcolor="white",paper_bgcolor="white",margin=dict(l=10,r=10,t=50,b=10))
    st.plotly_chart(fig,use_container_width=True)
    st.caption("Global SHAP values summarize how strongly fields move model scores across sampled orders. A strong signal is not proof of cause. Purchase month and broad region may reflect seasonality or historical service differences.")

    region_df = pd.DataFrame(METRICS["fairness_groups"])
    region_long = region_df.melt(id_vars=["region","n"],value_vars=["actual_late_rate","predicted_positive_rate"],var_name="Measure",value_name="Rate")
    region_long["Measure"] = region_long["Measure"].map({"actual_late_rate":"Observed late rate","predicted_positive_rate":"Flagged by model"})
    f2 = px.bar(region_long,x="region",y="Rate",color="Measure",barmode="group",range_y=[0,1],color_discrete_map={"Observed late rate":"#E29A5B","Flagged by model":"#167F78"},title="Regional service slices at the chosen threshold")
    f2.update_layout(yaxis_tickformat=".0%",xaxis_title="Customer macroregion",yaxis_title="Rate",legend_title_text="",plot_bgcolor="white",paper_bgcolor="white")
    st.plotly_chart(f2,use_container_width=True)
    fairness = METRICS["fairness_summary"]
    st.write(f"At this threshold, regional flag-rate spread is {fairness['regional_demographic_parity_difference']:.1%}; the min-to-max flag-rate ratio is {fairness['regional_disparate_impact_ratio']:.2f}. These are **operational geography checks only**. Olist has no protected demographic fields, so this is not a demographic fairness test.")
    with st.expander("Limitations and transparency statement"):
        st.markdown("""
- The records describe Brazilian e-commerce orders from 2016–2018; today's carrier and marketplace conditions may differ.
- The model is trained only on delivered orders with complete timestamps. It does not estimate risk for canceled, returned, or still-open orders.
- The dataset lacks protected demographic attributes, carrier, route, weather, and live capacity data.
- Macroregion can act as a proxy for service access or other conditions. Regional differences need investigation; no protected-group fairness conclusion is possible here.
- Predictions are probability estimates from historical patterns. They do not explain causes, guarantee delivery, or justify penalties, compensation, eligibility, or altered customer treatment.
- The threshold produces a high review burden and has not been approved by operations. Keep a human accountable and stop use if data or performance shifts.
""")
    st.caption("Transparency: this dashboard displays a course prototype, its test results, its limits, and how its threshold affects alerts. It is for human review only.")

st.divider()
st.caption("Data: Olist Brazilian E-Commerce Public Dataset (historical 2016–2018). Model validation: Module 4 hold-out; threshold selected on separate validation data. References: Olist dataset page; Fairlearn fairness metric definitions; Lundberg & Lee (2017) SHAP framework; NIST AI RMF 1.0.")
