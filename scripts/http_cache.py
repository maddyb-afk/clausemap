"""Dependency-free verified caching and rate-limited HTTP retrieval."""

import hashlib
import json
import os
import socket
import time
import uuid
import urllib.error
import urllib.request
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Optional


TRANSIENT_HTTP_CODES = {429, 500, 502, 503, 504}


def utc_now():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


@dataclass(frozen=True)
class CachedResponse:
    body: bytes
    final_url: str
    content_type: str
    sha256: str
    cache_status: str


class VerifiedDownloadCache:
    """Store raw responses with sidecar hashes and reject corrupted entries."""

    def __init__(self, directory: Path):
        self.directory = Path(directory)

    @staticmethod
    def key(url: str) -> str:
        return hashlib.sha256(url.encode("utf-8")).hexdigest()

    def _paths(self, url: str):
        key = self.key(url)
        return self.directory / f"{key}.bin", self.directory / f"{key}.json"

    def load(self, url: str) -> Optional[CachedResponse]:
        body_path, metadata_path = self._paths(url)
        if not body_path.exists() and not metadata_path.exists():
            return None
        if not body_path.is_file() or not metadata_path.is_file():
            raise ValueError(f"incomplete cache entry for {url}")
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        if metadata.get("request_url") != url:
            raise ValueError(f"cache URL mismatch for {url}")
        body = body_path.read_bytes()
        digest = hashlib.sha256(body).hexdigest()
        if digest != metadata.get("sha256"):
            raise ValueError(f"cached response hash mismatch for {url}")
        return CachedResponse(
            body=body,
            final_url=metadata.get("final_url") or url,
            content_type=metadata.get("content_type") or "application/octet-stream",
            sha256=digest,
            cache_status="verified_cache_hit",
        )

    def store(self, url: str, body: bytes, final_url: str, content_type: str) -> CachedResponse:
        self.directory.mkdir(parents=True, exist_ok=True)
        body_path, metadata_path = self._paths(url)
        digest = hashlib.sha256(body).hexdigest()
        # Several processes may store the same URL at once; each writes its own files.
        token = uuid.uuid4().hex
        body_temporary = body_path.with_name(f"{body_path.name}.{token}.tmp")
        metadata_temporary = metadata_path.with_name(f"{metadata_path.name}.{token}.tmp")
        body_temporary.write_bytes(body)
        metadata_temporary.write_text(json.dumps({
            "schema_version": "1.0.0",
            "request_url": url,
            "final_url": final_url,
            "content_type": content_type,
            "sha256": digest,
            "retrieved_at": utc_now(),
        }, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        os.replace(body_temporary, body_path)
        os.replace(metadata_temporary, metadata_path)
        # Re-read the entry so every returned cached download has passed verification.
        verified = self.load(url)
        assert verified is not None
        return CachedResponse(
            body=verified.body,
            final_url=verified.final_url,
            content_type=verified.content_type,
            sha256=verified.sha256,
            cache_status="verified_cache_write",
        )


class RateLimitedClient:
    """Use one throttle for all network requests made through this client."""

    def __init__(
        self,
        user_agent: str,
        delay: float,
        timeout: int,
        cache: Optional[VerifiedDownloadCache] = None,
        max_attempts: int = 4,
        max_bytes: int = 10_000_000,
        refresh_cache: bool = False,
        sleeper: Callable[[float], None] = time.sleep,
        offline: bool = False,
    ):
        if delay < 0:
            raise ValueError("delay cannot be negative")
        self.user_agent = user_agent
        self.delay = delay
        self.timeout = timeout
        self.cache = cache
        self.max_attempts = max_attempts
        self.max_bytes = max_bytes
        self.refresh_cache = refresh_cache
        self.sleeper = sleeper
        self.offline = offline
        self.last_request_at = 0.0

    def get(self, url: str, accept: str = "text/html,application/xhtml+xml,text/plain;q=0.9") -> CachedResponse:
        if self.cache and not self.refresh_cache:
            try:
                cached = self.cache.load(url)
            except ValueError:
                cached = None  # incomplete or damaged entry: never used, fetched again
            if cached:
                return cached
        if self.offline:
            raise LookupError(f"not in the verified download cache (offline mode): {url}")
        for attempt in range(self.max_attempts):
            remaining = self.delay - (time.monotonic() - self.last_request_at)
            if remaining > 0:
                self.sleeper(remaining)
            self.last_request_at = time.monotonic()
            try:
                request = urllib.request.Request(
                    url,
                    headers={"User-Agent": self.user_agent, "Accept-Encoding": "identity", "Accept": accept},
                )
                with urllib.request.urlopen(request, timeout=self.timeout) as response:
                    body = response.read(self.max_bytes + 1)
                    if len(body) > self.max_bytes:
                        raise ValueError(f"response exceeds the {self.max_bytes:,}-byte safety limit")
                    final_url = response.geturl()
                    content_type = response.headers.get_content_type()
                if self.cache:
                    return self.cache.store(url, body, final_url, content_type)
                return CachedResponse(
                    body=body,
                    final_url=final_url,
                    content_type=content_type,
                    sha256=hashlib.sha256(body).hexdigest(),
                    cache_status="not_cached",
                )
            except urllib.error.HTTPError as exc:
                if exc.code not in TRANSIENT_HTTP_CODES or attempt + 1 >= self.max_attempts:
                    raise
                retry_after = exc.headers.get("Retry-After") if exc.headers else None
                wait = float(retry_after) if retry_after and retry_after.isdigit() else 2 ** attempt
                self.sleeper(min(wait, 30.0))
            except (urllib.error.URLError, TimeoutError, socket.timeout, ConnectionError):
                # A server that stops answering part-way raises socket.timeout, which
                # before Python 3.10 is not a TimeoutError and must be named itself.
                if attempt + 1 >= self.max_attempts:
                    raise
                self.sleeper(min(2 ** attempt, 30.0))
        raise RuntimeError("unreachable retry state")
