# Port déjà utilisé
## Symptômes
- docker compose up échoue avec port is already allocated
## Vérification
- netstat -ano pour trouver le programme qui occupe le port
## Réparation (après approbation)
- Arrêter ce programme ou changer le port publié
## Contrôle
- Vérifier que le symptôme a disparu et que /health répond 200
