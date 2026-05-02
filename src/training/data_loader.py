import json

import boto3

from src.ingestion.config import AWS_REGION, S3_BUCKET_NAME


# WHAT: Creates an S3 client.
# WHY: Training data is stored in S3 by the ingestion consumer.
# WHERE: Runs locally now; later Airflow will call it.
# HOW: boto3 uses your AWS CLI credentials.
s3 = boto3.client("s3", region_name=AWS_REGION)


# WHAT: Finds raw event JSON files in S3.
# WHY: The trainer needs the latest data produced by ingestion.
# WHERE: Reads from s3://bucket/raw/events/.
# HOW: Lists S3 objects under the raw/events prefix.
def list_raw_event_files() -> list[str]:
    response = s3.list_objects_v2(
        Bucket=S3_BUCKET_NAME,
        Prefix="raw/events/",
    )

    objects = response.get("Contents", [])

    return [
        obj["Key"]
        for obj in objects
        if obj["Key"].endswith(".json")
    ]


# WHAT: Reads one JSON file from S3.
# WHY: Each consumer run writes a batch of raw events as JSON.
# WHERE: Used by load_events_from_s3.
# HOW: Downloads S3 object body and parses JSON.
def read_json_file(key: str) -> list[dict]:
    response = s3.get_object(
        Bucket=S3_BUCKET_NAME,
        Key=key,
    )

    body = response["Body"].read().decode("utf-8")
    return json.loads(body)


# WHAT: Loads all raw events from S3.
# WHY: Training needs a list of event records.
# WHERE: Used by train.py.
# HOW: Reads every JSON file under raw/events.
def load_events_from_s3() -> list[dict]:
    if not S3_BUCKET_NAME:
        raise ValueError("S3_BUCKET_NAME is missing")

    keys = list_raw_event_files()

    if not keys:
        raise ValueError("No raw event files found in S3")

    events = []

    for key in keys:
        events.extend(read_json_file(key))

    return events