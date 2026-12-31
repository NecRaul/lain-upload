from lain_upload.uploader.base import BaseUploader


class X02Uploader(BaseUploader):
    def __init__(self, file_path, auth="", expire_after=None):
        self.file_path = file_path
        self.auth = auth
        self.expire_after = expire_after
        self.file_max_size = 200 * 1000 * 1000
        self.file_max_size_str = "200MB"
        self.http_method = "POST"
        self.api_endpoint = "https://up.x02.me/api/upload"

    def _build_fields(self, file_name, file):
        data = {"file": (file_name, file)}
        if self.expire_after:
            data["expiry"] = self._normalize_expire_after(self.expire_after)

        return data

    def _build_headers(self):
        if not self.auth:
            return {}

        return {"x-api-key": self.auth}

    @staticmethod
    def _extract_url(response):
        return response.text

    @staticmethod
    def _normalize_expire_after(requested_str):
        requested = int(requested_str[:-1])
        expire_after = min(requested, 24 * 365)
        return f"{expire_after}h"
