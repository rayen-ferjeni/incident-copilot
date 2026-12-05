from hybrid import hybrid_search
from query import search

TESTS = [
    ("le conteneur db est Exited", "db_stop"),
    ("le service db est en pause", "db_pause"),
    ("password authentication failed", "db_password"),
    ("no space left on device", "disk_full"),
    ("too many clients already", "db_connections"),
    ("port is already allocated", "port_conflict"),
    ("le conteneur api s'arrête avec le code 137", "api_memory"),
    ("8090 répond 200 mais 8091 répond 502", "nginx_upstream"),
    ("les écritures restent bloquées", "db_locks"),
    ("database does not exist", "db_missing"),
]


def evaluate(label, method):
    first = top3 = 0
    for question, expected in TESTS:
        names = method(question)
        first += names[0] == expected
        top3 += expected in names
        if names[0] != expected:
            print(f"  raté : {question} -> {names[0]} (attendu {expected})")
    print(f"{label} : hit@1 = {first}/{len(TESTS)}, hit@3 = {top3}/{len(TESTS)}\n")


if __name__ == "__main__":
    evaluate("Vectorielle", lambda q: [n for n, _ in search(q)])
    evaluate("Hybride", hybrid_search)