import boto3
from botocore.config import Config

s3 = boto3.client(
    "s3",
    endpoint_url="http://127.0.0.1:8333",
    aws_access_key_id="localdev",
    aws_secret_access_key="localdev-secret",
    region_name="us-east-1",
    config=Config(
        s3={"addressing_style": "path"}
    )
)

response = s3.list_buckets()

for bucket in response["Buckets"]:
    print(bucket["Name"])
    
s3.put_object(
    Bucket="ai-documents",
    Key="hello.txt",
    Body=b"Hello from Cloud AI Engineering!"
)

print("Object uploaded successfully")

response = s3.list_objects_v2(
    Bucket="ai-documents"
)

for obj in response.get("Contents", []):
    print(obj["Key"], obj["Size"])

response = s3.get_object(
    Bucket="ai-documents",
    Key="hello.txt"
)

body = response["Body"]

try:
    content = body.read().decode("utf-8")
    print(content)
finally:
    body.close()