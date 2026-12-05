# Base de données inexistante
## Symptômes
- /health répond 503, les logs disent database does not exist
## Vérification
- Comparer Database dans DB_CONNECTION avec la liste des bases
## Réparation (après approbation)
- Corriger le nom puis recréer le conteneur api
## Contrôle
- Vérifier que le symptôme a disparu et que /health répond 200
