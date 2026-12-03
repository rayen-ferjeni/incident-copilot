# Trop de connexions à la base
## Symptômes
- /health répond 503, les logs disent too many clients already
## Vérification
- docker compose logs db --tail 20
## Réparation (après approbation)
- Fermer le programme qui ouvre trop de connexions, puis docker compose restart db
## Contrôle
- Vérifier que le symptôme a disparu et que /health répond 200
