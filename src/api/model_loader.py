from pathlib import Path

import joblib


# WHAT: Path to the trained model artifact.
# WHY: FastAPI needs this model to make real predictions.
# WHERE: Created by src/training/train.py.
# HOW: joblib loads the sklearn model from disk.
MODEL_PATH = Path("artifacts/model.joblib")


# WHAT: Loads the trained model.
# WHY: Keeps model loading separate from API route logic.
# WHERE: Used inside src/api/main.py.
# HOW: Raises clear error if model file is missing.
def load_model():
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Model not found at {MODEL_PATH}. Run: python -m src.training.train"
        )

    return joblib.load(MODEL_PATH)