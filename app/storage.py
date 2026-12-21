import os
import boto3
from botocore.config import Config
from botocore.exceptions import ClientError

BUCKET_NAME = "ai-documents"


def get_storage_client():
    return boto3.client(
        "s3",
        endpoint_url=os.getenv(
            "S3_ENDPOINT_URL",
            "http://127.0.0.1:8333"
        ),
        aws_access_key_id=os.getenv(
            "S3_ACCESS_KEY", "localdev"
        ),
        aws_secret_access_key=os.getenv(
            "S3_SECRET_KEY", "localdev-secret"
        ),
        region_name="us-east-1",
        config=Config(
            s3={"addressing_style": "path"}
        )
    )


def save_document(document_id, contents):
    s3 = get_storage_client()

    s3.put_object(
        Bucket=BUCKET_NAME,
        Key=f"documents/{document_id}.pdf",
        Body=contents,
        ContentType="application/pdf"
    )


def load_document(document_id):
    s3 = get_storage_client()

    try:
        response = s3.get_object(
            Bucket=BUCKET_NAME,
            Key=f"documents/{document_id}.pdf"
        )

        body = response["Body"]

        try:
            return body.read()
        finally:
            body.close()

    except ClientError as error:
        code = error.response["Error"]["Code"]

        if code in ("NoSuchKey", "404"):
            return None

        raise