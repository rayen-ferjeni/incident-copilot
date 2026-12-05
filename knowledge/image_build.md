# Échec de construction de l'image
## Symptômes
- docker compose up --build échoue pendant dotnet publish
## Vérification
- Lire la première erreur de compilation dans la sortie
## Réparation (après approbation)
- Corriger le code ou le fichier csproj puis reconstruire
## Contrôle
- Vérifier que le symptôme a disparu et que /health répond 200
