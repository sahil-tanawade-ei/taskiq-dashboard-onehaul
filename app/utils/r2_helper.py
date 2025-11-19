import secrets
from typing import Any

import boto3
from botocore.client import Config
from botocore.exceptions import BotoCoreError, ClientError

from app.core.config import settings
from app.core.request_context import get_context_headers

r2_settings = settings.r2


# New function to get bucket name based on tenant
def get_bucket_name(tenant: dict | None = None) -> str:
    """
    Returns the appropriate bucket name. If tenant is provided with 'id',
    returns tenant-specific bucket, else returns the common bucket.
    """
    context_headers = get_context_headers()

    if tenant and tenant.get('id'):
        return f"{r2_settings.R2_TENANT_BUCKET_PREFIX}-{tenant['id']}"
    return r2_settings.R2_COMMON_BUCKET


# New function to get public URL based on tenant
def get_public_url(object_key: str, tenant: dict | None = None) -> str:
    """
    Returns the appropriate public URL. If tenant is provided with 'domain',
    returns tenant-specific CDN URL, else returns the common CDN URL.
    """
    if tenant and tenant.get('domain'):
        return f"https://cdn.{tenant['domain']}.{r2_settings.R2_TENANT_CDN_SUFFIX}/{object_key}"
    return f"{r2_settings.R2_COMMON_BUCKET_CDN_URL}/{object_key}"


def generate_object_key(file_name: str) -> str:
    """
    Generate a unique object key for uploads, e.g., uploads/<random>/<file_name>
    """
    random_hex = secrets.token_hex(16)
    return f"uploads/{random_hex}/{file_name}"


def get_r2_client():
    return boto3.client(
        's3',
        endpoint_url=r2_settings.R2_END_POINT_URL,
        aws_access_key_id=r2_settings.R2_ACCESS_KEY_ID,
        aws_secret_access_key=r2_settings.R2_SECRET_ACCESS_KEY,
        config=Config(signature_version='s3v4'),
        region_name='auto'
    )


R2_BUCKET_NAME = r2_settings.R2_COMMON_BUCKET
R2_CDN_URL = r2_settings.R2_COMMON_BUCKET_CDN_URL


def generate_presigned_url(
        file_name: str,
        content_type: str,
        expires_in: int = 3600,
        acl: str = "public-read",
        metadata: dict[str, str] | None = None,
        tenant: dict | None = None  # New parameter
) -> dict[str, Any]:
    """
    Generate a presigned URL for uploading a file to Cloudflare R2.
    Accepts file_name, generates a unique object key internally.
    Allows setting ACL and metadata.
    If tenant (with keys id and domain) is provided, uses tenant-specific bucket and CDN URL.
    Returns the presigned URL, headers, public URL, object key, and provider.
    """
    client = get_r2_client()
    object_key = generate_object_key(file_name)
    bucket_name = get_bucket_name(tenant)
    try:
        params = {
            'Bucket': bucket_name,
            'Key': object_key,
            'ContentType': content_type,
            'ACL': acl,
        }
        if metadata:
            params['Metadata'] = metadata
        url = client.generate_presigned_url(
            ClientMethod='put_object',
            Params=params,
            ExpiresIn=expires_in,
        )
        headers = {
            'x-amz-acl': acl,
            'Content-Type': content_type,
        }
        public_url = get_public_url(object_key, tenant)
        return {
            'url': url,
            'headers': headers,
            'public_url': public_url,
            'object_key': object_key,
            'provider': 'cloudflare',
        }
    except (BotoCoreError, ClientError) as e:
        raise RuntimeError(f"Failed to generate presigned URL: {e}")
