from pathlib import Path

# fichier : (titre, symptômes, vérification, réparation)
RUNBOOKS = {
    "nginx_stop": ("Nginx arrêté",
        "Aucune réponse sur le port 8091, alors que le port 8090 répond",
        "docker compose ps -a : le service nginx est Exited",
        "docker compose start nginx"),
    "nginx_config": ("Configuration Nginx invalide",
        "Nginx ne démarre pas ou redémarre en échec",
        "docker compose logs nginx --tail 20 : erreur [emerg]",
        "Corriger nginx.conf puis docker compose restart nginx"),
    "db_password": ("Mauvais mot de passe de la base",
        "/health répond 503, les logs disent password authentication failed",
        "Comparer DB_CONNECTION et POSTGRES_PASSWORD dans docker-compose.yml",
        "Corriger le mot de passe puis docker compose up -d api"),
    "db_host": ("Mauvaise adresse de la base",
        "/health répond 503, les logs disent que le nom d'hôte est introuvable",
        "Vérifier Host dans DB_CONNECTION : il doit être db",
        "Corriger Host puis docker compose up -d api"),
    "db_connections": ("Trop de connexions à la base",
        "/health répond 503, les logs disent too many clients already",
        "docker compose logs db --tail 20",
        "Fermer le programme qui ouvre trop de connexions, puis docker compose restart db"),
    "redis_stop": ("Redis arrêté",
        "redis-cli ping ne répond pas, mais /health reste à 200",
        "docker compose ps -a : le service redis est Exited",
        "docker compose start redis"),
    "disk_full": ("Disque plein",
        "Les logs disent no space left on device",
        "docker system df",
        "docker builder prune (ne jamais supprimer les volumes sans vérifier)"),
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