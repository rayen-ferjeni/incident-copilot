# Disque plein
## Symptômes
- Les logs disent no space left on device
## Vérification
- docker system df
## Réparation (après approbation)
- docker builder prune (ne jamais supprimer les volumes sans vérifier)
## Contrôle
- Vérifier que le symptôme a disparu et que /health répond 200
