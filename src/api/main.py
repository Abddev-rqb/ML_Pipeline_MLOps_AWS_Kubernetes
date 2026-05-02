from time import perf_counter
from typing import List

import pandas as pd
from fastapi import FastAPI, Response
from pydantic import BaseModel, Field
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

from src.api.model_loader import load_model

APP_NAME = "mlops-inference-api"
MODEL_VERSION = "day1-baseline-v1"

REQUEST_COUNT = Counter(
    "inference_request_count",
    "Total inference requests",
    ["endpoint", "method", "status"],
)

REQUEST_LATENCY = Histogram(
    "inference_request_latency_seconds",
    "Inference request latency in seconds",
    ["endpoint"],
)


class PredictionRequest(BaseModel):
    features: List[float] = Field(..., min_length=3, max_length=3)


class PredictionResponse(BaseModel):
    prediction: int
    probability: float
    model_version: str


app = FastAPI(title=APP_NAME, version="1.0.0")
model = load_model()


@app.get("/health")
def health() -> dict:
    return {
        "status": "healthy",
        "service": APP_NAME,
        "model_version": MODEL_VERSION,
    }


@app.get("/model-info")
def model_info() -> dict:
    return {
        "model_name": "baseline-rule-model",
        "model_version": MODEL_VERSION,
        "stage": "day1",
    }


@app.post("/predict", response_model=PredictionResponse)
def predict(payload: PredictionRequest) -> PredictionResponse:
    start = perf_counter()

    try:
        
        features_df = pd.DataFrame(
            [payload.features],
            columns=["feature_1", "feature_2", "feature_3"]
        )

        prediction = int(model.predict(features_df)[0])

        if hasattr(model, "predict_proba"):
            probability = float(model.predict_proba(features_df)[0][1])
        else:
            probability = float(prediction)

        REQUEST_COUNT.labels(endpoint="/predict", method="POST", status="200").inc()

        return PredictionResponse(
            prediction=prediction,
            probability=round(probability, 4),
            model_version=MODEL_VERSION,
        )
    finally:
        REQUEST_LATENCY.labels(endpoint="/predict").observe(perf_counter() - start)


@app.get("/metrics")
def metrics() -> Response:
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
