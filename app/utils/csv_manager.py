import csv
import uuid
import os
import tempfile
import requests
from io import StringIO
from typing import Any, List, Dict

from app.core.error_handler import AppValidationError
from app.utils.r2_helper import get_r2_client, get_bucket_name, get_public_url, generate_object_key


class CSVManager:
    def __init__(self, storage_dir: str = "csv_storage"):
        self.storage_dir = storage_dir
        os.makedirs(storage_dir, exist_ok=True)

    @staticmethod
    def csv_url_to_json(url: str) -> List[Dict[str, Any]]:
        response = requests.get(url)
        response.raise_for_status()
        csv_reader = csv.DictReader(StringIO(response.text))
        rows = [row for row in csv_reader if any(value.strip() for value in row.values() if value)]
        return rows

    def json_to_csv_url(
            self, data: List[Dict[str, Any]], filename: str | None = None, tenant: dict | None = None
    ) -> str:
        if not data:
            raise AppValidationError("Empty JSON data cannot be converted to CSV")

        tmp_dir = tempfile.mkdtemp(dir=self.storage_dir)
        filename = filename or f"{uuid.uuid4().hex}.csv"
        filepath = os.path.join(tmp_dir, filename)

        try:
            with open(filepath, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=data[0].keys())
                writer.writeheader()
                writer.writerows(data)

            client = get_r2_client()
            object_key = generate_object_key(filename)
            bucket_name = get_bucket_name(tenant)

            with open(filepath, "rb") as f:
                client.upload_fileobj(
                    f, bucket_name, object_key,
                    ExtraArgs={"ACL": "public-read", "ContentType": "text/csv"}
                )

            public_url = get_public_url(object_key, tenant)
            return public_url

        finally:
            if os.path.exists(filepath):
                os.remove(filepath)
            if os.path.exists(tmp_dir):
                os.rmdir(tmp_dir)
