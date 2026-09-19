"""Object storage: S3 when configured, local filesystem in demo (§40)."""

from __future__ import annotations

import os
from typing import Any


class LocalStorage:
    def __init__(self, root: str = "data/artifacts") -> None:
        self.root = root
        os.makedirs(root, exist_ok=True)

    def put(self, key: str, data: bytes, content_type: str) -> str:
        safe = key.replace("..", "_")
        path = os.path.join(self.root, safe)
        os.makedirs(os.path.dirname(path) or self.root, exist_ok=True)
        with open(path, "wb") as fh:
            fh.write(data)
        return f"/artifacts/{safe}"

    def get(self, key: str) -> bytes:
        with open(os.path.join(self.root, key.replace("..", "_")), "rb") as fh:
            return fh.read()


def get_storage(settings: Any):
    if getattr(settings, "s3_endpoint", "") and not getattr(settings, "demo_mode", True):
        try:
            import boto3  # type: ignore

            client = boto3.client(
                "s3",
                endpoint_url=settings.s3_endpoint,
                aws_access_key_id=settings.s3_access_key,
                aws_secret_access_key=settings.s3_secret_key,
                region_name=settings.s3_region,
            )

            class S3Storage:
                def put(self, key: str, data: bytes, content_type: str) -> str:
                    client.put_object(
                        Bucket=settings.s3_bucket, Key=key, Body=data, ContentType=content_type
                    )
                    return f"{settings.s3_endpoint}/{settings.s3_bucket}/{key}"

                def get(self, key: str) -> bytes:
                    obj = client.get_object(Bucket=settings.s3_bucket, Key=key)
                    return obj["Body"].read()

            return S3Storage()
        except Exception:
            pass
    return LocalStorage(os.path.join(getattr(settings, "data_dir", "data"), "artifacts"))
