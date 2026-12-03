# Nginx arrêté
## Symptômes
- Aucune réponse sur le port 8091, alors que le port 8090 répond
## Vérification
- docker compose ps -a : le service nginx est Exited
## Réparation (après approbation)
- docker compose start nginx
## Contrôle
- Vérifier que le symptôme a disparu et que /health répond 200
