import re
import subprocess
import urllib.error
import urllib.request
from pathlib import Path
from typing import Literal

from mcp.server import MCPServer

TARGET = Path(__file__).resolve().parent.parent / "target"
Service = Literal["api", "db", "redis", "nginx"]
Incident = Literal["db_stop", "db_pause", "api_stop", "nginx_stop", "redis_stop"]
FIXES: dict[str, list[str]] = {
    "db_stop": ["start", "db"],
    "db_pause": ["unpause", "db"],
    "api_stop": ["start", "api"],
    "nginx_stop": ["start", "nginx"],
    "redis_stop": ["start", "redis"],
}

mcp = MCPServer("incident-tools")


def compose(*args: str) -> str:
    result = subprocess.run(
        ["docker", "compose", *args], cwd=TARGET, capture_output=True,
        text=True, encoding="utf-8", errors="replace", timeout=60,
        stdin=subprocess.DEVNULL,
    )
    return result.stdout if result.returncode == 0 else f"ERREUR: {result.stderr}"


@mcp.tool()
def service_status() -> str:
    """État de tous les services de l'application cible."""
    return compose("ps", "-a", "--format", "{{.Service}}: {{.State}}")


@mcp.tool()
def service_logs(service: Service) -> str:
    """Dernières lignes de logs d'un service."""
    logs = compose("logs", service, "--tail", "20", "--no-color")
    return re.sub(r"(?i)(password=)[^;\s\"']+", r"\1***", logs)[-3000:]


@mcp.tool()
def check_health() -> str:
    """Code HTTP de /health via l'API (8090) et Nginx (8091). 0 = aucune réponse."""
    codes = []
    for name, port in (("api", 8090), ("nginx", 8091)):
        try:
            with urllib.request.urlopen(f"http://localhost:{port}/health", timeout=8) as r:
                code = r.status
        except urllib.error.HTTPError as e:
            code = e.code
        except OSError:
            code = 0
        codes.append(f"{name}: {code}")
    return "\n".join(codes)


@mcp.tool()
def apply_fix(incident: Incident) -> str:
    """Applique la réparation prévue pour un incident connu.
    À appeler UNIQUEMENT après l'approbation explicite d'un humain."""
    command = FIXES[incident]
    result = compose(*command)
    if result.startswith("ERREUR"):
        return result
    return "Exécuté : docker compose " + " ".join(command)


if __name__ == "__main__":
    mcp.run()