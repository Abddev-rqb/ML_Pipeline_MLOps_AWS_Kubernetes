import os


# WHAT: Reads AWS region from environment.
# WHY: boto3 needs the region to know where Kinesis and S3 exist.
# WHERE: Used by producer.py and consumer.py.
# HOW: Defaults to us-east-1 if AWS_REGION is not provided.
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")


# WHAT: Reads Kinesis stream name from environment.
# WHY: Producer sends events here and consumer reads events from here.
# WHERE: Must match Terraform output kinesis_stream_name.
# HOW: Set using export KINESIS_STREAM_NAME=...
KINESIS_STREAM_NAME = os.getenv("KINESIS_STREAM_NAME")


# WHAT: Reads S3 bucket name from environment.
# WHY: Consumer writes raw events to this bucket.
# WHERE: Must match Terraform output s3_bucket_name.
# HOW: Set using export S3_BUCKET_NAME=...
S3_BUCKET_NAME = os.getenv("S3_BUCKET_NAME")