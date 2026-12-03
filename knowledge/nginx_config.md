# Configuration Nginx invalide
## Symptômes
- Nginx ne démarre pas ou redémarre en échec
## Vérification
- docker compose logs nginx --tail 20 : erreur [emerg]
## Réparation (après approbation)
- Corriger nginx.conf puis docker compose restart nginx
## Contrôle
- Vérifier que le symptôme a disparu et que /health répond 200
