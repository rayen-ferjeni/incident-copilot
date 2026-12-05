# Mauvaise destination dans Nginx
## Symptômes
- Port 8090 répond 200 mais port 8091 répond 502, tous les services sont running
## Vérification
- Vérifier proxy_pass dans nginx.conf et les logs nginx
## Réparation (après approbation)
- Corriger proxy_pass puis docker compose restart nginx
## Contrôle
- Vérifier que le symptôme a disparu et que /health répond 200
