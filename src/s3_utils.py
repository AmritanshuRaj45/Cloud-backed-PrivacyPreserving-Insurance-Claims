import boto3, os
from dotenv import load_dotenv

load_dotenv()

s3 = boto3.client(
    's3',
    aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
    aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
    region_name=os.getenv("AWS_REGION")
)

BUCKET = os.getenv("S3_BUCKET_NAME")

def upload_file(local_path, s3_key):
    """Upload a file to S3"""
    try:
        with open(local_path, "rb") as f:
            s3.upload_fileobj(f, BUCKET, s3_key)
        print(f"✅ Uploaded to S3: {s3_key}")
    except Exception as e:
        print(f"❌ Upload failed for {local_path}: {e}")

def download_file(s3_key, local_path):
    """Download a file from S3"""
    try:
        s3.download_file(BUCKET, s3_key, local_path)
        print(f"✅ Downloaded from S3: {s3_key}")
    except Exception as e:
        print(f"❌ Download failed for {s3_key}: {e}")

def list_bucket():
    """List files in the S3 bucket"""
    resp = s3.list_objects_v2(Bucket=BUCKET)
    for obj in resp.get("Contents", []):
        print("-", obj["Key"])
