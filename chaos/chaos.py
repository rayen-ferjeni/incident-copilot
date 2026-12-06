import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

TARGET = Path(__file__).resolve().parent.parent / "target"
URL = "http://localhost:8091/health"

# nom de la panne : (commande qui casse, commande qui répare)
SCENARIOS = {
    "db_stop": (["stop", "db"], ["start", "db"]),
    "db_pause": (["pause", "db"], ["unpause", "db"]),
    "api_stop": (["stop", "api"], ["start", "api"]),
    "nginx_stop": (["stop", "nginx"], ["start", "nginx"]),
    "redis_stop": (["stop", "redis"], ["start", "redis"]),
}


def compose(args):
    subprocess.run(["docker", "compose", *args], cwd=TARGET, check=True)


def health():
    try:
        with urllib.request.urlopen(URL, timeout=10) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except OSError:
        return 0  


def wait_healthy(seconds=60):
    end = time.time() + seconds
    while time.time() < end:
        if health() == 200:
            return True
        time.sleep(2)
    return False


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("break", "fix") or sys.argv[2] not in SCENARIOS:
        sys.exit(f"Usage: python chaos/chaos.py break|fix {'|'.join(SCENARIOS)}")

    action, name = sys.argv[1], sys.argv[2]
    break_cmd, fix_cmd = SCENARIOS[name]

    if action == "break":
        compose(break_cmd)
        print("Panne lancée. Code HTTP :", health())
    else:
        compose(fix_cmd)
        print("Service rétabli" if wait_healthy() else "Toujours en panne")