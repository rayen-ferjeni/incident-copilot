from pathlib import Path

# fichier : (titre, symptômes, vérification, réparation)
RUNBOOKS = {
    "db_slow": ("Base de données lente",
        "/health répond 200 mais les requêtes sont très lentes",
        "Consulter pg_stat_activity pour trouver les requêtes longues",
        "Identifier la requête fautive et l'arrêter avec pg_cancel_backend"),
    "db_locks": ("Verrous dans la base",
        "Certaines écritures restent bloquées alors que les lectures simples marchent",
        "Consulter pg_locks et pg_stat_activity",
        "Terminer la transaction qui bloque après vérification"),
    "db_missing": ("Base de données inexistante",
        "/health répond 503, les logs disent database does not exist",
        "Comparer Database dans DB_CONNECTION avec la liste des bases",
        "Corriger le nom puis recréer le conteneur api"),
    "api_crash_loop": ("API qui redémarre en boucle",
        "Nginx répond 502 par intermittence, le conteneur api est Restarting",
        "docker compose logs api --tail 50 : chercher l'exception au démarrage",
        "Corriger la cause puis docker compose up -d --build api"),
    "api_memory": ("API à court de mémoire",
        "Le conteneur api s'arrête avec le code 137 ou OOMKilled vaut true",
        "docker inspect sur le conteneur api et docker stats",
        "Chercher la fuite mémoire ou augmenter la limite"),
    "api_env_missing": ("Variable DB_CONNECTION absente",
        "/health répond 503 et la chaîne de connexion est vide",
        "docker compose config : vérifier environment du service api",
        "Remettre la variable puis docker compose up -d api"),
    "port_conflict": ("Port déjà utilisé",
        "docker compose up échoue avec port is already allocated",
        "netstat -ano pour trouver le programme qui occupe le port",
        "Arrêter ce programme ou changer le port publié"),
    "nginx_upstream": ("Mauvaise destination dans Nginx",
        "Port 8090 répond 200 mais port 8091 répond 502, tous les services sont running",
        "Vérifier proxy_pass dans nginx.conf et les logs nginx",
        "Corriger proxy_pass puis docker compose restart nginx"),
    "network_db": ("API déconnectée du réseau de la base",
        "db et api sont running mais l'API ne peut pas joindre db",
        "docker network inspect : vérifier que les deux conteneurs sont présents",
        "docker compose up -d --force-recreate api"),
    "image_build": ("Échec de construction de l'image",
        "docker compose up --build échoue pendant dotnet publish",
        "Lire la première erreur de compilation dans la sortie",
        "Corriger le code ou le fichier csproj puis reconstruire"),
}

folder = Path(__file__).parent

for name, (title, symptoms, check, fix) in RUNBOOKS.items():
    text = f"""# {title}
## Symptômes
- {symptoms}
## Vérification
- {check}
## Réparation (après approbation)
- {fix}
## Contrôle
- Vérifier que le symptôme a disparu et que /health répond 200
"""
    (folder / f"{name}.md").write_text(text, encoding="utf-8")
    print("Créé :", name)
        