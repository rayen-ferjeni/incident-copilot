# Redis arrêté
## Symptômes
- redis-cli ping ne répond pas, mais /health reste à 200
## Vérification
- docker compose ps -a : le service redis est Exited
## Réparation (après approbation)
- docker compose start redis
## Contrôle
- Vérifier que le symptôme a disparu et que /health répond 200
