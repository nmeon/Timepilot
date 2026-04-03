# TimePilot

API REST de suivi du temps par projet, construite avec **FastAPI** et **SQLite**.

## Fonctionnalités

- Créer et gérer des projets
- Démarrer / arrêter des sessions de travail
- Consulter le temps total par projet
- API documentée automatiquement (Swagger UI)

## Installation

```bash
pip install -r requirements.txt
```

## Lancement

```bash
uvicorn app.main:app --reload
```

L'API est accessible sur `http://localhost:8000`.  
La documentation interactive est disponible sur `http://localhost:8000/docs`.

## Endpoints principaux

| Méthode | Route | Description |
|---------|-------|-------------|
| `GET` | `/projects/` | Lister les projets |
| `POST` | `/projects/` | Créer un projet |
| `GET` | `/projects/{id}/summary` | Résumé du temps passé |
| `DELETE` | `/projects/{id}` | Supprimer un projet |
| `POST` | `/sessions/start` | Démarrer une session |
| `POST` | `/sessions/{id}/stop` | Arrêter une session |
| `GET` | `/sessions/` | Lister les sessions |

## Tests

```bash
pytest tests/ -v
```

## Structure

```
app/
├── main.py          # Point d'entrée FastAPI
├── database.py      # Configuration SQLAlchemy
├── models/          # Modèles ORM
│   ├── project.py
│   └── session.py
├── schemas/         # Schémas Pydantic
│   ├── project.py
│   └── session.py
└── routes/          # Routeurs API
    ├── projects.py
    └── sessions.py
tests/
└── test_api.py
```
