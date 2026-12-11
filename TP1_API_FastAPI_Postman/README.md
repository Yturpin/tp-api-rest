# TP 1 : créer une API REST avec FastAPI et la tester avec Swagger et Postman

Dans ce TP, j'ai construit une petite API qui gère des étudiants (nom, date de naissance, sexe). FastAPI reçoit les requêtes HTTP, Pydantic vérifie les données envoyées, Django ORM lit et écrit dans la base SQLite, et Uvicorn fait tourner le serveur. J'ai ensuite testé l'API avec deux clients : Swagger UI (dans le navigateur) et Postman.

## Contenu du dossier

```
TP1_API_FastAPI_Postman/
    backend/
        __init__.py
        main.py                 # l'API FastAPI (les 7 endpoints)
    students/
        migrations/0001_initial.py
        models.py               # le modèle Student (la table en base)
    university/
        settings.py             # configuration Django ("students" ajouté)
    postman/
        universityapi.postman_collection.json   # ma collection Postman exportée
    captures/                   # captures Swagger et Postman
    manage.py
    requirements.txt
```

La base `db.sqlite3` n'est pas dans le dépôt : elle se recrée avec `migrate`.

## Lancer le projet

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python -m uvicorn backend.main:app --reload
```

Puis ouvrir http://127.0.0.1:8000/docs pour Swagger UI.

## Partie 1 : développement de l'API et Swagger UI

### Le modèle

Le modèle `Student` a trois champs : `name` (obligatoire, 150 caractères max), `date_of_birth` (facultative) et `sexe` (F ou M). Après `makemigrations` et `migrate`, la table `students_student` existe dans `db.sqlite3` et `python manage.py check` ne signale aucune erreur.

Pour vérifier que l'enregistrement marche, j'ai créé Alice Martin dans le shell Django. Elle a reçu l'identifiant 1 et sa date vaut `None`, puisque je ne l'ai pas donnée.

### Les endpoints

| Méthode | Chemin | Rôle | Statut si tout va bien |
|---|---|---|---|
| GET | `/` | message de test | 200 |
| GET | `/students` | liste de tous les étudiants | 200 |
| POST | `/students` | inscrire un étudiant | 201 |
| GET | `/students/{student_id}` | consulter un étudiant | 200 |
| PUT | `/students/{student_id}` | remplacer toutes les données | 200 |
| PATCH | `/students/{student_id}` | modifier seulement certains champs | 200 |
| DELETE | `/students/{student_id}` | supprimer un étudiant | 204 |

J'ai factorisé deux choses dans `main.py` : `student_data` (le format de réponse, pour ne pas réécrire le dictionnaire partout) et `find_student` (la recherche par identifiant, qui renvoie une erreur 404 si l'étudiant n'existe pas).

### Vérifications faites dans Swagger

| Test | Résultat obtenu |
|---|---|
| GET `/` | 200, `{"message":"Hello World"}` |
| GET `/students` | 200, Alice apparaît avec `date_of_birth: null` |
| GET `/students/1` | 200 |
| GET `/students/999` (n'existe pas) | 404, `Student not found` |
| GET `/students/abc` | 422, l'identifiant doit être un entier |
| POST Jean Martin | 201, Jean reçoit un nouvel identifiant |
| POST sans `name` | 422, et aucune ligne n'est ajoutée |
| PUT Jean Dupont | 200, le nom est remplacé |
| PATCH `{"name":"Jean Pierre Dupont"}` | 200, la date et le sexe ne bougent pas |
| PATCH avec la date à `null` | 200, la date est effacée |
| PATCH avec le nom à `null` | 422, `name cannot be null` |
| DELETE Jean | 204, pas de corps de réponse |
| GET sur Jean après suppression | 404, Alice est toujours là |

Swagger affiche bien les sept endpoints (capture `captures/swagger_7_endpoints.jpg`).

## Partie 2 : consommation et tests avec Postman

J'ai créé une collection `universityapi` dans Postman, exportée dans `postman/universityapi.postman_collection.json`. On peut l'importer dans Postman (Import, puis choisir le fichier). Elle contient trois dossiers :

1. **Requêtes de la partie 2** : la liste des étudiants, l'inscription de Carole Bernard, puis GET, PUT, PATCH et DELETE sur Carole, et un dernier GET qui renvoie 404 après la suppression. L'identifiant de Carole est récupéré automatiquement après le POST, donc pas besoin de le recopier à la main.
2. **Tests d'erreurs** : `GET /students/abc` (422), un POST avec seulement le sexe (422) et un POST avec le sexe `X` (422).
3. **Travail à réaliser** : les questions 1 à 3 ci-dessous.

Sur la requête « Liste des étudiants », j'ai ajouté les deux tests automatiques demandés (statut 200 et réponse sous forme de liste). J'ai aussi mis un test de statut sur chaque autre requête, ce qui permet de tout vérifier d'un coup avec le Runner de Postman.

Pour la connexion refusée, j'ai arrêté Uvicorn puis relancé un GET : Postman affiche une erreur réseau (`ECONNREFUSED`) et aucun code HTTP, car le serveur n'a jamais reçu la requête.

## Travail à réaliser

**1. Créer deux étudiants fictifs depuis Postman.** J'ai créé Ines Garnier (F, née le 22/03/2003) et Thomas Lefevre (M, né le 30/09/2002). Les deux POST renvoient 201 et les deux étudiants apparaissent dans `GET /students` sur Swagger.

**2. Modifier seulement la date de naissance avec PATCH.** J'ai envoyé `{"date_of_birth": "2003-04-02"}` sur Ines. La réponse est 200 : la date a changé, mais le nom (Ines Garnier) et le sexe (F) sont restés les mêmes, ce que vérifie le test Postman.

**3. Supprimer l'autre étudiant.** Le DELETE sur Thomas renvoie 204, puis un GET sur son identifiant renvoie 404 `Student not found`.

**4. Les différences demandées.**

*Pydantic et Django ORM.* Pydantic s'occupe de ce qui entre dans l'API : il vérifie que le JSON envoyé est correct (le nom est présent, la date est une vraie date, le sexe vaut F ou M) avant même que ma fonction s'exécute. S'il y a un problème, il renvoie une erreur 422. Django ORM s'occupe de la base de données : il transforme mes objets Python en requêtes SQL pour enregistrer, lire, modifier ou supprimer les lignes de SQLite. Par exemple, quand je fais un POST, Pydantic valide d'abord `{"name":"Jean Martin", ...}`, puis c'est `student.save()` de Django qui fait l'insertion en base. Créer un objet Pydantic n'écrit rien en base.

*PUT et PATCH.* PUT remplace toute la ressource : il faut renvoyer tous les champs, et un champ oublié est remis à zéro (dans mon API, une date omise devient `null`). PATCH ne modifie que les champs envoyés et garde les autres tels quels. Par exemple, pour changer seulement le nom de Jean, avec PUT je dois renvoyer le nom, la date et le sexe, alors qu'avec PATCH j'envoie juste `{"name":"Jean Pierre Dupont"}`.

*Swagger UI et Postman.* Les deux sont des clients qui envoient des requêtes HTTP à la même API et voient les mêmes données. Swagger UI est généré automatiquement par FastAPI à partir de la description OpenAPI : il est pratique pour découvrir et essayer les endpoints tout de suite, sans rien installer. Postman est un logiciel indépendant de l'API : on peut y enregistrer ses requêtes dans une collection, les partager, ajouter des tests automatiques et tout rejouer d'un coup. Swagger sert plutôt à documenter et tester rapidement, Postman à organiser et automatiser les tests.

**5. Captures et code.** Les captures sont dans `captures/` :

- `swagger_7_endpoints.jpg` : Swagger avec les sept endpoints
- `postman_get_200.png` : la liste des étudiants dans Postman (200 OK), la même que dans Swagger
- `postman_201.png` : l'inscription de Carole avec la réponse 201 Created
- `postman_422.png` : `GET /students/abc` avec la réponse 422, car l'identifiant n'est pas un entier
- `postman_tests.png` : les tests automatiques réussis sur la liste des étudiants

Le code demandé est dans `backend/main.py` et `students/models.py`.

## Bilan

L'API ne dépend pas de ses clients : Swagger UI et Postman utilisent les mêmes endpoints et voient les mêmes données. Les codes HTTP permettent de savoir tout de suite ce qui s'est passé (200, 201, 204 quand ça marche, 404 et 422 quand il y a un problème). Par contre, cette API n'a encore aucune protection : n'importe qui pourrait supprimer un étudiant, donc elle ne doit pas être mise sur Internet en l'état.
