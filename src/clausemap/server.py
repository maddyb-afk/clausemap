"""Local web workbench for ClauseMap.

A small standard-library HTTP server bound to the loopback interface. It holds the
user's input in memory, writes run outputs only under the Git-ignored `runs/`
directory, and exposes the same pipeline the command line uses. It is a single-user
local tool, not a hosted service: there is no authentication because nothing is
reachable from another machine, and requests from other origins are refused.
"""

import base64
import binascii
import io
import json
import re
import secrets
import sys
import tempfile
import threading
import time
import traceback
import webbrowser
import zipfile
from collections import Counter, OrderedDict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from . import __version__
from .index import IndexMissingError, _connect_existing, evidence_package, load_taxonomy
from .input import SUPPORTED_SUFFIXES, InputError, extract_input, extract_pasted_text
from .model import ModelError, describe_backends, resolve_backend
from .pipeline import (
    PRECEDENT_POLICIES, RUN_FILES, WHOLE_INPUT_LIMIT, PipelineError, chunk_input, complete,
    current_clause, input_sections, model_request, prepare_matter, project_paths, retrieve,
    retrieve_with_suggestions, run_matter,
)
from .retrieval import DEFAULT_POOL, MAX_POOL


DEFAULT_PORT = 8377
MAX_BODY_BYTES = 30 * 1024 * 1024
MAX_HELD_INPUTS = 12
MAX_HELD_MATTERS = 40
_MATTER_ID = re.compile(r"^m-\d{8}-\d{6}-[0-9a-f]{6}$")
_CONTENT_TYPES = {
    ".md": "text/markdown; charset=utf-8", ".json": "application/json; charset=utf-8",
    ".diff": "text/plain; charset=utf-8", ".txt": "text/plain; charset=utf-8",
}
USER_ERRORS = (PipelineError, InputError, ModelError, IndexMissingError)


class RequestError(Exception):
    def __init__(self, status, message):
        super().__init__(message)
        self.status = status
        self.message = message


class Workbench:
    """In-memory state for one local session."""

    def __init__(self, root, runs_dir=None):
        self.paths = project_paths(root)
        if runs_dir:
            self.paths["runs"] = Path(runs_dir).resolve()
        self.inputs = OrderedDict()
        self.matters = OrderedDict()
        self.lock = threading.Lock()

    # ------------------------------------------------------------------ metadata
    def meta(self):
        taxonomy, categories = load_taxonomy(self.paths["taxonomy"])
        coverage = {}
        if self.paths["coverage"].is_file():
            coverage = json.loads(self.paths["coverage"].read_text(encoding="utf-8"))
        index_ready = True
        corpus = {"documents": 0, "spans": 0, "agreement_types": []}
        try:
            connection = _connect_existing(self.paths["database"])
            corpus["documents"] = connection.execute("SELECT COUNT(*) FROM documents").fetchone()[0]
            corpus["spans"] = connection.execute("SELECT COUNT(*) FROM spans").fetchone()[0]
            corpus["agreement_types"] = [
                {"id": row[0], "documents": row[1]} for row in connection.execute(
                    "SELECT agreement_type, COUNT(*) FROM documents GROUP BY 1 ORDER BY 2 DESC")
            ]
            corpus["by_execution_status"] = {
                row[0]: row[1] for row in connection.execute(
                    "SELECT execution_status, COUNT(*) FROM documents GROUP BY 1 ORDER BY 2 DESC")
            }
            connection.close()
        except IndexMissingError:
            index_ready = False
        backends = describe_backends()
        try:
            default_backend = resolve_backend("auto")
        except ModelError:
            default_backend = ""
        return {
            "version": __version__,
            "index_ready": index_ready,
            "corpus": corpus,
            "taxonomy_version": taxonomy["taxonomy_version"],
            "categories": [
                {
                    "id": category["id"], "label": category["label"], "definition": category["definition"],
                    "candidate_spans": coverage.get("categories", {}).get(category["id"], {}).get("candidate_spans"),
                    "candidate_documents": coverage.get("categories", {}).get(category["id"], {}).get("candidate_documents"),
                }
                for category in categories.values()
            ],
            "precedent_policies": list(PRECEDENT_POLICIES),
            "backends": backends,
            "default_backend": default_backend,
            "supported_uploads": sorted(SUPPORTED_SUFFIXES),
            "whole_input_limit": WHOLE_INPUT_LIMIT,
            "default_pool": DEFAULT_POOL,
            "max_pool": MAX_POOL,
            "runs_dir": str(self.paths["runs"]),
            "example": self._example(),
        }

    def _example(self):
        """The repository's indicative demo matter, offered as a one-click example."""
        folder = self.paths["root"] / "demo" / "limitation-of-liability"
        try:
            prepared = json.loads((folder / "prepared-matter.json").read_text(encoding="utf-8"))
            text = (folder / "sample-agreement.txt").read_text(encoding="utf-8")
        except (OSError, json.JSONDecodeError):
            return None
        return {"text": text.strip(), "category_id": prepared["intake"]["category_id"], "intake": prepared["intake"]}

    # --------------------------------------------------------------------- input
    def extract(self, payload):
        if isinstance(payload.get("text"), str) and payload["text"].strip():
            extracted = extract_pasted_text(payload["text"])
        elif payload.get("data_base64") and payload.get("filename"):
            name = Path(str(payload["filename"])).name
            suffix = Path(name).suffix.casefold()
            if suffix not in SUPPORTED_SUFFIXES:
                raise InputError(f"Unsupported file type {suffix or '(none)'}; use .txt, .docx, or a text-based .pdf")
            try:
                data = base64.b64decode(payload["data_base64"], validate=True)
            except (binascii.Error, ValueError) as exc:
                raise InputError("The uploaded file could not be decoded.") from exc
            # Parsed in an isolated temporary directory that is removed immediately.
            with tempfile.TemporaryDirectory(prefix="clausemap-input-") as folder:
                path = Path(folder) / ("input" + suffix)
                path.write_bytes(data)
                extracted = extract_input(path)
            extracted["filename"] = name
        else:
            raise InputError("Paste the clause text or choose a file.")
        sections = input_sections(chunk_input(extracted, self.paths), extracted["canonical_text"])
        token = secrets.token_hex(8)
        with self.lock:
            self.inputs[token] = extracted
            while len(self.inputs) > MAX_HELD_INPUTS:
                self.inputs.popitem(last=False)
        tally = Counter(category for section in sections for category in section["categories"])
        return {
            "input_id": token,
            "filename": extracted["filename"],
            "input_format": extracted["input_format"],
            "characters": len(extracted["canonical_text"]),
            "warnings": extracted["warnings"],
            "whole_input_ok": len(extracted["canonical_text"].strip()) <= WHOLE_INPUT_LIMIT,
            "category_counts": dict(tally),
            "sections": sections,
        }

    # -------------------------------------------------------------------- matter
    def start_matter(self, payload):
        with self.lock:
            extracted = self.inputs.get(str(payload.get("input_id", "")))
        if not extracted:
            raise RequestError(404, "That input is no longer held in memory. Paste or upload it again.")
        category_id = str(payload.get("category_id", ""))
        intake = payload.get("intake") if isinstance(payload.get("intake"), dict) else {}
        intake = {key: str(value) for key, value in intake.items() if isinstance(value, (str, int, float))}
        selection = payload.get("selection")
        if selection is not None and not isinstance(selection, (dict, str)):
            raise RequestError(400, "Invalid clause selection.")
        prepared = prepare_matter(extracted, category_id, intake, self.paths, selection=selection)
        query = str(payload.get("query") or "")[:500]
        try:
            limit = int(payload.get("limit") or DEFAULT_POOL)
        except (TypeError, ValueError):
            limit = DEFAULT_POOL
        if payload.get("suggest_wordings") is True:
            pool = retrieve_with_suggestions(prepared, self.paths, query=query, limit=limit,
                                             backend=str(payload.get("backend") or "auto"))
        else:
            pool = retrieve(prepared, self.paths, query=query, limit=limit)
        matter_id = f"m-{time.strftime('%Y%m%d-%H%M%S')}-{secrets.token_hex(3)}"
        matter = {
            "matter_id": matter_id, "prepared": prepared, "pool": pool, "status": "ready",
            "result": None, "error": "", "started_at": None,
            "output_dir": self.paths["runs"] / matter_id,
        }
        with self.lock:
            self.matters[matter_id] = matter
            while len(self.matters) > MAX_HELD_MATTERS:
                self.matters.popitem(last=False)
        return self._matter_view(matter, include_pool=True)

    def _matter(self, matter_id):
        if not _MATTER_ID.match(matter_id or ""):
            raise RequestError(404, "Unknown matter.")
        with self.lock:
            matter = self.matters.get(matter_id)
        if not matter:
            raise RequestError(404, "That matter is no longer held in memory. Run the search again.")
        return matter

    def _matter_view(self, matter, include_pool=False):
        prepared = matter["prepared"]
        view = {
            "matter_id": matter["matter_id"],
            "status": matter["status"],
            "error": matter["error"],
            "elapsed_seconds": round(time.time() - matter["started_at"], 1) if matter["started_at"] else 0,
            "intake": prepared["intake"],
            "confirmation_required": prepared["confirmation_required"],
            "review_flags": prepared["review_flags"],
            "input": prepared["input"],
            "clause": current_clause(prepared),
            "result": matter["result"],
        }
        if include_pool:
            view["pool"] = matter["pool"]
        return view

    def matter_status(self, matter_id):
        return self._matter_view(self._matter(matter_id))

    def _selected_pool(self, matter, payload):
        """The retrieved pool narrowed to the candidates the user left ticked."""
        pool = matter["pool"]
        wanted = payload.get("span_ids")
        if not isinstance(wanted, list):
            return pool
        wanted = {str(item) for item in wanted}
        kept = [candidate for candidate in pool["candidates"] if candidate["span_id"] in wanted]
        if not kept:
            raise RequestError(400, "Tick at least one candidate passage to analyse.")
        return {**pool, "candidates": kept}

    def prompt(self, matter_id, payload):
        matter = self._matter(matter_id)
        request = model_request(matter["prepared"], self._selected_pool(matter, payload), self.paths)
        return {"prompt": request["prompt"], "characters": len(request["prompt"])}

    def analyse(self, matter_id, payload):
        matter = self._matter(matter_id)
        pool = self._selected_pool(matter, payload)
        model_request(matter["prepared"], pool, self.paths)  # fail fast on unconfirmed intake
        backend = resolve_backend(str(payload.get("backend") or "auto"))
        if not backend:
            raise ModelError("No model is connected. Use the paste-in route, or connect a model and restart.")
        model = str(payload.get("model") or "").strip() or None
        with self.lock:
            if matter["status"] == "running":
                raise RequestError(409, "Analysis is already running for this matter.")
            matter.update(status="running", error="", result=None, started_at=time.time())

        def work():
            try:
                result = run_matter(matter["prepared"], self.paths, matter["output_dir"], backend=backend, model=model, pool=pool)
                matter.update(result=result, status="done")
            except USER_ERRORS as exc:
                matter.update(error=str(exc), status="error")
            except Exception as exc:  # noqa: BLE001 - reported to the user, logged for the developer
                traceback.print_exc()
                matter.update(error=f"Unexpected failure: {exc}", status="error")

        threading.Thread(target=work, name=f"clausemap-{matter_id}", daemon=True).start()
        return self._matter_view(matter)

    def complete_manually(self, matter_id, payload):
        matter = self._matter(matter_id)
        reply = payload.get("reply")
        if not isinstance(reply, str) or not reply.strip():
            raise RequestError(400, "Paste the model's reply.")
        pool = self._selected_pool(matter, payload)
        result = complete(matter["prepared"], pool, reply, self.paths, matter["output_dir"])
        matter.update(result=result, status="done", error="")
        return self._matter_view(matter)

    # ------------------------------------------------------------------ evidence
    def evidence(self, span_id, neighbors):
        package = evidence_package(self.paths["database"], span_id, max(0, min(int(neighbors), 3)))
        if not package:
            raise RequestError(404, "Unknown span.")
        return package

    def run_file(self, matter_id, name):
        matter = self._matter(matter_id)
        if name not in RUN_FILES:
            raise RequestError(404, "Unknown file.")
        path = matter["output_dir"] / name
        if not path.is_file():
            raise RequestError(404, "That file has not been produced for this matter.")
        return path.read_bytes(), _CONTENT_TYPES.get(path.suffix, "application/octet-stream")

    def run_archive(self, matter_id):
        matter = self._matter(matter_id)
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
            for name in RUN_FILES:
                path = matter["output_dir"] / name
                if path.is_file():
                    archive.write(path, f"{matter_id}/{name}")
        return buffer.getvalue()


def _make_handler(workbench, index_path):
    class Handler(BaseHTTPRequestHandler):
        server_version = f"ClauseMap/{__version__}"
        protocol_version = "HTTP/1.1"

        def log_message(self, format, *args):  # noqa: A002 - signature fixed by the base class
            if "/api/matter/" in self.path and self.command == "GET":
                return  # status polling would flood the terminal
            sys.stderr.write("clausemap serve: " + (format % args) + "\n")

        # ------------------------------------------------------------ plumbing
        def _allowed_hosts(self):
            port = self.server.server_address[1]
            return {f"127.0.0.1:{port}", f"localhost:{port}", f"[::1]:{port}"}

        def _guard(self):
            """Refuse anything that is not this machine talking to this server."""
            if self.headers.get("Host", "") not in self._allowed_hosts():
                raise RequestError(403, "Requests must be addressed to localhost.")
            origin = self.headers.get("Origin")
            if origin and urlparse(origin).netloc not in self._allowed_hosts():
                raise RequestError(403, "Cross-origin requests are refused.")

        def _send(self, status, body, content_type, extra=None):
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            if status >= 400:
                # A refused request may leave an unread body on the socket.
                self.close_connection = True
                self.send_header("Connection", "close")
            for key, value in (extra or {}).items():
                self.send_header(key, value)
            self.end_headers()
            self.wfile.write(body)

        def _json(self, payload, status=200):
            self._send(status, json.dumps(payload, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

        def _body(self):
            if self.headers.get("X-ClauseMap-Request") != "1":
                raise RequestError(403, "Missing request marker.")
            if "application/json" not in self.headers.get("Content-Type", ""):
                raise RequestError(415, "Send JSON.")
            try:
                length = int(self.headers.get("Content-Length", "0"))
            except ValueError as exc:
                raise RequestError(400, "Bad Content-Length.") from exc
            if length < 0:
                raise RequestError(400, "Bad Content-Length.")
            if length > MAX_BODY_BYTES:
                raise RequestError(413, "That file is too large for the local workbench (30 MB limit).")
            try:
                payload = json.loads(self.rfile.read(length) or b"{}")
            except (json.JSONDecodeError, UnicodeDecodeError) as exc:
                raise RequestError(400, "The request body is not valid JSON.") from exc
            if not isinstance(payload, dict):
                raise RequestError(400, "The request body must be a JSON object.")
            return payload

        def _dispatch(self, action):
            try:
                self._guard()
                action()
            except RequestError as exc:
                self._json({"error": exc.message}, exc.status)
            except USER_ERRORS as exc:
                self._json({"error": str(exc)}, 400)
            except (ValueError, KeyError) as exc:
                self._json({"error": f"Invalid request: {exc}"}, 400)
            except Exception:  # noqa: BLE001 - never leak a traceback to the page
                traceback.print_exc()
                self._json({"error": "The workbench hit an unexpected error. See the terminal for details."}, 500)

        # -------------------------------------------------------------- routes
        def do_GET(self):  # noqa: N802 - name fixed by the base class
            self._dispatch(self._get)

        def do_POST(self):  # noqa: N802
            self._dispatch(self._post)

        def _get(self):
            url = urlparse(self.path)
            parts = [part for part in url.path.split("/") if part]
            if url.path in ("/", "/index.html"):
                self._send(200, index_path.read_bytes(), "text/html; charset=utf-8", {
                    "Content-Security-Policy": (
                        "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; "
                        "connect-src 'self'; img-src data:; base-uri 'none'; form-action 'none'; frame-ancestors 'none'"
                    ),
                })
            elif url.path == "/api/meta":
                self._json(workbench.meta())
            elif url.path == "/api/evidence":
                query = parse_qs(url.query)
                self._json(workbench.evidence(query.get("span_id", [""])[0], query.get("neighbors", ["1"])[0]))
            elif len(parts) == 3 and parts[:2] == ["api", "matter"]:
                self._json(workbench.matter_status(parts[2]))
            elif len(parts) == 4 and parts[0] == "runs" and parts[2] == "file":
                body, content_type = workbench.run_file(parts[1], parts[3])
                self._send(200, body, content_type, {"Content-Disposition": f'attachment; filename="{parts[3]}"'})
            elif len(parts) == 3 and parts[0] == "runs" and parts[2] == "archive.zip":
                self._send(200, workbench.run_archive(parts[1]), "application/zip",
                           {"Content-Disposition": f'attachment; filename="clausemap-{parts[1]}.zip"'})
            else:
                raise RequestError(404, "Not found.")

        def _post(self):
            url = urlparse(self.path)
            parts = [part for part in url.path.split("/") if part]
            payload = self._body()
            if url.path == "/api/extract":
                self._json(workbench.extract(payload))
            elif url.path == "/api/matter":
                self._json(workbench.start_matter(payload))
            elif len(parts) == 4 and parts[:2] == ["api", "matter"] and parts[3] == "prompt":
                self._json(workbench.prompt(parts[2], payload))
            elif len(parts) == 4 and parts[:2] == ["api", "matter"] and parts[3] == "analyse":
                self._json(workbench.analyse(parts[2], payload), 202)
            elif len(parts) == 4 and parts[:2] == ["api", "matter"] and parts[3] == "complete":
                self._json(workbench.complete_manually(parts[2], payload))
            else:
                raise RequestError(404, "Not found.")

    return Handler


def make_server(root, port=DEFAULT_PORT, runs_dir=None, host="127.0.0.1"):
    """Create (but do not start) the workbench server. `port=0` picks a free port."""
    index_path = Path(__file__).resolve().parent / "web" / "index.html"
    workbench = Workbench(root, runs_dir)
    server = ThreadingHTTPServer((host, port), _make_handler(workbench, index_path))
    server.daemon_threads = True
    server.workbench = workbench
    return server


def serve(root, port=DEFAULT_PORT, runs_dir=None, open_browser=True):
    try:
        server = make_server(root, port, runs_dir)
    except OSError as exc:
        raise PipelineError(f"Could not start the workbench on port {port}: {exc}. Try --port with another number.") from exc
    url = f"http://127.0.0.1:{server.server_address[1]}/"
    print(f"ClauseMap workbench running at {url}  (Ctrl+C to stop)", flush=True)
    print(f"Run files are written to {server.workbench.paths['runs']}", flush=True)
    if open_browser:
        threading.Timer(0.4, webbrowser.open, args=(url,)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.", flush=True)
    finally:
        server.server_close()
    return 0
