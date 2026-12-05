# Variable DB_CONNECTION absente
## Symptômes
- /health répond 503 et la chaîne de connexion est vide
## Vérification
- docker compose config : vérifier environment du service api
## Réparation (après approbation)
- Remettre la variable puis docker compose up -d api
## Contrôle
- Vérifier que le symptôme a disparu et que /health répond 200
