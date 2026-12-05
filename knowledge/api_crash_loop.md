# API qui redémarre en boucle
## Symptômes
- Nginx répond 502 par intermittence, le conteneur api est Restarting
## Vérification
- docker compose logs api --tail 50 : chercher l'exception au démarrage
## Réparation (après approbation)
- Corriger la cause puis docker compose up -d --build api
## Contrôle
- Vérifier que le symptôme a disparu et que /health répond 200
