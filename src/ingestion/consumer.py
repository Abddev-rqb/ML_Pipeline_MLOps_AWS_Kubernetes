import json
from datetime import datetime, timezone

import boto3

from src.ingestion.config import AWS_REGION, KINESIS_STREAM_NAME, S3_BUCKET_NAME


# WHAT: Creates AWS clients for Kinesis and S3.
# WHY: Consumer reads from Kinesis and writes raw data to S3.
# WHERE: Runs locally now; later can run in Airflow or Kubernetes.
# HOW: boto3 uses AWS CLI credentials from your machine.
kinesis = boto3.client("kinesis", region_name=AWS_REGION)
s3 = boto3.client("s3", region_name=AWS_REGION)


def get_first_shard_id() -> str:
    # WHAT: Finds the first shard in the stream.
    # WHY: Kinesis stores records inside shards.
    # WHERE: Used before reading events.
    # HOW: describe_stream returns shard metadata.
    response = kinesis.describe_stream(StreamName=KINESIS_STREAM_NAME)
    return response["StreamDescription"]["Shards"][0]["ShardId"]


def get_shard_iterator(shard_id: str) -> str:
    # WHAT: Creates a pointer for reading records.
    # WHY: Kinesis requires an iterator to read from a shard.
    # WHERE: Used by get_records.
    # HOW: TRIM_HORIZON starts from oldest available records.
    response = kinesis.get_shard_iterator(
        StreamName=KINESIS_STREAM_NAME,
        ShardId=shard_id,
        ShardIteratorType="TRIM_HORIZON",
    )
    return response["ShardIterator"]


def write_events_to_s3(events: list[dict]) -> str:
    # WHAT: Writes collected events to S3 as JSON.
    # WHY: S3 is our raw data lake storage.
    # WHERE: s3://bucket/raw/events/
    # HOW: Events are saved as one timestamped JSON file.
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    key = f"raw/events/events-{timestamp}.json"

    s3.put_object(
        Bucket=S3_BUCKET_NAME,
        Key=key,
        Body=json.dumps(events, indent=2),
        ContentType="application/json",
    )

    return key


if __name__ == "__main__":
    if not KINESIS_STREAM_NAME:
        raise ValueError("KINESIS_STREAM_NAME is missing")

    if not S3_BUCKET_NAME:
        raise ValueError("S3_BUCKET_NAME is missing")

    shard_id = get_first_shard_id()
    iterator = get_shard_iterator(shard_id)

    # WHAT: Reads up to 100 events from Kinesis.
    # WHY: This proves Kinesis → S3 flow works.
    # WHERE: Reads from AWS Kinesis.
    # HOW: get_records fetches available records from the shard.
    response = kinesis.get_records(
        ShardIterator=iterator,
        Limit=100,
    )

    events = [
        json.loads(record["Data"].decode("utf-8"))
        for record in response["Records"]
    ]

    if not events:
        print("No events found in Kinesis.")
    else:
        s3_key = write_events_to_s3(events)
        print(f"wrote {len(events)} events to s3://{S3_BUCKET_NAME}/{s3_key}")