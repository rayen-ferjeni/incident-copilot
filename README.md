# Incident Copilot

Copilote d'incidents DevOps : un workflow agentique avec RAG et humain dans la boucle.

Quand un service tombe, le copilote observe l'infrastructure Docker, retrouve la bonne procédure dans une base de runbooks, propose un diagnostic **avec preuves**, puis **demande l'approbation d'un humain** avant de réparer. Après la réparation, il revérifie la santé du système avant de déclarer l'incident résolu.

![Capture de l'interface](docs/screenshot.png)

## Ce que fait le projet

- **Observe** l'application cible (état des conteneurs, santé HTTP, logs) par des outils MCP en lecture seule.
- **Retrouve** la procédure adaptée par recherche hybride (vecteurs pgvector + plein texte PostgreSQL, fusion RRF) dans 20 runbooks.
- **Diagnostique** avec un modèle local (Ollama), puis **vérifie** ce diagnostic contre l'état réel : le modèle propose, le code vérifie.
- **Demande l'approbation** d'un humain, en montrant la preuve et la commande exacte.
- **Répare** uniquement par une liste blanche de commandes, puis **revérifie** la santé.
- **Trace** chaque incident (diagnostic, preuve, résultat, statut) dans PostgreSQL, visible dans une interface Angular.

## Architecture

```mermaid
flowchart LR
  UI["Angular :4200"] -->|"/api (proxy)"| NET["API .NET :5080<br/>incidents, statuts, règles"]
  NET -->|HTTP| BRAIN["Cerveau FastAPI :8000<br/>LangGraph"]
  NET --> PG[("PostgreSQL + pgvector :5433")]
  BRAIN --> PG
  BRAIN --> LLM["Ollama :11434<br/>qwen2.5:3b + nomic-embed-text"]
  BRAIN -->|"MCP (stdio)"| MCP["Serveur MCP<br/>outils à droits minimaux"]
  MCP --> TARGET["App cible (Docker Compose)<br/>api :8090, nginx :8091, db, redis"]
```

### Déroulement d'une enquête

```mermaid
sequenceDiagram
  actor H as Humain
  participant UI as Angular
  participant N as API .NET
  participant B as Cerveau (LangGraph)
  participant M as Serveur MCP
  H->>UI: Lancer une enquête
  UI->>N: POST /api/investigations
  N->>B: POST /investigations
  B->>M: état, santé, logs (lecture seule)
  B->>B: RAG hybride, diagnostic, vérification par preuves
  B-->>N: awaiting_approval
  N-->>UI: incident AwaitingApproval
  H->>UI: Approuver la réparation
  UI->>N: POST /api/incidents/{id}/decision
  N->>B: décision
  B->>M: apply_fix (liste blanche)
  B->>M: vérification de la santé
  B-->>N: repaired = true
  N-->>UI: incident Resolved
```

### Principes de conception

| Principe | Mise en œuvre |
|---|---|
| Le modèle propose, le code vérifie | Le diagnostic est comparé à l'état réel des services (`EXPECTED_STATE`). Un diagnostic contredit est corrigé et la correction est tracée |
| Moindre privilège | Les outils MCP sont précis. `service_logs` n'accepte que 4 services. `apply_fix` n'exécute qu'une liste blanche de 5 réparations |
| Humain dans la boucle | Le graphe LangGraph s'arrête (`interrupt`) tant qu'un humain n'a pas décidé |
| Règles métier centralisées | La machine d'états des incidents vit dans l'API .NET (`Open` vers `Resolved` est refusé avec un 409) |
| Réparé veut dire vérifié | Le statut `Resolved` n'est posé que si la santé est revenue après la réparation, sinon `Failed` |

## Stack

| Couche | Technologies |
|---|---|
| Interface | Angular (composants autonomes, signaux), proxy de développement |
| API métier | ASP.NET Core (.NET 10), EF Core, Npgsql, migrations, concurrence optimiste (`xmin`) |
| Cerveau | Python 3.13, FastAPI, LangGraph, LangChain (Ollama), Pydantic |
| Outils | MCP (SDK Python v2, transport stdio) |
| Données | PostgreSQL 17 + pgvector |
| Modèles locaux | Ollama : `qwen2.5:3b` (raisonnement), `nomic-embed-text` (embeddings, 768 dimensions) |
| Infrastructure | Docker Compose |

## Prérequis

- Windows 10/11 (les commandes ci-dessous sont pour l'invite de commandes), 8 Go de RAM conseillés
- [Docker Desktop](https://www.docker.com/products/docker-desktop/)
- [Ollama](https://ollama.com/)
- Python 3.13
- .NET SDK 10
- Node.js LTS (22.12 ou plus récent, ou 24)
- Git

## Installation

```bat
git clone https://github.com/rayen-ferjeni/incident-copilot.git
cd incident-copilot
```

**1. Modèles locaux**

```bat
ollama pull qwen2.5:3b
ollama pull nomic-embed-text
```

**2. Environnement Python**

```bat
py -3.13 -m venv .venv
.venv\Scripts\pip install -r requirements.txt
```

**3. Conteneurs**

```bat
cd target
docker compose up -d
cd ..\backend
docker compose up -d
cd ..
```

**4. Base de données du copilote**

```bat
cd backend\IncidentCopilot.Api
dotnet tool install --global dotnet-ef
dotnet ef database update
cd ..\..
```

**5. Indexation des runbooks**

```bat
.venv\Scripts\python.exe rag\ingest.py
```

**6. Interface**

```bat
cd frontend
npm install
cd ..
```

## Lancer le projet

Ouvrir quatre fenêtres d'invite de commandes, à la racine du projet.

| Fenêtre | Commande | Doit afficher |
|---|---|---|
| Cerveau | `.venv\Scripts\python.exe -m uvicorn api.main:app --host 127.0.0.1 --port 8000` | `Application startup complete` |
| API .NET | `cd backend\IncidentCopilot.Api` puis `set ASPNETCORE_ENVIRONMENT=Development` puis `dotnet run --urls http://localhost:5080` | `Now listening on: http://localhost:5080` |
| Interface | `cd frontend` puis `npx ng serve --proxy-config proxy.conf.json` | `Local: http://localhost:4200/` |
| Tests | libre | |

Ouvrir ensuite **http://localhost:4200**.

### Ports utilisés

| Port | Service |
|---|---|
| 4200 | Interface Angular |
| 5080 | API .NET |
| 8000 | Cerveau FastAPI |
| 5433 | PostgreSQL + pgvector (copilote) |
| 8090 | API de l'application cible |
| 8091 | nginx de l'application cible |
| 11434 | Ollama |

## Démonstration

1. Casser la cible : `.venv\Scripts\python.exe chaos\chaos.py break db_pause`
2. Dans l'interface, cliquer **Lancer une enquête**.
3. Lire la preuve et la commande proposée dans le panneau **À décider**.
4. Cliquer **Approuver la réparation** : l'incident passe à `Résolu` après vérification de la santé.

Pannes disponibles : `db_stop`, `db_pause`, `api_stop`, `nginx_stop`, `redis_stop`.
Réparer à la main : `.venv\Scripts\python.exe chaos\chaos.py fix <panne>`.

## Statuts d'un incident

```
Open -> AwaitingApproval -> Resolved   (réparé et vérifié)
                         -> Rejected   (refusé par l'humain)
                         -> Failed     (réparation exécutée mais santé non confirmée,
                                        ou enquête introuvable côté cerveau)
```

## API

### API .NET (port 5080)

| Méthode | Route | Rôle |
|---|---|---|
| GET | `/api/incidents` | Liste des incidents |
| POST | `/api/incidents` | Créer un incident |
| PUT | `/api/incidents/{id}/status` | Changer le statut (transitions contrôlées, 409 sinon) |
| POST | `/api/investigations` | Lancer une enquête |
| POST | `/api/incidents/{id}/decision` | Approuver ou refuser (`{"approved": true}`) |

### Cerveau FastAPI (port 8000)

| Méthode | Route | Rôle |
|---|---|---|
| POST | `/investigations` | Démarre une enquête jusqu'à la demande d'approbation |
| POST | `/investigations/{id}/decision` | Reprend le graphe avec la décision (409 si rien n'attend) |
| GET | `/investigations/{id}` | État d'une enquête (404 si inconnue) |

## Outils MCP

| Outil | Rôle | Garde-fou |
|---|---|---|
| `service_status` | État des services | Lecture seule |
| `service_logs(service)` | Dernières lignes de logs | Service limité à api, db, redis, nginx ; mots de passe masqués |
| `check_health` | Santé HTTP via l'API et nginx | Lecture seule |
| `apply_fix(incident)` | Applique la réparation d'un incident connu | Liste blanche de 5 commandes ; appelé seulement après approbation |

## Évaluation et scénarios de test

Qualité de la recherche (10 questions) :

| Méthode | hit@1 | hit@3 |
|---|---|---|
| Vecteurs seuls | 9/10 | 10/10 |
| Hybride (vecteurs + plein texte, RRF) | 10/10 | 10/10 |

```bat
.venv\Scripts\python.exe rag\evaluate.py
```

Scripts de vérification :

```bat
.venv\Scripts\python.exe mcp_server\test_client.py
.venv\Scripts\python.exe mcp_server\test_repair.py
.venv\Scripts\python.exe agents\investigator.py
.venv\Scripts\python.exe agents\copilot.py
```

Les tests automatisés (pytest, xUnit) et les scénarios de pannes chiffrés sont prévus (voir la feuille de route).

## Structure du dépôt

```
incident-copilot/
├── target/                 application cible (Docker Compose : api, db, redis, nginx)
├── chaos/                  scripts de pannes (break / fix)
├── knowledge/              runbooks (20 fichiers Markdown)
├── rag/                    indexation, recherche vectorielle et hybride, évaluation
├── mcp_server/             serveur MCP et ses tests
├── agents/                 enquêteur et graphe LangGraph (approbation, réparation)
├── api/                    cerveau FastAPI
├── backend/
│   ├── docker-compose.yml  PostgreSQL + pgvector du copilote
│   └── IncidentCopilot.Api API .NET (contrôleurs, services, EF Core, migrations)
└── frontend/               interface Angular
```

## Sécurité

- Le mot de passe `devpassword` de la base est **uniquement pour le développement local**. Ne jamais committer de vrais secrets : le fichier `.env` est ignoré par Git.
- Le cerveau n'écoute que sur `127.0.0.1`.
- L'approbation est imposée par le graphe d'orchestration. L'outil `apply_fix` ne la vérifie pas lui-même : un appel direct au serveur MCP la contournerait.

## Limites connues

- Pas d'authentification : toute personne qui accède à l'interface peut approuver.
- Les enquêtes en attente et l'état du graphe sont en mémoire : un redémarrage du cerveau les perd (les incidents concernés passent à `Failed` au prochain clic).
- Une seule panne à la fois est diagnostiquée.
- Le modèle local de 3 milliards de paramètres reste faillible : la fiabilité vient des vérifications par preuves, pas de l'intelligence du modèle.
- Redis fait partie de la cible mais n'est pas utilisé par son API.

## Feuille de route

- [ ] Tests automatisés (pytest pour les garde-fous, xUnit pour les transitions de statut)
- [ ] Persistance des enquêtes (checkpointer PostgreSQL)
- [ ] Authentification et jeton d'approbation vérifié par le serveur MCP
- [ ] Agent de rapport indépendant (protocole A2A) et agent de documentation (RAG agentique)
- [ ] Traçage des appels au modèle avec Phoenix
- [ ] Scénarios d'évaluation chiffrés des pannes
- [ ] Intégration continue
