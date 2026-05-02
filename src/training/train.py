import os
from pathlib import Path

import joblib
import mlflow
import mlflow.sklearn
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import train_test_split

from src.training.data_loader import load_events_from_s3
from src.training.preprocess import build_training_dataset


# WHAT: Local folder for trained model artifact.
# WHY: We need a physical model file for API loading later.
# WHERE: Saved inside artifacts/model.joblib.
# HOW: joblib serializes the trained sklearn model.
MODEL_DIR = Path("artifacts")
MODEL_PATH = MODEL_DIR / "model.joblib"



# WHAT: Trains a baseline classifier.
# WHY: Day 2 needs a reproducible ML training pipeline.
# WHERE: Runs locally now; later Airflow will trigger it.
# HOW: Loads S3 events, preprocesses them, trains model, logs to MLflow.
def train_model() -> dict:
    events = load_events_from_s3()
    X, y = build_training_dataset(events)

    if len(X) < 10:
        raise ValueError("Need at least 10 events for training")

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.25,
        random_state=42,
        stratify=y if y.nunique() > 1 else None,
    )

    model = RandomForestClassifier(
        n_estimators=50,
        max_depth=5,
        random_state=42,
    )
    
    # WHAT: Stores MLflow runs inside a container-writable path.
    # WHY: Airflow container cannot reliably write to host-created mlruns SQLite DB.
    # WHERE: Used when train.py runs from Airflow.
    # HOW: MLflow writes tracking data under /opt/airflow/project/mlruns.
    if Path("/opt/airflow/project").exists():
        mlflow.set_tracking_uri("file:/opt/airflow/project/mlruns")
    else:
        mlflow.set_tracking_uri("file:./mlruns")
    mlflow.set_experiment("mlops-realtime-training")
    
    # WHAT: Sets MLflow experiment name.
    # WHY: Keeps all training runs grouped in MLflow UI.
    # WHERE: Stored locally in ./mlruns by default.
    # HOW: MLflow creates experiment if it does not exist.
    mlflow.set_experiment("mlops-realtime-training")

    with mlflow.start_run(run_name="day2-random-forest-baseline"):
        model.fit(X_train, y_train)

        predictions = model.predict(X_test)

        accuracy = accuracy_score(y_test, predictions)
        f1 = f1_score(y_test, predictions, zero_division=0)

        mlflow.log_param("model_type", "RandomForestClassifier")
        mlflow.log_param("n_estimators", 50)
        mlflow.log_param("max_depth", 5)
        mlflow.log_param("training_rows", len(X_train))
        mlflow.log_param("test_rows", len(X_test))

        mlflow.log_metric("accuracy", accuracy)
        mlflow.log_metric("f1_score", f1)

        MODEL_DIR.mkdir(exist_ok=True)
        joblib.dump(model, MODEL_PATH)

        mlflow.sklearn.log_model(
            sk_model=model,
            name="model",
        )

        mlflow.log_artifact(str(MODEL_PATH))

    return {
        "model_path": str(MODEL_PATH),
        "accuracy": round(float(accuracy), 4),
        "f1_score": round(float(f1), 4),
        "total_events": len(events),
    }


if __name__ == "__main__":
    result = train_model()
    print(result)