import json
import os
import urllib.request

BASE = os.getenv("COPILOT_API", "http://localhost:5080")


def _send(method: str, path: str, body: dict | None = None):
    data = json.dumps(body).encode() if body is not None else None
    request = urllib.request.Request(
        BASE + path, data=data, method=method,
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=10) as response:
        return json.loads(response.read())


def create_incident(title: str) -> str:
    return _send("POST", "/api/incidents", {"title": title[:200]})["id"]


def set_status(incident_id: str, status: str) -> None:
    _send("PUT", f"/api/incidents/{incident_id}/status", {"status": status})