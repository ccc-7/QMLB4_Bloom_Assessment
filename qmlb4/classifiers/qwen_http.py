"""OpenAI-compatible chat HTTP boundary; injectable transport, no SDK dependency."""
import json
import os
import time
from dataclasses import dataclass
from urllib.request import Request, build_opener, HTTPRedirectHandler
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit

class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def urlopen(request, *, timeout):
    # A redirect is an additional HTTP send; reject rather than silently follow it.
    return build_opener(_NoRedirect()).open(request, timeout=timeout)


@dataclass(frozen=True)
class QwenConfig:
    model: str
    endpoint: str
    timeout: float = 30
    retries: int = 1
    max_output_tokens: int = 512
    max_requests: int = 64
    max_reserved_tokens: int = 200000
    retry_delay: float = 1
    enable_thinking: bool | None = None

    def __post_init__(self):
        url = urlsplit(self.endpoint)
        if not self.model or url.scheme != "https" or not url.netloc or url.username or url.password or url.query or url.fragment:
            raise ValueError("Specify a model and HTTPS endpoint without credentials/query/fragment")
        if not 0 <= self.retries <= 5 or self.timeout <= 0 or self.retry_delay < 0:
            raise ValueError("Invalid timeout or bounded retry configuration")
        if min(self.max_output_tokens, self.max_requests, self.max_reserved_tokens) < 0:
            raise ValueError("Budgets must be nonnegative")

    @classmethod
    def from_env(cls):
        return cls(model=os.environ.get("QWEN_MODEL", ""), endpoint=os.environ.get("QWEN_ENDPOINT", ""),
            timeout=float(os.environ.get("QWEN_TIMEOUT", "30")),
            retries=int(os.environ.get("QWEN_RETRIES", "1")),
            max_output_tokens=int(os.environ.get("QWEN_MAX_OUTPUT_TOKENS", "512")),
            max_requests=int(os.environ.get("QWEN_MAX_REQUESTS", "64")),
            max_reserved_tokens=int(os.environ.get("QWEN_MAX_RESERVED_TOKENS", "200000")),
            retry_delay=float(os.environ.get("QWEN_RETRY_DELAY", "1")))

def serialize_payload(payload):
    return json.dumps(payload, ensure_ascii=False).encode("utf-8")


def build_payload(config, messages):
    payload = dict(model=config.model, messages=messages, temperature=0,
        max_tokens=config.max_output_tokens, response_format={"type":"json_object"})
    if config.enable_thinking is not None:
        payload["enable_thinking"] = config.enable_thinking
    return payload


def reservation_units(config, payload):
    return len(serialize_payload(payload)) + config.max_output_tokens + 256


def load_config(path):
    with open(path, encoding="utf-8") as handle:
        data = json.load(handle)
    return QwenConfig(**data["qwen_config"])


class HTTPTransport:
    def __call__(self, endpoint, payload, key, timeout):
        request = Request(endpoint, data=serialize_payload(payload),
            headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"})
        try:
            with urlopen(request, timeout=timeout) as response:
                return response.status, dict(response.headers), response.read().decode("utf-8")
        except HTTPError as exc:
            # Error body is parsed privately for usage metadata; never logged.
            return exc.code, {"x-request-id": exc.headers.get("x-request-id")} if exc.headers else {}, exc.read().decode("utf-8", errors="replace")

class QwenHTTPAdapter:
    def __init__(self, config, *, transport=None, allow_http=False, sleep=time.sleep):
        self.config = config
        if transport is None and not allow_http:
            raise ValueError("Real HTTP is disabled; inject a transport for offline tests")
        self.transport = transport if transport is not None else HTTPTransport()
        self.sleep = sleep
        self.requests = 0
        self.reserved_tokens = 0

    def request(self, messages):
        cfg = self.config
        payload = build_payload(cfg, messages)
        reservation = reservation_units(cfg, payload)
        attempts = []
        key = os.environ.get("QWEN_API_KEY", "")
        if not key:
            return None, attempts, "missing_api_key"
        for attempt in range(cfg.retries + 1):
            if self.requests >= cfg.max_requests or self.reserved_tokens + reservation > cfg.max_reserved_tokens:
                return None, attempts, "budget_exhausted"
            self.requests += 1
            self.reserved_tokens += reservation
            event = dict(attempt=attempt+1, requested_model=cfg.model, actual_model=None,
                         request_id=None, http_status=None,
                         request_settings={"temperature": payload["temperature"],
                             "max_tokens": payload["max_tokens"], "response_format": payload["response_format"],
                             "non_thinking_fields": {"enable_thinking": cfg.enable_thinking} if cfg.enable_thinking is not None else {}, "redirect_policy": "reject"},
                         server_non_thinking_confirmed=None, usage={"prompt_tokens": None,
                         "completion_tokens": None, "total_tokens": None}, reservation=reservation)
            attempts.append(event)
            try:
                status, headers, body = self.transport(cfg.endpoint, payload, key, cfg.timeout)
                event["http_status"] = status
                event["request_id"] = next((v for k,v in headers.items() if k.lower() == "x-request-id"), None)
                # Some providers supply usage even with an error; preserve supplied fields only.
                try:
                    metadata = json.loads(body)
                    if isinstance(metadata, dict):
                        event["actual_model"] = metadata.get("model")
                        event["request_id"] = event["request_id"] or metadata.get("id")
                        usage = metadata.get("usage") or {}
                        if isinstance(usage, dict):
                            for field in event["usage"]:
                                value = usage.get(field)
                                event["usage"][field] = value if type(value) is int and value >= 0 else None
                except (ValueError, TypeError):
                    pass
                if status == 200:
                    try:
                        data = json.loads(body)
                        event["actual_model"] = data.get("model")
                        event["request_id"] = event["request_id"] or data.get("id")
                        usage = data.get("usage") or {}
                        for field in event["usage"]:
                            value = usage.get(field)
                            event["usage"][field] = value if isinstance(value, int) and value >= 0 else None
                        content = data["choices"][0]["message"]["content"]
                        if not isinstance(content, str):
                            raise ValueError()
                    except (ValueError, KeyError, IndexError, TypeError, AttributeError):
                        event["status"] = "invalid_envelope"
                        return None, attempts, "invalid_envelope"
                    event["status"] = "received"
                    return content, attempts, None
                transient = status in (408, 429, 500, 502, 503, 504)
                event["status"] = f"http_{status}"
            except (TimeoutError, URLError, ConnectionError):
                transient = True
                event["status"] = "transport_transient"
            except Exception:
                event["status"] = "transport_failed"
                return None, attempts, "transport_failed"
            if not transient or attempt == cfg.retries:
                return None, attempts, event["status"]
            self.sleep(min(cfg.retry_delay * 2**attempt, 30))
        raise AssertionError("unreachable")
