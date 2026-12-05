# Verrous dans la base
## Symptômes
- Certaines écritures restent bloquées alors que les lectures simples marchent
## Vérification
- Consulter pg_locks et pg_stat_activity
## Réparation (après approbation)
- Terminer la transaction qui bloque après vérification
## Contrôle
- Vérifier que le symptôme a disparu et que /health répond 200
