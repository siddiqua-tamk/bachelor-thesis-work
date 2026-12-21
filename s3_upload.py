import os
from pathlib import Path

import boto3
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent / ".env", override=True)

S3_BUCKET = os.environ["S3_BUCKET_NAME"]
S3_PREFIX = os.getenv("S3_PREFIX", "raw/openproject").strip("/")

# AWS credentials come from boto3's standard chain.
s3 = boto3.client("s3")


def upload_json(file_path: Path, run_id: str) -> str:
    resource = file_path.stem  #  "work_packages"
    key = f"{S3_PREFIX}/{resource}/run_id={run_id}/{file_path.name}"
    body = file_path.read_bytes()

    s3.put_object(
        Bucket=S3_BUCKET,
        Key=key,
        Body=body,
        ContentType="application/json",
        Metadata={"source": "openproject-api-v3", "run_id": run_id},
    )

    head = s3.head_object(Bucket=S3_BUCKET, Key=key)
    if head["ContentLength"] != len(body):
        raise RuntimeError(f"Size mismatch after upload: {key}")

    uri = f"s3://{S3_BUCKET}/{key}"
    print(f"Uploaded: {uri}")
    return uri
