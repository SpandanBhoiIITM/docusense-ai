"""
Thin wrapper around boto3 S3 client.

Why wrap it instead of calling boto3 directly from services: it gives us one
place to swap providers later (the spec allows Cloudinary as an alternative),
one place to enforce key-naming conventions, and one place to mock in tests
instead of patching boto3 across every test file.
"""
import logging
import uuid

import boto3
from botocore.client import Config as BotoConfig
from botocore.exceptions import ClientError

from app.config.settings import settings

logger = logging.getLogger(__name__)


class S3Client:
    def __init__(self):
        client_kwargs = dict(
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
            region_name=settings.AWS_REGION,
        )
        if settings.AWS_ENDPOINT_URL:
            # Points at MinIO (or any S3-compatible service) instead of real
            # AWS — used for local development so contributors don't need an
            # AWS account to run the app. Production leaves AWS_ENDPOINT_URL
            # unset and this branch never triggers.
            client_kwargs["endpoint_url"] = settings.AWS_ENDPOINT_URL
        if settings.S3_FORCE_PATH_STYLE:
            client_kwargs["config"] = BotoConfig(s3={"addressing_style": "path"})

        self._client = boto3.client("s3", **client_kwargs)
        self._bucket = settings.S3_BUCKET_NAME
        self._using_local_s3 = bool(settings.AWS_ENDPOINT_URL)

        # Presigned URLs are opened by the user's BROWSER, which can't
        # resolve Docker-internal hostnames like "minio" — so URL *generation*
        # uses a second client configured with the browser-reachable address.
        # Real uploads/downloads (backend <-> storage) still use self._client
        # with the internal address, which is faster and correct for
        # container-to-container traffic.
        if self._using_local_s3:
            public_kwargs = dict(client_kwargs)
            public_kwargs["endpoint_url"] = settings.AWS_PUBLIC_ENDPOINT_URL or settings.AWS_ENDPOINT_URL
            self._presign_client = boto3.client("s3", **public_kwargs)
            self._ensure_bucket_exists()
        else:
            self._presign_client = self._client

    def _ensure_bucket_exists(self) -> None:
        # Real AWS buckets are created once via the console/Terraform and
        # never auto-created by app code — doing so would need broader IAM
        # permissions than the app should hold in production. For local
        # MinIO, though, there's no console, so we create it on startup if
        # missing purely as a local-dev convenience.
        #
        # Catches Exception broadly (not just ClientError) because a MinIO
        # container that's still starting up raises a connection-level error,
        # not an S3 API error — and a transient startup race here should
        # never crash the whole app import.
        try:
            self._client.head_bucket(Bucket=self._bucket)
        except Exception:
            try:
                # AWS S3 quirk: us-east-1 is the one region that must NOT be
                # passed as a LocationConstraint (it's the implicit default);
                # every other region requires it explicitly or CreateBucket
                # fails with IllegalLocationConstraintException. This isn't
                # MinIO-specific — it would've broken on real AWS too for any
                # region other than us-east-1.
                create_kwargs = {"Bucket": self._bucket}
                if settings.AWS_REGION != "us-east-1":
                    create_kwargs["CreateBucketConfiguration"] = {
                        "LocationConstraint": settings.AWS_REGION
                    }
                self._client.create_bucket(**create_kwargs)
                logger.info("s3.local_bucket_created", extra={"bucket": self._bucket})
            except Exception as exc:
                logger.error("s3.bucket_setup_failed", exc_info=exc)

    def build_key(self, user_id: uuid.UUID, filename: str) -> str:
        # Namespacing by user_id keeps a natural prefix for per-user listing/
        # lifecycle rules, and a uuid prevents filename collisions between
        # two users uploading "invoice.pdf" at the same time.
        safe_name = filename.replace("/", "_").replace("\\", "_")
        return f"documents/{user_id}/{uuid.uuid4()}_{safe_name}"

    def upload_fileobj(self, file_obj, key: str, content_type: str) -> None:
        extra_args = {"ContentType": content_type}
        if not self._using_local_s3:
            # SSE-S3 encryption-at-rest — an AWS-specific feature MinIO
            # doesn't need for local testing (it has its own encryption
            # story), so we only send this header against real AWS.
            extra_args["ServerSideEncryption"] = "AES256"
        try:
            self._client.upload_fileobj(file_obj, self._bucket, key, ExtraArgs=extra_args)
        except ClientError as exc:
            logger.error("s3.upload_failed", extra={"key": key}, exc_info=exc)
            raise

    def download_fileobj(self, key: str, file_obj) -> None:
        self._client.download_fileobj(self._bucket, key, file_obj)

    def generate_presigned_url(self, key: str, expires_in: int = 3600) -> str:
        # Presigned URLs let the frontend fetch/preview originals directly from
        # storage without proxying bytes through the API — saves API
        # bandwidth/CPU. Uses _presign_client so the URL host is reachable
        # from the user's browser (see __init__ for why this differs from
        # self._client when running against local MinIO).
        return self._presign_client.generate_presigned_url(
            "get_object", Params={"Bucket": self._bucket, "Key": key}, ExpiresIn=expires_in
        )

    def delete(self, key: str) -> None:
        self._client.delete_object(Bucket=self._bucket, Key=key)


s3_client = S3Client()
