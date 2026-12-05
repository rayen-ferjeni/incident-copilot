# API à court de mémoire
## Symptômes
- Le conteneur api s'arrête avec le code 137 ou OOMKilled vaut true
## Vérification
- docker inspect sur le conteneur api et docker stats
## Réparation (après approbation)
- Chercher la fuite mémoire ou augmenter la limite
## Contrôle
- Vérifier que le symptôme a disparu et que /health répond 200
