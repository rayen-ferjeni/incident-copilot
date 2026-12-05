# Base de données lente
## Symptômes
- /health répond 200 mais les requêtes sont très lentes
## Vérification
- Consulter pg_stat_activity pour trouver les requêtes longues
## Réparation (après approbation)
- Identifier la requête fautive et l'arrêter avec pg_cancel_backend
## Contrôle
- Vérifier que le symptôme a disparu et que /health répond 200
