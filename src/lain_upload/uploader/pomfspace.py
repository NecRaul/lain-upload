import sys

from lain_upload.uploader.base import BaseUploader


class PomfSpaceUploader(BaseUploader):
    def __init__(self, file_path, expire_after="12h", long_filenames=False):
        self.file_path = file_path
        self.expire_after = expire_after
        self.long_filenames = long_filenames
        self.file_max_size = 100 * 1000 * 1000
        self.file_max_size_str = "100MB"
        self.http_method = "POST"
        self.api_endpoint = "https://pomf.space/api/upload"

    def _build_fields(self, file_name, file):
        return {"files[]": (file_name, file)}

    def _build_headers(self):
        headers = {"age": self._normalize_expire_after(self.expire_after)}
        if self.long_filenames:
            headers["filelength"] = "24"
        return headers

    @staticmethod
    def _extract_url(response):
        return response.json()["files"][0]["url"]

    @staticmethod
    def _normalize_expire_after(requested_str):
        requested = int(requested_str[:-1])
        supported = sorted({1, 6, 12, 24})
        expire_after = supported[0]
        if requested in supported:
            expire_after = requested
        else:
            expire_after = max(
                [x for x in supported if x < requested], default=expire_after
            )
            print(
                f"Expiration after {requested}h not supported, "
                f"rounding down to {expire_after}h",
                file=sys.stderr,
            )

        return f"{expire_after}"
