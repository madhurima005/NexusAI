import boto3

from functools import lru_cache

from botocore.config import Config
from botocore.exceptions import ClientError

from app.core.config import settings


@lru_cache(maxsize=1)
def get_s3_client():

    return boto3.client(

        "s3",

        endpoint_url=settings.S3_ENDPOINT_URL,

        region_name=settings.S3_REGION,

        aws_access_key_id=settings.S3_ACCESS_KEY_ID,

        aws_secret_access_key=settings.S3_SECRET_ACCESS_KEY,

        config=Config(
            signature_version="s3v4",
            s3={"addressing_style": "path"}
        )
    )


class S3Storage:

    def __init__(self):

        self.client = get_s3_client()

        self.bucket = settings.S3_BUCKET_NAME

    def write(
        self,
        key: str,
        data: bytes
    ) -> None:

        self.client.put_object(
            Bucket=self.bucket,
            Key=key,
            Body=data
        )

    def read(self, key: str) -> bytes:

        response = self.client.get_object(
            Bucket=self.bucket,
            Key=key
        )

        body = response["Body"]

        try:
            return body.read()
        finally:
            body.close()

    def exists(self, key: str) -> bool:

        try:

            self.client.head_object(
                Bucket=self.bucket,
                Key=key
            )

            return True

        except ClientError as exc:

            code = exc.response["Error"]["Code"]

            if code in ("404", "NoSuchKey", "NotFound"):
                return False

            raise

    def delete(self, key: str) -> None:

        self.client.delete_object(
            Bucket=self.bucket,
            Key=key
        )