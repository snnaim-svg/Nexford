"""Final-project local advisory API using the published course model artifact."""
from pathlib import Path

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = ROOT / "module4" / "model_artifacts" / "delivery_risk_model.joblib"
THRESHOLD = 0.244485
model = joblib.load(MODEL_PATH) if MODEL_PATH.exists() else None
app = FastAPI(title="Olist Delivery Risk Advisory API", version="1.0.0")


class OrderFeatures(BaseModel):
    estimated_lead_days: float = Field(ge=0, le=365)
    item_count: int = Field(ge=1, le=100)
    basket_value: float = Field(ge=0, le=100000)
    freight_value: float = Field(ge=0, le=100000)
    category: str = "Unknown"
    customer_region: str = "Unknown"
    seller_region: str = "Unknown"
    purchase_month: str = "1"
    purchase_weekday: str = "0"
    purchase_hour: str = "12"


@app.get("/health")
def health():
    return {"status": "ok", "model_loaded": model is not None, "mode": "advisory_only"}


@app.post("/predict")
def predict(order: OrderFeatures):
    if model is None:
        raise HTTPException(status_code=503, detail="Model artifact not found")
    probability = float(model.predict_proba(pd.DataFrame([order.model_dump()]))[0, 1])
    return {
        "late_delivery_probability": round(probability, 4),
        "risk_flag_at_validation_threshold": bool(probability >= THRESHOLD),
        "threshold": THRESHOLD,
        "threshold_status": "validation-selected; not operationally approved",
        "use_limit": "Human review only. Do not use for customer or seller decisions.",
    }
