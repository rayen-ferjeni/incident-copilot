# API arrêtée
## Symptômes
- Nginx répond 502 ou 504
## Vérification
- docker compose ps -a : le service api est "Exited"
- docker compose logs nginx --tail 20
## Réparation (après approbation)
- docker compose start api
## Contrôle
- /health répond 200