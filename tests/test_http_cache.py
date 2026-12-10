import tempfile
import unittest
from pathlib import Path
from unittest import mock


from scripts.http_cache import RateLimitedClient, VerifiedDownloadCache


class HttpCacheTests(unittest.TestCase):
    def test_round_trip_verifies_hash(self):
        with tempfile.TemporaryDirectory() as directory:
            cache = VerifiedDownloadCache(Path(directory))
            stored = cache.store("https://example.com/a", b"agreement", "https://example.com/a", "text/html")
            self.assertEqual(stored.cache_status, "verified_cache_write")
            loaded = cache.load("https://example.com/a")
            self.assertEqual(loaded.body, b"agreement")
            self.assertEqual(loaded.cache_status, "verified_cache_hit")

    def test_tampered_cache_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            cache = VerifiedDownloadCache(Path(directory))
            url = "https://example.com/a"
            cache.store(url, b"agreement", url, "text/html")
            body_path, _ = cache._paths(url)
            body_path.write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "hash mismatch"):
                cache.load(url)

    def test_offline_client_serves_the_cache_and_never_uses_the_network(self):
        with tempfile.TemporaryDirectory() as directory:
            cache = VerifiedDownloadCache(Path(directory))
            cache.store("https://example.com/a", b"agreement", "https://example.com/a", "text/html")
            client = RateLimitedClient("ClauseMap tests", 0, 1, cache=cache, offline=True)
            self.assertEqual(client.get("https://example.com/a").body, b"agreement")
            with mock.patch("urllib.request.urlopen") as urlopen:
                with self.assertRaisesRegex(LookupError, "offline"):
                    client.get("https://example.com/not-cached")
                urlopen.assert_not_called()


if __name__ == "__main__":
    unittest.main()
