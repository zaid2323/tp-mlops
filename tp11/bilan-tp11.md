# Bilan TP11 \u2014 Applications de contr\u00f4le de fraude

## Contrat de l\u2019API

L\u2019API locale \u00e9coute sur `127.0.0.1:8000`. `GET /health` v\u00e9rifie la disponibilit\u00e9. `POST /v1/predict` re\u00e7oit l\u2019en-t\u00eate `X-API-Key` et le JSON suivant.

| Champ | Type | Bornes |
| --- | --- | --- |
| `montant` | Nombre | Strictement positif et au plus 1 000 000 MAD |
| `anciennete` | Entier | 0 \u00e0 600 mois |
| `freq_24h` | Entier | 0 \u00e0 500 |
| `nuit` | Entier | 0 ou 1 |

Le succ\u00e8s renvoie `fraude`, `probabilite`, `version_modele` et `id_requete`. Codes attendus : 200 pour une pr\u00e9diction, 401 pour une cl\u00e9 absente ou incorrecte, 422 pour des donn\u00e9es hors contrat et 429 apr\u00e8s \u00e9puisement du quota de 60 requ\u00eates par minute dans le processus.

Pour le dossier de Mme Benali, le mod\u00e8le DVC du d\u00e9p\u00f4t renvoie **0,6738**, comme au TP10. Le support indique **0,8899**. [API locale](preuves/verification-locale.json) \u00b7 [API Docker](preuves/verification-docker.json)

## Comparaison Flask et Django

| Point | Flask | Django |
| --- | --- | --- |
| Pr\u00e9diction | Mod\u00e8le charg\u00e9 dans le site | Appel \u00e0 l\u2019API avec un d\u00e9lai de 5 s |
| Validation | Contr\u00f4le serveur des valeurs du formulaire | `TransactionForm`, puis contr\u00f4le par l\u2019API |
| Historique | Affichage de la r\u00e9ponse | SQLite conserve la demande accept\u00e9e, le score, la version et la r\u00e9f\u00e9rence |
| API arr\u00eat\u00e9e | La pr\u00e9diction locale r\u00e9pond encore | HTTP 503 avec un message d\u2019indisponibilit\u00e9 |

## Plan de tests

| Sc\u00e9nario | Observation |
| --- | --- |
| Benali | Flask, Django et le service Dart renvoient 0,6738. |
| Montant n\u00e9gatif | 422 sur l\u2019API et les deux sites. Django rejette le formulaire avant l\u2019appel. |
| Mauvaise cl\u00e9 | 401 sur l\u2019API et message Flutter test\u00e9 automatiquement. |
| API arr\u00eat\u00e9e | 503 c\u00f4t\u00e9 Django. Le cas hors connexion est test\u00e9 dans la couche Flutter. |
| API sans r\u00e9ponse | Le test Flutter v\u00e9rifie l\u2019expiration du d\u00e9lai et le message associ\u00e9 avec un d\u00e9lai de test r\u00e9duit. Le client utilise 8 s en fonctionnement normal. |
| CORS | Requ\u00eate OPTIONS autoris\u00e9e depuis `http://localhost:8082`. Origine `http://localhost:8090` refus\u00e9e avec HTTP 400 et sans en-t\u00eate d\u2019autorisation. |
| Mode avion | Essai sur t\u00e9l\u00e9phone facultatif, non jou\u00e9. |

Les deux environnements ont \u00e9t\u00e9 essay\u00e9s sur le port 8000. L\u2019image v\u00e9rifi\u00e9e a r\u00e9utilis\u00e9 localement les d\u00e9pendances de `fraude-api:securisee` avec `--build-arg RUNTIME=fraude-api:securisee`. Le Dockerfile pr\u00e9voit une construction autonome par d\u00e9faut. [Journal du conteneur](preuves/api-conteneur.log)

La r\u00e9f\u00e9rence Django dans `verification-docker.json` et la r\u00e9f\u00e9rence Dart dans `service-flutter.txt` ont \u00e9t\u00e9 retrouv\u00e9es dans le m\u00eame journal. [R\u00e9f\u00e9rence Dart](preuves/service-flutter.txt)

Le parcours choisi cible Chrome. Le cas \u00e9mulateur et l\u2019APK sont des variantes. La configuration Flutter utilise `10.0.2.2` pour un \u00e9mulateur Android et une adresse fournie par `API_URL` pour un t\u00e9l\u00e9phone, avec une API rendue accessible sur le r\u00e9seau du poste.

Les dix r\u00e9ponses du compte rendu sont dans `reponses_tp11.txt` \u00e0 la racine du d\u00e9p\u00f4t.

## Captures Chrome

- [flask-benali](preuves/flask-benali.png)
- [flask-validation](preuves/flask-validation.png)
- [django-benali](preuves/django-benali.png)
- [django-validation](preuves/django-validation.png)
- [django-administration](preuves/django-administration.png)
- [flutter-initial](preuves/flutter-initial.png)
- [flutter-chargement](preuves/flutter-chargement.png)
- [flutter-resultat](preuves/flutter-resultat.png)
- [flutter-erreur](preuves/flutter-erreur.png)

Flutter Web a utilise le port 8081 pendant les captures. Reference Flutter Chrome : `d2c2df3f39294256b2c320664a76b7cb`. Reference Django : `b420a5f85228428984bc68a9305e68b8`. Les deux sont presentes dans le journal Docker. L analyse, les sept tests Flutter et la compilation Web ont reussi.
