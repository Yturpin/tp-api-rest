# TP API REST : FastAPI, Django ORM, Postman et pandas

Efrei, M1 Data et IA, cours d'API (Dr Evariste Ntaryamira), année 2025-2026.

Le dépôt contient mes deux TP, chacun dans son dossier avec son propre compte rendu :

| Dossier | TP | Sujet |
|---|---|---|
| [`TP1_API_FastAPI_Postman/`](TP1_API_FastAPI_Postman/README.md) | TP 1 | Créer une API REST d'étudiants avec FastAPI, Pydantic et Django ORM, la tester avec Swagger UI puis avec Postman |
| [`TP2_Python_pandas/`](TP2_Python_pandas/README.md) | TP 2 | Consommer cette API depuis un notebook Python avec requests, puis analyser et exporter les données avec pandas |

Le TP 2 utilise l'API du TP 1 : il faut donc lancer le serveur du TP 1 avant d'exécuter le notebook.

## Installation rapide

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r TP1_API_FastAPI_Postman/requirements.txt -r TP2_Python_pandas/requirements.txt
```

Testé avec Python 3.14, Django 6.1, FastAPI 0.167, Pydantic 2.14 et pandas 3.1.

## Lancer l'API (TP 1)

```bash
cd TP1_API_FastAPI_Postman
python manage.py migrate
python -m uvicorn backend.main:app --reload
```

Swagger UI : http://127.0.0.1:8000/docs

## Lancer le notebook (TP 2)

Dans un second terminal, avec l'API toujours lancée :

```bash
cd TP2_Python_pandas
python -m jupyterlab
```

Toutes les données sont fictives.
