import os
import tempfile
import time
import unittest
from pathlib import Path
from random import choice
from string import ascii_letters
from urllib.parse import urlparse

import requests
from requests.exceptions import ConnectionError, ConnectTimeout, SSLError

from lain_upload import __version__
from lain_upload.uploader import (
    BuzzheavierUploader,
    CatboxUploader,
    CopypartyUploader,
    FileDitchUploader,
    FilesterUploader,
    GofileUploader,
    LitterboxUploader,
    MixDropUploader,
    NullUploader,
    OnlyFilesUploader,
    PixeldrainUploader,
    PomfSpaceUploader,
    PomfUploader,
    PoneUploader,
    ShareyUploader,
    TempDitchUploader,
    TmpFilesUploader,
    UguuMeUploader,
    UguuUploader,
    WaifuVaultUploader,
    X0Uploader,
    X02Uploader,
    ZipyshareUploader,
)


def _generate_random_content(length=64):
    return "".join(choice(ascii_letters) for _ in range(length))


class _FakeResponse:
    def __init__(self, payload=None, text=""):
        self._payload = payload
        self.text = text

    def json(self):
        return self._payload


class UploadIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.content = _generate_random_content()
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as temp_file:
            temp_file.write(self.content)
            self.file_path = Path(temp_file.name)

    def tearDown(self):
        if self.file_path.exists():
            self.file_path.unlink()

    def _assert_uploaded_url(
        self,
        url,
        expected_prefixes=None,
        expected_domain_suffixes=None,
        verify_access=True,
    ):
        self.assertTrue(url)

        has_prefix_match = bool(expected_prefixes) and any(
            url.startswith(prefix) for prefix in expected_prefixes
        )

        host = (urlparse(url).hostname or "").lower()
        has_domain_suffix_match = bool(expected_domain_suffixes) and any(
            host == suffix.lower().rstrip("/")
            or host.endswith("." + suffix.lower().rstrip("/"))
            for suffix in expected_domain_suffixes
        )

        self.assertTrue(
            has_prefix_match or has_domain_suffix_match,
            f"Unexpected URL format for {url}",
        )

        if not verify_access:
            return

        last_error = None
        for _ in range(5):
            try:
                response = requests.get(
                    url,
                    timeout=30,
                    headers={
                        "User-Agent": (
                            f"lain-upload-tests/{__version__} "
                            "(https://github.com/NecRaul/lain-upload)"
                        )
                    },
                )
                response.raise_for_status()
                return
            except requests.RequestException as error:
                last_error = error
                time.sleep(1)

        self.fail(f"Could not fetch uploaded file from {url}: {last_error}")

    @unittest.skipIf(
        os.getenv("GITHUB_ACTIONS") == "true",
        "Skipping CatboxUploader test on GitHub CI",
    )
    def test_catbox_upload(self):
        try:
            url = CatboxUploader(self.file_path).upload().strip()
        except ConnectTimeout as e:
            self.skipTest(f"Catbox connect timeout: {e}")
        self._assert_uploaded_url(
            url, ("https://files.catbox.moe/", "https://catbox.moe/")
        )

    @unittest.skipIf(
        os.getenv("GITHUB_ACTIONS") == "true",
        "Skipping LitterboxUploader test on GitHub CI",
    )
    def test_litterbox_upload(self):
        try:
            url = LitterboxUploader(self.file_path, expire_after="24h").upload().strip()
        except ConnectTimeout as e:
            self.skipTest(f"Litterbox connect timeout: {e}")
        self._assert_uploaded_url(url, ("https://litter.catbox.moe/",))

    def test_pomf_upload(self):
        url = PomfUploader(self.file_path).upload().strip()
        self._assert_uploaded_url(url, ("https://pomf2.lain.la/f/",))

    def test_pomfspace_upload(self):
        url = PomfSpaceUploader(self.file_path).upload().strip()
        self._assert_uploaded_url(url, ("https://pomf.space/",))

    def test_uguu_response_parsing_only(self):
        response = _FakeResponse(text="https://d.uguu.se/example.txt")
        self.assertEqual(
            UguuUploader._extract_url(response),
            "https://d.uguu.se/example.txt",
        )

    def test_uguume_upload(self):
        url = UguuMeUploader(self.file_path).upload().strip()
        self._assert_uploaded_url(url, expected_domain_suffixes=("uguu.me",))

    def test_pone_upload(self):
        url = PoneUploader(self.file_path).upload().strip()
        self._assert_uploaded_url(url, expected_domain_suffixes=("pone.rs",))

    @unittest.skipIf(
        os.getenv("GITHUB_ACTIONS") == "true",
        "Skipping CopypartyUploader test on GitHub CI",
    )
    def test_copyparty_upload(self):
        try:
            url = (
                CopypartyUploader(
                    self.file_path,
                    base_url="https://party.kuroneko.dev/",
                    destination="dump",
                )
                .upload()
                .strip()
            )
        except ConnectionError as e:
            self.skipTest(f"Copyparty server unreachable: {e}")
        self._assert_uploaded_url(url, ("https://party.kuroneko.dev/dump/",))

    def test_fileditch_response_parsing_only(self):
        response = _FakeResponse(
            payload={"url": "https://itsfileditchfiles.st/f/example.txt"}
        )
        self.assertEqual(
            FileDitchUploader._extract_url(response),
            "https://itsfileditchfiles.st/f/example.txt",
        )

    def test_tempditch_response_parsing_only(self):
        response = _FakeResponse(
            payload={"url": "https://itsfileditchfiles.st/f/example.txt"}
        )
        self.assertEqual(
            TempDitchUploader._extract_url(response),
            "https://itsfileditchfiles.st/f/example.txt",
        )

    def test_null_response_parsing_only(self):
        response = _FakeResponse(text="https://0x0.st/example.txt")
        self.assertEqual(
            NullUploader._extract_url(response),
            "https://0x0.st/example.txt",
        )

    def test_x0_response_parsing_only(self):
        response = _FakeResponse(text="https://x0.at/example.txt")
        self.assertEqual(
            X0Uploader._extract_url(response),
            "https://x0.at/example.txt",
        )

    def test_x02_upload(self):
        x02_auth = os.getenv("X02_API_KEY")
        self.assertTrue(
            x02_auth,
            "Set X02_API_KEY for X02 integration test",
        )
        url = X02Uploader(self.file_path, auth=x02_auth).upload().strip()
        self._assert_uploaded_url(url, expected_domain_suffixes=("x02.me",))

    def test_onlyfiles_upload(self):
        url = OnlyFilesUploader(self.file_path, expire_after="1h").upload().strip()
        self._assert_uploaded_url(url, ("https://onlyfiles.com/",))

    def test_tmpfiles_upload(self):
        url = TmpFilesUploader(self.file_path, expire_after="1h").upload().strip()
        self._assert_uploaded_url(url, ("https://tmpfiles.org/",))

    def test_waifuvault_upload(self):
        url = WaifuVaultUploader(self.file_path, expire_after="24h").upload().strip()
        self._assert_uploaded_url(url, ("https://waifuvault.moe/f/",))

    def test_gofile_upload(self):
        try:
            url = GofileUploader(self.file_path).upload().strip()
        except ConnectTimeout as e:
            self.skipTest(f"Gofile connect timeout: {e}")
        self._assert_uploaded_url(
            url, ("https://gofile.io/d/", "https://gofile.io/download/")
        )

    def test_pixeldrain_upload(self):
        pixeldrain_auth = os.getenv("PIXELDRAIN_API_KEY")
        self.assertTrue(
            pixeldrain_auth,
            "Set PIXELDRAIN_API_KEY for Pixeldrain integration test",
        )
        url = PixeldrainUploader(self.file_path, auth=pixeldrain_auth).upload().strip()
        self._assert_uploaded_url(url, ("https://pixeldrain.com/u/",))

    @unittest.skipIf(
        os.getenv("GITHUB_ACTIONS") == "true",
        "Skipping BuzzheavierUploader test on GitHub CI",
    )
    def test_buzzheavier_upload(self):
        url = BuzzheavierUploader(self.file_path).upload().strip()
        self._assert_uploaded_url(
            url,
            ("https://buzzheavier.com/",),
            verify_access=False,
        )

    def test_mixdrop_upload(self):
        mixdrop_auth = os.getenv("MIXDROP_API_KEY")
        self.assertTrue(
            mixdrop_auth,
            "Set MIXDROP_API_KEY for MixDrop integration test",
        )
        url = MixDropUploader(self.file_path, auth=mixdrop_auth).upload().strip()
        self._assert_uploaded_url(url, ("https://mixdrop.top/f/",))

    def test_sharey_upload(self):
        url = ShareyUploader(self.file_path).upload().strip()
        self._assert_uploaded_url(
            url,
            ("https://sharey.org/",),
        )

    def test_filester_upload(self):
        try:
            url = FilesterUploader(self.file_path).upload().strip()
        except SSLError as e:
            self.skipTest(f"Filester TLS error: {e}")
        self._assert_uploaded_url(
            url,
            ("https://filester.me/d/",),
        )

    def test_zipyshare_upload(self):
        url = ZipyshareUploader(self.file_path).upload().strip()
        self._assert_uploaded_url(url, ("https://zipyshare.com/",))


if __name__ == "__main__":
    unittest.main()
