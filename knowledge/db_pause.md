# Base de données gelée
## Symptômes
- /health répond 503 ou met trop de temps à répondre
- L'API signale des délais dépassés vers la base
## Vérification
- docker compose ps -a : le service db est "Paused"
## Réparation (après approbation)
- docker compose unpause db
## Contrôle
- /health répond 200