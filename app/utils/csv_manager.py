import csv
import os
import tempfile
import uuid
from collections.abc import Generator
from io import StringIO
from typing import Any
import pandas as pd
import numpy as np
import requests
from typing import AsyncGenerator
from app.core.error_handler import AppValidationError
from app.utils.r2_helper import generate_object_key, get_bucket_name, get_public_url, get_r2_client


class CSVManager:
    def __init__(self, storage_dir: str = "csv_storage"):
        self.storage_dir = storage_dir
        os.makedirs(storage_dir, exist_ok=True)

    @staticmethod
    def csv_url_to_json(url: str) -> list[dict[str, Any]]:
        response = requests.get(url)
        response.raise_for_status()
        csv_reader = csv.DictReader(StringIO(response.text))
        rows = [row for row in csv_reader if any(value.strip() for value in row.values() if value)]
        return rows

    @staticmethod
    def csv_url_to_json_batches(url: str, batch_size: int = 100) -> Generator[list[dict[str, Any]], None, None]:
        response = requests.get(url, stream=True)
        response.raise_for_status()

        lines = (line.decode("utf-8-sig") for line in response.iter_lines(decode_unicode=False) if line)
        csv_reader = csv.DictReader(lines)

        batch = []

        for row in csv_reader:
            if any(value.strip() for value in row.values() if value):
                batch.append(row)

            if len(batch) >= batch_size:
                yield batch
                batch = []
        if batch:
            yield batch

    def json_to_csv_url(
            self, data: list[dict[str, Any]], filename: str | None = None, tenant: dict | None = None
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

    def df_to_csv_url(self, df, filename: str | None = None, tenant: dict | None = None) -> str:
        import pandas as pd
        import tempfile
        import os
        import uuid
        if not isinstance(df, pd.DataFrame) or df.empty:
            raise AppValidationError("Empty DataFrame cannot be converted to CSV")

        tmp_dir = tempfile.mkdtemp(dir=self.storage_dir)
        filename = filename or f"{uuid.uuid4().hex}.csv"
        filepath = os.path.join(tmp_dir, filename)

        try:
            df.to_csv(filepath, index=False, encoding="utf-8")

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
                
    @staticmethod    
    async def _rows_to_csv_bytes(rows: list[dict]) -> AsyncGenerator[bytes, None]:
        if not rows:
            yield b""
            return

        header = list(rows[0].keys())

        buf = StringIO()
        writer = csv.DictWriter(buf, fieldnames=header, extrasaction="ignore")
        writer.writeheader()
        yield buf.getvalue().encode("utf-8")
        buf.seek(0)
        buf.truncate(0)

        for r in rows:
            safe_row = {k: ("" if v is None else v) for k, v in r.items()}
            writer.writerow(safe_row)
            yield buf.getvalue().encode("utf-8")
            buf.seek(0)
            buf.truncate(0)

