# API déconnectée du réseau de la base
## Symptômes
- db et api sont running mais l'API ne peut pas joindre db
## Vérification
- docker network inspect : vérifier que les deux conteneurs sont présents
## Réparation (après approbation)
- docker compose up -d --force-recreate api
## Contrôle
- Vérifier que le symptôme a disparu et que /health répond 200
