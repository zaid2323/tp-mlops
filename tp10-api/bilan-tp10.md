# TP10 — Déployer et sécuriser l’API REST

## API et modèle

L’API FastAPI charge le modèle DVC du TP3 une fois par processus et expose `GET /health`, `GET /v1/model-info`, `POST /v1/predict` et `/docs`. Le modèle local renvoie **0,6738** pour Mme Benali, comme au TP9. Le support indique 0,8899. La copie du modèle conserve l’empreinte DVC `4ad7cf0a89fa70e8ec6f1f683403806b`.

Flask et FastAPI donnent la même prédiction. Flask valide explicitement le corps dans la route et FastAPI déclenche la validation à partir de la signature. Les deux renvoient 422 pour `montant=abc`. Le 500 du brouillon du support est un résultat de référence. [Réponses HTTP relevées](preuves/http.json) · [Tests automatiques](preuves/pytest.txt)

## Mesures des étapes 6 et 7

| Scénario | Requêtes / clients | Débit (req/s) | Médiane (ms) | p95 (ms) |
| --- | ---: | ---: | ---: | ---: |
| Modèle chargé une fois | 200 / 1 | 10,81 | 90,75 | 115,61 |
| Modèle rechargé à chaque appel | 200 / 1 | 5,81 | 158,52 | 252,41 |
| 1 processus | 400 / 20 | 9,76 | 2104,93 | 2977,92 |
| 2 processus | 400 / 20 | 27,46 | 726,38 | 1140,03 |

Le rechargement multiplie la médiane par **1,75**. Deux processus multiplient le débit mesuré par **2,81**.

Les latences incluent l’aller-retour HTTP sur la boucle locale. Les deux variantes utilisent la même fonction de prédiction et le même modèle. [Mesures brutes](preuves/mesures.json)

## Vérification des huit protections

| Pratique | Vérification effectuée | Observation |
| --- | --- | --- |
| HTTPS | Connexion locale avec validation du certificat, puis essai sans autorité de confiance | TLS négocié. Le client refuse le certificat sans l’autorité locale. |
| Clé d’API | Requête sans clé, clé de test incorrecte et requête authentifiée | 401 pour une clé absente ou invalide. 200 avec la clé légitime. |
| Secrets | Inspection de l’image sécurisée et vérification des exclusions | Absence d’`API_KEY` dans la configuration de l’image. La clé est injectée au lancement et les fichiers locaux sont exclus. |
| Validation | Tests de type, de bornes, de champ inconnu et de champ obligatoire | 422 pour les entrées refusées. |
| Limite de débit | Vérification en mémoire du compteur avec un quota configuré à deux appels | Deux appels authentifiés acceptés, puis 429 avec `Retry-After`. La configuration normale utilise 60 appels par minute. |
| Erreurs discrètes | Simulation d’une erreur interne dans un test | Le client reçoit le message générique du 500. |
| Conteneur sans privilèges | Contrôle de l’UID et des droits d’écriture, sans modifier le système de fichiers | UID 1000. Le service ne peut écrire ni dans le répertoire du modèle ni dans le fichier modèle. |
| Journal | Vérification des champs consignés lors d’une prédiction | Le journal contient l’identifiant de requête, la version, la probabilité et la durée. La clé et le dossier client sont absents. |

[Preuve HTTPS](preuves/https.json) · [Extrait du journal HTTPS](preuves/serveur-18443.log) · [Vérification Docker](preuves/docker.txt)

La comparaison de sécurité repose sur les contrôles ci-dessus. Les captures d’interception réseau, de recherche de clé par dictionnaire, de saturation et de tentative de modification du modèle du brouillon n’ont pas été produites.

## Réponses aux questions

1. Le 422 de FastAPI aide le client parce qu’il indique le champ à corriger et la nature de l’erreur. Flask peut donner un résultat équivalent avec un contrôle explicite.
2. Un 404 indique une route inconnue. Un 405 indique que la méthode HTTP est incompatible avec la route. Un 422 signale un corps reçu dont les données ne satisfont pas le contrat.
3. Les deux médianes figurent dans le tableau. Les tests fonctionnels du sujet vérifient les réponses. Un test de latence ou un test comptant les appels au chargeur de modèle détecterait le rechargement.
4. Les deux débits sont reportés dans le tableau. Le compteur actuel est propre à chaque processus. Pour un quota global avec plusieurs workers, il faut un compteur partagé ou une passerelle.
5. La longueur de la clé protège contre la devinette. Le chiffrement TLS protège la clé lors de son transport. Les deux protections répondent à des risques distincts.
6. Un quota distinct appliqué aux échecs d’authentification au niveau de la passerelle limite les tentatives répétées, y compris les requêtes sans clé valide.
7. `.gitignore` exclut les secrets du dépôt, tandis que `.dockerignore` les exclut du contexte envoyé au moteur Docker. En production, injecter la clé au démarrage depuis un gestionnaire de secrets.
8. Accepter une valeur de nuit hors contrat peut produire une réponse apparemment valide et déclencher une mauvaise décision métier. Un échec explicite permet au client de corriger la saisie.
9. L’authentification, la validation, le quota local, les erreurs discrètes et le contenu des journaux relèvent du code. TLS, l’injection des secrets et l’identité non privilégiée du processus relèvent du déploiement. La collecte et l’alerte sur les journaux relèvent de l’exploitation.

## Relancer le TP

Depuis `tp10-api` dans PowerShell. Le modèle doit être présent dans `models/model.pkl`. Au besoin, copier le modèle du dépôt avec `Copy-Item ../models/model.pkl models/model.pkl`.

```powershell
.\.venv\Scripts\python.exe -m pytest -q tests/test_api.py
.\.venv\Scripts\python.exe preparer_https.py
.\.venv\Scripts\python.exe -m uvicorn api.main_securisee:app --host 127.0.0.1 --port 8443 --env-file .env --ssl-certfile certs/server.pem --ssl-keyfile certs/server.key
```

Dans un second terminal, depuis ce même dossier.

```powershell
.\.venv\Scripts\python.exe appel.py POST https://127.0.0.1:8443/v1/predict --auth
```

Si l’environnement dédié est absent, le recréer avec `python -m venv .venv`, puis installer `requirements-dev.txt`. Pour reproduire les mesures, démarrer `api.main:app` ou `api.main_lent:app` avec Uvicorn sur la boucle locale. Par exemple, lancer `python -m tests.charge 8000 200 1` pour 200 requêtes séquentielles et `python -m tests.charge 8000 400 20` pour 400 requêtes avec 20 clients. Pour la seconde mesure de débit, relancer Uvicorn avec `--workers 2`.
