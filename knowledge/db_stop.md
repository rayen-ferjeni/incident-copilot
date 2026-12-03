# Base de données arrêtée
## Symptômes
- /health répond 503
- Les logs de l'API signalent que la base est inaccessible
## Vérification
- docker compose ps -a : le service db est "Exited"
## Réparation (après approbation)
- docker compose start db
## Contrôle
- /health répond 200