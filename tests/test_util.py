import argparse
import unittest

from lain_upload.util import expire_after_type, normalize_base_url


class ExpireAfterTypeTests(unittest.TestCase):
    def test_accepts_hour_suffix(self):
        self.assertEqual(expire_after_type("12h"), "12h")

    def test_rejects_invalid_values(self):
        invalid_values = ["12", "h", "1d", "01H", "-1h"]
        for value in invalid_values:
            with (
                self.subTest(value=value),
                self.assertRaises(argparse.ArgumentTypeError),
            ):
                expire_after_type(value)


class NormalizeBaseUrlTests(unittest.TestCase):
    def test_adds_https_scheme(self):
        self.assertEqual(
            normalize_base_url("party.kuroneko.dev"),
            "https://party.kuroneko.dev",
        )

    def test_removes_trailing_slash(self):
        self.assertEqual(
            normalize_base_url("https://party.kuroneko.dev/"),
            "https://party.kuroneko.dev",
        )

    def test_accepts_http_scheme(self):
        self.assertEqual(
            normalize_base_url("http://localhost:8080"),
            "http://localhost:8080",
        )

    def test_rejects_missing_url(self):
        with self.assertRaisesRegex(
            ValueError,
            "No base URL configured",
        ):
            normalize_base_url("")

    def test_rejects_invalid_scheme(self):
        with self.assertRaisesRegex(
            ValueError,
            "must use http:// or https://",
        ):
            normalize_base_url("ftp://example.com")

    def test_rejects_missing_hostname(self):
        with self.assertRaisesRegex(
            ValueError,
            "must contain a hostname",
        ):
            normalize_base_url("https://")


if __name__ == "__main__":
    unittest.main()
