# Mauvais mot de passe de la base
## Symptômes
- /health répond 503, les logs disent password authentication failed
## Vérification
- Comparer DB_CONNECTION et POSTGRES_PASSWORD dans docker-compose.yml
## Réparation (après approbation)
- Corriger le mot de passe puis docker compose up -d api
## Contrôle
- Vérifier que le symptôme a disparu et que /health répond 200
