"""Small, typed-enough REST surface for the calls used by this example."""
import os
import time
from types import SimpleNamespace
import requests

BASE_URL = "https://api.infrai.cc"


class InfraiError(RuntimeError):
    pass


def _request(method: str, path: str, payload=None):
    headers = {"Authorization": f"Bearer {os.environ['INFRAI_API_KEY']}"}
    for attempt in range(4):
        response = requests.request(method=method, url=f"{BASE_URL}{path}", json=payload, headers=headers, timeout=30)
        envelope = response.json()
        if not envelope.get("ok"):
            error = envelope.get("error") or {}
            if response.status_code == 429 and attempt < 3:
                delay = float(response.headers.get("Retry-After", 2 ** attempt))
                time.sleep(delay)
                continue
            raise InfraiError(error.get("code", "REQUEST_REJECTED"))
        return envelope.get("data") or {}
    raise InfraiError("REQUEST_REJECTED")


cron = SimpleNamespace(
    create=lambda **body: _request("POST", "/v1/cron/create", body),
    delete=lambda job_id: _request("DELETE", f"/v1/cron/delete/{job_id}"),
)
queue = SimpleNamespace(
    publish=lambda **body: _request("POST", "/v1/queue/publish", body),
    consume=lambda **body: _request("POST", "/v1/queue/consume", body),
    ack=lambda **body: _request("POST", "/v1/queue/ack", body),
)
