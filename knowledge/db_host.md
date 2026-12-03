# Mauvaise adresse de la base
## Symptômes
- /health répond 503, les logs disent que le nom d'hôte est introuvable
## Vérification
- Vérifier Host dans DB_CONNECTION : il doit être db
## Réparation (après approbation)
- Corriger Host puis docker compose up -d api
## Contrôle
- Vérifier que le symptôme a disparu et que /health répond 200
