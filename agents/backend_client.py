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

def create_incident(title, diagnosis=None, evidence=None):
    body = {
        "title": title[:200],
        "diagnosis": diagnosis,
        "evidence": evidence[:1000] if evidence else None,
    }
    return _send("POST", "/api/incidents", body)["id"]


def set_status(incident_id, status, result=None):
    body = {"status": status, "result": result[:1000] if result else None}
    _send("PUT", f"/api/incidents/{incident_id}/status", body)