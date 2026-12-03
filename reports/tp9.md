# TP9 — Déploiement du modèle de fraude avec Docker et Kubernetes

## Service et modèle

L'API FastAPI charge une seule fois le modèle du TP3, enregistré dans DVC sous l'empreinte MD5 `4ad7cf0a89fa70e8ec6f1f683403806b`. Elle expose `GET /health`, `POST /predict` et la documentation interactive `/docs`. La réponse indique la classe, la probabilité, la version du service et le nom de l'hôte.

La transaction de Mme Benali contient 1 800 MAD, 30 mois d'ancienneté, une fréquence de 4 sur 24 heures et `nuit=1`. Le test HTTP sur Windows renvoie `fraude: true` et `probabilite: 0.6738`. Le support donne `0.8899` comme valeur de référence. Le modèle DVC et les quatre entrées du test ont été conservés tels quels. L'écart est déjà observable sur Windows, avant la conteneurisation.

## Questions du compte rendu

1. Une image contient le système de fichiers et la configuration nécessaires au lancement. Un conteneur est une instance créée à partir de cette image, avec sa propre couche d'écriture. L'exemple `tp9-essai` est visible dans `docker ps -a` après sa sortie. Après une modification de `api/main.py`, il faut reconstruire l'image et recréer le conteneur avec la nouvelle image.

2. Les contraintes `==` fixent les versions des dépendances directes. Le modèle a été sérialisé avec scikit-learn 1.9.1. Une autre version pourrait modifier le comportement du modèle, émettre un avertissement de compatibilité ou empêcher son chargement.

3. Les deux temps sont relevés dans le tableau des mesures. Quand `COPY requirements.txt` et `RUN pip install` précèdent la copie du code, une modification Python préserve la couche des dépendances. Avec `COPY . .` avant `RUN`, la modification invalide la couche de copie et donc la couche d'installation suivante.

4. `RUN` s'exécute pendant la construction et enregistre les modifications dans une couche. `CMD` définit la commande par défaut au lancement. `--host 0.0.0.0` fait écouter Uvicorn sur toutes les interfaces du conteneur. `EXPOSE 8000` documente le port. Il faut publier un port avec `-p` pour y accéder depuis Windows.

5. Le Deployment maintient le nombre de copies demandé et gère leurs mises à jour. Le Service donne une adresse stable et distribue les connexions aux pods prêts qui portent `app: fraude-api`. Un sélecteur `app: fraude` ne trouverait aucun de ces pods et laisserait le Service sans destination.

6. Un pod passe de `0/1` à `1/1` lorsque sa sonde HTTP `/health` réussit. La version 2.1 échoue au chargement du modèle et ne devient jamais prête. Sans la sonde, un conteneur temporairement en état Running pourrait être déclaré prêt alors que l'API ne répond pas encore.

7. Le bilan du client pendant la mise à jour figure dans le tableau et le journal de l'étape 18. Le hook `preStop` attend cinq secondes avant l'arrêt d'Uvicorn, afin de laisser le temps au retrait du pod des destinations du Service de se propager. La stratégie autorise un pod supplémentaire et garde les deux réplicas disponibles pendant le remplacement.

8. Le tableau ci-dessous rassemble les mesures de cohérence, de portabilité et d'évolutivité.

## Mesures et preuves d'exécution

| Avantage ou expérience | Mesure obtenue |
| --- | --- |
| Cohérence | **0,6738** sur Windows, dans Docker et dans Kubernetes. [Windows](tp9/prediction-locale.json) · [Docker](tp9/07-prediction-docker.png) · [Kubernetes](tp9/14-prediction-kubernetes.png) |
| Cache Docker | Après une modification du code, **3,37 s** avec les dépendances en cache et **229,68 s** avec `COPY . .` avant `RUN pip install`. [Chronométrage](tp9/cache-secondes.txt) · [Sortie Docker](tp9/docker-sortie.log) |
| Portabilité | Archive de **149,95 Mio**. Même identifiant avant l'export et après réimportation. L'archive a ensuite été chargée dans kind. [Identifiants](tp9/portabilite.json) |
| Répartition et passage à quatre pods | **83** réponses réparties sur 2 pods, puis **85** sur 4 pods. [Deux pods](tp9/15-repartition.log) · [Quatre pods](tp9/16-quatre-pods.log) |
| Auto-réparation | Kubernetes a remplacé `fraude-api-7b597b698c-56n4r` par `fraude-api-7b597b698c-zsdth` et rétabli les quatre pods prêts. [Avant](tp9/17-pods-avant.png) · [Après](tp9/17-pods-apres.png) |
| Mise à jour 1.0 → 2.0 | **633** réponses, **0** erreur. Le client a reçu des réponses de la 1.0 et de la 2.0. [Bilan du client](tp9/18-mise-a-jour.log) |
| Panne 2.1 et retour arrière | Le pod 2.1 est resté à `0/1` et affichait `Error` après deux redémarrages, le fichier `modele.pkl` étant absent. La 2.0 a servi les **806** réponses du client avec **0** erreur. Le retour arrière a rétabli le Deployment en 2.0. [État des pods](tp9/19-pods-panne.txt) · [Erreur](tp9/19-erreur-version-2.1.log) · [Bilan du client](tp9/19-panne-et-rollback.log) |

Le cluster kind du TP et les images expérimentales ont été supprimés après validation. L'image `fraude-api:1.0` est disponible dans Docker Desktop. [Vérification du nettoyage](tp9/nettoyage.log)

Les images de preuve reproduisent les sorties enregistrées pendant l'exécution. [Journal Kubernetes](tp9/kubernetes-sortie.log)

## Reproduire la construction

Depuis la racine du dépôt, récupérer le modèle du TP3 via DVC si nécessaire, le copier dans le contexte Docker, puis construire l'image.

```powershell
Copy-Item models/model.pkl fraude-api/models/model.pkl
docker build -t fraude-api:1.0 fraude-api
docker run --rm -p 127.0.0.1:8000:8000 fraude-api:1.0
```

Les versions du scénario sont définies à la construction. La version 2.1 pointe volontairement vers un fichier de modèle absent.

```powershell
docker build --build-arg API_VERSION=2.0 -t fraude-api:2.0 fraude-api
docker build --build-arg API_VERSION=2.1 --build-arg MODEL_FILENAME=modele.pkl -t fraude-api:2.1 fraude-api
```

Pour charger l'image dans un nouveau cluster kind et déployer le service, lancer les commandes suivantes depuis la racine du dépôt.

```powershell
kind create cluster --name tp-mlops
kind load docker-image fraude-api:1.0 --name tp-mlops
kubectl --context kind-tp-mlops apply -f fraude-api/k8s
kubectl --context kind-tp-mlops rollout status deployment/fraude-api
kubectl --context kind-tp-mlops port-forward service/fraude-api 8080:80
```

Pour observer une mise à jour, lancer le client dans un terminal et changer l'image du Deployment dans un autre.

```powershell
kubectl --context kind-tp-mlops run client --rm -i --restart=Never --image=fraude-api:1.0 --command -- python api/client.py 55 --probabilite-attendue 0.6738
```

```powershell
kind load docker-image fraude-api:2.0 fraude-api:2.1 --name tp-mlops
kubectl --context kind-tp-mlops set image deployment/fraude-api api=fraude-api:2.0
kubectl --context kind-tp-mlops rollout status deployment/fraude-api
```

Pour l'essai de panne, lancer à nouveau le client, utiliser l'image `fraude-api:2.1` et observer le démarrage en échec avant de lancer `kubectl --context kind-tp-mlops rollout undo deployment/fraude-api`.

Documentation de la partie Kubernetes. [Guide officiel de kind](https://kind.sigs.k8s.io/docs/user/quick-start/) · [Installation de kubectl sous Windows](https://kubernetes.io/docs/tasks/tools/install-kubectl-windows/)
