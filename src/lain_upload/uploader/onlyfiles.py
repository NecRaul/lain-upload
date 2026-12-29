from lain_upload.uploader.base import BaseUploader


class OnlyFilesUploader(BaseUploader):
    def __init__(self, file_path, expire_after=None):
        self.file_path = file_path
        self.expire_after = expire_after
        self.file_max_size = 100 * 1000 * 1000
        self.file_max_size_str = "100MB"
        self.http_method = "POST"
        self.api_endpoint = "https://api.onlyfiles.com/v1/upload"

    def _build_fields(self, file_name, file):
        data = {"file": (file_name, file)}
        if self.expire_after:
            data["expire"] = self._normalize_expire_after(self.expire_after)

        return data

    @staticmethod
    def _extract_url(response):
        return response.json()["data"]["file"]["url"]["full"]

    @staticmethod
    def _normalize_expire_after(requested_str):
        requested = int(requested_str[:-1]) * 3600
        if requested == 0:
            return "0"
        expire_after = min(max(requested, 60), 48 * 3600)
        return f"{expire_after}"
