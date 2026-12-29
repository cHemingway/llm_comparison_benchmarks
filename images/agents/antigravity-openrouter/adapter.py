"""Let Antigravity CLI use OpenRouter's Gemini endpoint with working images and web search.

Antigravity runs in its normal Gemini API key mode and talks to this local server, which passes everything
on to OpenRouter unchanged except for:
- Images and PDFs in tool results. OpenRouter drops them inside a functionResponse, so they go in a user turn
  after it. Of a PDF, only the pages asked for are sent.
- search_web. OpenRouter ignores Gemini's googleSearch tool, so the request goes to its web plugin, which
  runs the same Google search.
- The model name, so that subagents use the chosen model too.
- The ": OPENROUTER PROCESSING" comments sent to keep slow replies open. Antigravity stops with an error on them.
It adds a line per call to /logs/agent/openrouter-usage.jsonl with the tokens and the cost charged.
"""

import base64
import functools
import gzip
import http.client
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PORT = 8377
API = "https://openrouter.ai/api"
MODEL = sys.argv[1]
USAGE_LOG = "/logs/agent/openrouter-usage.jsonl"
CALL = re.compile(r"/v1(?:beta|alpha)?/models/.+:(generateContent|streamGenerateContent)$")


def log(kind: str, prompt=0, cached=0, output=0, cost=None) -> None:
    line = {"time": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "kind": kind, "input_tokens": prompt or 0,
            "cached_tokens": cached or 0, "output_tokens": output or 0, "cost_usd": cost}
    try:
        with open(USAGE_LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps(line) + "\n")
    except OSError:
        pass


def log_usage(usage: dict) -> None:
    output = (usage.get("candidatesTokenCount") or 0) + (usage.get("thoughtsTokenCount") or 0)
    log("model", usage.get("promptTokenCount"), usage.get("cachedContentTokenCount"), output, usage.get("cost"))


@functools.lru_cache(maxsize=64)  # every call repeats the whole conversation
def pdf_pages(data: str, first: int, last: int, layers: tuple[str, ...]) -> list[dict]:
    """Only the pages asked for, as pictures and text. OpenRouter would send the whole file each time."""
    with tempfile.TemporaryDirectory() as folder:
        source = Path(folder) / "in.pdf"
        source.write_bytes(base64.b64decode(data))
        pages = ["-f", str(first), "-l", str(last)]
        subprocess.run(["pdftoppm", *pages, "-scale-to", "1600", "-jpeg", source, Path(folder) / "page"], check=True)
        parts = []
        for image in sorted(Path(folder).glob("page*.jpg")):
            number = int(image.stem.rpartition("-")[2])
            parts += [{"text": f"Page {number}:"},
                      {"inlineData": {"mimeType": "image/jpeg", "data": base64.b64encode(image.read_bytes()).decode()}}]
        if not layers or any("TEXT" in layer for layer in layers):
            text = subprocess.run(["pdftotext", "-layout", *pages, source, "-"], capture_output=True, check=True).stdout
            if text.strip():
                parts.append({"text": "Text layer of these pages:\n" + text.decode("utf-8", "replace")})
        return parts


def media_parts(part: dict) -> list[dict]:
    data = part.get("inlineData") or {}
    wanted = part.get("documentMetadata") or {}
    if data.get("mimeType") != "application/pdf" or not shutil.which("pdftoppm"):
        return [{"inlineData": data}] if data else []
    first = wanted.get("startPage") or 1
    last = min(wanted.get("endPage") or first + 9, first + 19)
    try:
        return pdf_pages(data["data"], first, last, tuple(wanted.get("contentLayers") or ()))
    except (subprocess.CalledProcessError, ValueError) as error:
        return [{"text": f"The PDF could not be shown: {error}"}]


def move_media(body: dict) -> None:
    contents = []
    for content in body.get("contents") or []:
        contents.append(content)
        moved = []
        for part in content.get("parts") or []:
            response = part.get("functionResponse") or {}
            if media := response.pop("parts", None):
                moved.append({"text": f"[Shown by the {response.get('name')} call {response.get('id', '')}]"})
                moved += [new for item in media for new in media_parts(item)]
        if moved:  # tool results come in a "model" turn, where images would be dropped too
            contents.append({"role": "user", "parts": moved})
    body["contents"] = contents


def wants_search(body: dict) -> bool:
    return any("googleSearch" in tool or "google_search" in tool for tool in body.get("tools") or [])


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.0"  # a response ends when the connection closes, which keeps streaming simple

    def log_message(self, *args) -> None:
        pass

    def open(self, path: str, body: dict | None):
        key = self.headers.get("x-goog-api-key") or (self.headers.get("authorization") or "").removeprefix("Bearer ")
        headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
        data = None if body is None else json.dumps(body).encode()
        return urllib.request.urlopen(urllib.request.Request(API + path, data, headers), timeout=900)

    def reply(self, status: int, kind: str, data: bytes = b"") -> None:
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.end_headers()
        self.wfile.write(data)

    def handle_request(self, body: dict | None) -> None:
        path, _, query = self.path.partition("?")
        try:
            call = CALL.search(path)
            if call and body is not None:
                if wants_search(body):
                    return self.search(body, call[1] == "streamGenerateContent")
                move_media(body)
                path = f"/v1beta/models/{MODEL}:{call[1]}"
            self.relay(self.open(path + (f"?{query}" if query else ""), body))
        except urllib.error.HTTPError as error:
            self.reply(error.code, error.headers.get("Content-Type", "application/json"), error.read())
        except (urllib.error.URLError, TimeoutError) as error:
            self.reply(503, "application/json", json.dumps(
                {"error": {"code": 503, "status": "UNAVAILABLE", "message": str(error)}}).encode())

    def relay(self, response) -> None:
        kind = response.headers.get("Content-Type", "application/json")
        if "event-stream" not in kind:
            data = response.read()
            self.reply(response.status, kind, data)
            try:
                log_usage(json.loads(data)["usageMetadata"])
            except (ValueError, KeyError, TypeError):
                pass
            return
        usage, started = None, False
        try:
            for line in response:
                if not line.startswith(b"data:"):  # comments and blank lines
                    continue
                try:
                    chunk = json.loads(line[5:])
                except ValueError:
                    chunk = {}
                if not started:  # an error before any output can still be sent as one, which Antigravity retries
                    if error := chunk.get("error"):
                        code = error.get("code")
                        code = code if isinstance(code, int) and 400 <= code < 600 else 503
                        return self.reply(code, "application/json", json.dumps({"error": error}).encode())
                    self.reply(response.status, kind)
                    started = True
                usage = chunk.get("usageMetadata") or usage
                self.wfile.write(line.rstrip(b"\r\n") + b"\n\n")
                self.wfile.flush()
            if not started:
                raise http.client.HTTPException("empty reply")
        except (OSError, http.client.HTTPException) as error:
            print(f"stream stopped: {error!r}", file=sys.stderr, flush=True)
            if not started:
                raise urllib.error.URLError(error) from error
        finally:
            if usage:
                log_usage(usage)

    def search(self, body: dict, stream: bool) -> None:
        def text(content: dict) -> str:
            return "\n".join(p["text"] for p in content.get("parts") or [] if p.get("text"))

        system = body.get("systemInstruction") or body.get("system_instruction") or {}
        messages = [{"role": "system", "content": text(system)}] if text(system) else []
        messages += [{"role": "assistant" if c.get("role") == "model" else "user", "content": text(c)}
                     for c in body.get("contents") or [] if text(c)]
        with self.open("/v1/chat/completions", {"model": MODEL, "messages": messages, "reasoning": {"effort": "low"},
                                                "plugins": [{"id": "web", "engine": "native"}]}) as response:
            answer = json.load(response)
        usage, message = answer.get("usage") or {}, answer["choices"][0]["message"]
        prompt, output = usage.get("prompt_tokens") or 0, usage.get("completion_tokens") or 0
        log("search", prompt, (usage.get("prompt_tokens_details") or {}).get("cached_tokens"), output, usage.get("cost"))
        cited = [a["url_citation"] for a in message.get("annotations") or [] if a.get("url_citation")]
        result = {
            "candidates": [{
                "index": 0, "finishReason": "STOP",
                "content": {"role": "model", "parts": [{"text": message.get("content") or "No results."}]},
                "groundingMetadata": {"groundingChunks": [
                    {"web": {"uri": c.get("url", ""), "title": c.get("title") or c.get("url", "")}} for c in cited]},
            }],
            "usageMetadata": {"promptTokenCount": prompt, "candidatesTokenCount": output, "totalTokenCount": prompt + output},
        }
        data = json.dumps(result).encode()
        if stream:
            self.reply(200, "text/event-stream", b"data: " + data + b"\n\n")
        else:
            self.reply(200, "application/json", data)

    def do_GET(self) -> None:
        self.handle_request(None)

    def do_POST(self) -> None:
        data = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        if self.headers.get("Content-Encoding") == "gzip":
            data = gzip.decompress(data)
        self.handle_request(json.loads(data) if data else {})


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
