from lain_upload import util
from lain_upload.uploader.base import BaseUploader


class CopypartyUploader(BaseUploader):
    def __init__(self, file_path, base_url="", destination="", auth=""):
        self.file_path = file_path
        self.base_url = base_url
        self.destination = destination
        self.auth = auth
        self.file_max_size = 100 * 1000 * 1000 * 1000
        self.file_max_size_str = "100GB"
        self.http_method = "POST"
        self.api_endpoint = self._build_endpoint()

    def _build_fields(self, file_name, file):
        return {"f": (file_name, file)}

    def _build_parameters(self):
        params = {"want": "url"}
        if self.auth:
            params["pw"] = self.auth

        return params

    def _build_endpoint(self):
        url = util.normalize_base_url(self.base_url)
        if self.destination:
            return f"{url}/{self.destination.strip('/')}/"
        return f"{url}/"

    @staticmethod
    def _extract_url(response):
        return response.text
