import os
import secrets
from typing import Optional, Dict, Any
import boto3
from botocore.exceptions import BotoCoreError, ClientError
from pydantic_settings import BaseSettings, SettingsConfigDict

def get_env_file() -> str:
    """Get environment file based on ENVIRONMENT variable"""
    env = os.getenv('ENVIRONMENT', 'development')
    return f".env.{env}"

class R2Settings(BaseSettings):
    CLOUDFLARE_R2_COMMON_BUCKET: str
    CLOUDFLARE_R2_END_POINT_URL: str
    CLOUDFLARE_R2_ACCESS_KEY_ID: str
    CLOUDFLARE_R2_SECRET_ACCESS_KEY: str
    CLOUDFLARE_R2_COMMON_BUCKET_CDN_URL: str

    model_config = SettingsConfigDict(
        env_file=get_env_file(),
        env_file_encoding='utf-8',
        case_sensitive=True,
        extra='ignore'
    )

r2_settings = R2Settings()


def generate_object_key(file_name: str) -> str:
    """
    Generate a unique object key for uploads, e.g., uploads/<random>/<file_name>
    """
    random_hex = secrets.token_hex(16)
    return f"uploads/{random_hex}/{file_name}"


def get_r2_client():
    return boto3.client(
        's3',
        endpoint_url=r2_settings.CLOUDFLARE_R2_END_POINT_URL,
        aws_access_key_id=r2_settings.CLOUDFLARE_R2_ACCESS_KEY_ID,
        aws_secret_access_key=r2_settings.CLOUDFLARE_R2_SECRET_ACCESS_KEY,
    )

R2_BUCKET_NAME = r2_settings.CLOUDFLARE_R2_COMMON_BUCKET
R2_CDN_URL = r2_settings.CLOUDFLARE_R2_COMMON_BUCKET_CDN_URL


def generate_presigned_url(
    file_name: str,
    content_type: str,
    expires_in: int = 3600,
    acl: str = "public-read",
    metadata: Optional[dict[str, str]] = None
) -> Dict[str, Any]:
    """
    Generate a presigned URL for uploading a file to Cloudflare R2.
    Accepts file_name, generates a unique object key internally.
    Allows setting ACL and metadata.
    Returns the presigned URL, headers, public URL, object key, and provider.
    """
    client = get_r2_client()
    object_key = generate_object_key(file_name)
    try:
        params = {
            'Bucket': R2_BUCKET_NAME,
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
        # Public URL (S3-compatible pattern)
        public_url = f"{R2_CDN_URL}/{object_key}"
        return {
            'url': url,
            'headers': headers,
            'public_url': public_url,
            'object_key': object_key,
            'provider': 'cloudflare',
        }
    except (BotoCoreError, ClientError) as e:
        raise RuntimeError(f"Failed to generate presigned URL: {e}")

