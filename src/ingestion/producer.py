import json
import random
import time
from datetime import datetime, timezone
from uuid import uuid4

import boto3

from src.ingestion.config import AWS_REGION, KINESIS_STREAM_NAME


# WHAT: Creates a Kinesis client.
# WHY: We need this client to send events to AWS Kinesis.
# WHERE: Runs locally from your laptop.
# HOW: boto3 uses your AWS CLI credentials.
kinesis = boto3.client("kinesis", region_name=AWS_REGION)


def create_event() -> dict:
    # WHAT: Creates one fake ML event.
    # WHY: We need streaming data for the real-time pipeline.
    # WHERE: Sent to Kinesis.
    # HOW: Random values simulate live user/product/activity data.
    return {
        "event_id": str(uuid4()),
        "user_id": random.randint(1000, 9999),
        "feature_1": round(random.uniform(0, 10), 3),
        "feature_2": round(random.uniform(0, 10), 3),
        "feature_3": round(random.uniform(0, 10), 3),
        "created_at": datetime.now(timezone.utc).isoformat(),
    }


def send_event(event: dict) -> None:
    # WHAT: Sends one event to Kinesis.
    # WHY: Kinesis acts as the real-time event buffer.
    # WHERE: AWS Kinesis stream created by Terraform.
    # HOW: Data is converted to JSON bytes and partitioned by user_id.
    kinesis.put_record(
        StreamName=KINESIS_STREAM_NAME,
        Data=json.dumps(event),
        PartitionKey=str(event["user_id"]),
    )


if __name__ == "__main__":
    if not KINESIS_STREAM_NAME:
        raise ValueError("KINESIS_STREAM_NAME is missing")

    # WHAT: Sends 20 sample events.
    # WHY: Enough to verify Day 2 ingestion without wasting AWS cost.
    # WHERE: Run manually from terminal.
    # HOW: One event is generated and pushed every 0.2 seconds.
    for _ in range(20):
        event = create_event()
        send_event(event)
        print(f"sent event_id={event['event_id']}")
        time.sleep(0.2)