import pandas as pd


# WHAT: Converts raw event data into training features and labels.
# WHY: ML models need clean numeric input and a target column.
# WHERE: Used by train.py before model training.
# HOW: Uses feature_1, feature_2, feature_3 and creates a simple label.
def build_training_dataset(events: list[dict]) -> tuple[pd.DataFrame, pd.Series]:
    df = pd.DataFrame(events)

    required_columns = ["feature_1", "feature_2", "feature_3"]

    missing_columns = [col for col in required_columns if col not in df.columns]
    if missing_columns:
        raise ValueError(f"Missing columns: {missing_columns}")

    features = df[required_columns].astype(float)

    # WHAT: Creates a simple synthetic target.
    # WHY: Day 2 focuses on MLOps flow, not real model accuracy.
    # WHERE: Replaced later by real business labels.
    # HOW: Label is 1 when average feature value is >= 5.
    labels = (features.mean(axis=1) >= 5.0).astype(int)

    return features, labels