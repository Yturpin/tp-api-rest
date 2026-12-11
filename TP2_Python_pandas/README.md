# TP 2 : consommer l'API REST avec Python et pandas

Dans ce TP, je n'ai créé aucun nouvel endpoint. J'ai utilisé l'API du TP 1 depuis un notebook Python, comme un client indépendant : `requests` envoie les requêtes HTTP et `pandas` transforme les réponses en tableaux pour les nettoyer, les analyser et les exporter. Le notebook n'importe ni Django ni le modèle `Student` et n'accède jamais directement à SQLite.

## Contenu du dossier

| Fichier | Contenu |
|---|---|
| `analyse_etudiants.ipynb` | le notebook exécuté (cellules 1 à 20, partie 9 et travail autonome) |
| `etudiants.xlsx` | le classeur Excel à trois feuilles : Etudiants, Effectifs, Naissances |
| `etudiants.csv` | le rapport de tous les étudiants (séparateur `;`) |
| `etudiants_M.csv` | le rapport limité aux étudiants du code M (travail autonome 4) |
| `requirements.txt` | les bibliothèques du client |

## Lancer le notebook

1. Démarrer l'API du TP 1 dans un premier terminal (voir `../TP1_API_FastAPI_Postman/README.md`).
2. Dans un second terminal, depuis ce dossier :

```bash
source ../.venv/bin/activate
python -m pip install -r requirements.txt
python -m jupyterlab
```

## Ce que j'ai fait

**Jeu de données.** J'ai créé les quatre étudiants fictifs du sujet avec `POST /students` : Nora Petit, Lucas Roy, Emma Blanc et Hugo Moreau (sans date). Avec Alice Martin et Ines Garnier, déjà présentes depuis le TP 1, la base contient six étudiants.

**Requêtes HTTP depuis Python (cellules 1 à 11).** J'ai refait depuis le notebook tout ce que j'avais fait dans Postman : GET de la liste (200), POST d'une fiche de test à partir d'un DataFrame (201), GET de cette fiche (200), PUT (200), PATCH sur le nom seulement (200, la date et le sexe sont conservés), un PATCH volontairement faux avec le sexe `X` (422, rien n'est modifié), DELETE (204, corps vide) et un dernier GET qui renvoie 404. Je récupère toujours l'identifiant renvoyé par le serveur au lieu de le deviner.

**Analyse avec pandas (cellules 12 à 18).** Le tableau a 6 lignes et 4 colonnes. Deux dates sont manquantes (Alice et Hugo) : je les laisse vides au lieu d'inventer une date. Il n'y a aucun identifiant en double et aucun sexe invalide. Il y a 4 étudiantes (66,67 %) et 2 étudiants (33,33 %). Par année de naissance : 2 en 2003, 1 en 2004, 1 en 2005 et 2 sans date.

**Rapport (cellules 19 et 20).** J'ai préparé une copie lisible du tableau (dates au format jour/mois/année, « Feminin » et « Masculin » à la place de F et M, titres de colonnes en français) puis je l'ai exporté en CSV et en Excel.

**Indépendance des clients (partie 9).** Le rapport contient tous les étudiants présents au moment du GET, peu importe le client qui les a créés : Ines, créée avec Postman, y apparaît. À l'inverse, j'ai changé le nom d'Alice dans le DataFrame `rapport` : l'API renvoie toujours « Alice Martin ».

## Travail autonome

**1.** J'ai créé Lina Robert depuis un DataFrame, puis je l'ai modifiée avec PUT (nom et date), avec PATCH (nom seulement), relue avec GET et supprimée avec DELETE. Chaque statut est vérifié : 201, 200, 200, 200, 204, puis 404 sur le GET final.

**2.** Le tableau des étudiants qui ont une date de naissance, trié du plus âgé au plus jeune : Ines Garnier (02/04/2003), Lucas Roy (21/08/2003), Nora Petit (10/02/2004), Emma Blanc (15/01/2005).

**3.** 2 dates manquantes sur 6 étudiants, soit 33,33 %. J'ai écrit une fonction qui renvoie 0 et 0 % quand la liste est vide, pour éviter une division par zéro, et je l'ai testée sur un tableau vide.

**4.** Le fichier `etudiants_M.csv` contient Hugo Moreau (date non renseignée) et Lucas Roy (21/08/2003).

**5. Pourquoi une modification pandas ne modifie pas la base ?** Quand je fais un GET, l'API m'envoie une copie des données en JSON. pandas range cette copie dans un DataFrame qui vit seulement dans la mémoire du notebook et n'a aucun lien avec SQLite. Modifier une case du DataFrame, c'est comme modifier un fichier Excel qu'on a téléchargé : l'original ne bouge pas. Pour enregistrer une modification, il faut la renvoyer au serveur par une requête HTTP. Pour une modification partielle, la bonne méthode est **PATCH** : j'envoie seulement le champ qui change, par exemple `{"name": "Etudiant Test Final"}`, et le serveur met à jour la base sans toucher aux autres champs.

## Captures

Les captures des tests Swagger et Postman demandées dans les livrables sont les mêmes que pour le TP 1 : voir `../TP1_API_FastAPI_Postman/captures/`.

## Bilan

Ce TP m'a montré qu'une API sert de contrat entre la base et ses clients : Swagger, Postman et mon notebook utilisent les mêmes endpoints et voient les mêmes données. `requests` s'occupe du transport, pandas de l'analyse, et les deux restent bien séparés : pandas ne fait jamais de requête HTTP tout seul.
