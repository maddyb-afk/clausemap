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

    def test_a_read_timeout_is_retried_with_a_pause(self):
        import socket

        class Response:
            headers = mock.Mock(get_content_type=lambda: "text/html")

            def __enter__(self):
                return self

            def __exit__(self, *exc):
                return False

            def read(self, size):
                return b"agreement text"

            def geturl(self):
                return "https://example.com/a"

        pauses = []
        client = RateLimitedClient("ClauseMap test", delay=0, timeout=5, sleeper=pauses.append)
        with mock.patch("urllib.request.urlopen", side_effect=[socket.timeout("The read operation timed out"), Response()]) as urlopen:
            response = client.get("https://example.com/a")
        self.assertEqual(response.body, b"agreement text")
        self.assertEqual(urlopen.call_count, 2)
        self.assertEqual(pauses, [1])

        # After the last attempt the timeout is reported, not swallowed.
        client = RateLimitedClient("ClauseMap test", delay=0, timeout=5, max_attempts=2, sleeper=pauses.append)
        with mock.patch("urllib.request.urlopen", side_effect=socket.timeout("timed out")):
            with self.assertRaises(socket.timeout):
                client.get("https://example.com/a")

    def test_a_damaged_cache_entry_is_fetched_again(self):
        class Response:
            headers = mock.Mock(get_content_type=lambda: "text/html")

            def __enter__(self):
                return self

            def __exit__(self, *exc):
                return False

            def read(self, size):
                return b"agreement text"

            def geturl(self):
                return "https://example.com/a"

        with tempfile.TemporaryDirectory() as directory:
            cache = VerifiedDownloadCache(Path(directory))
            url = "https://example.com/a"
            cache.store(url, b"old text", url, "text/html")
            body_path, _ = cache._paths(url)
            body_path.write_bytes(b"tampered")
            client = RateLimitedClient("ClauseMap test", delay=0, timeout=5, cache=cache, sleeper=lambda seconds: None)
            with mock.patch("urllib.request.urlopen", return_value=Response()):
                self.assertEqual(client.get(url).body, b"agreement text")
            self.assertEqual(cache.load(url).body, b"agreement text")
            self.assertEqual(sorted(path.suffix for path in Path(directory).iterdir()), [".bin", ".json"])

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
