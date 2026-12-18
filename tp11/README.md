# TP11 \u2014 Contr\u00f4le de fraude

Parcours choisi : **Flutter Web**. Les sites Flask et Django et le client Flutter utilisent le mod\u00e8le DVC du d\u00e9p\u00f4t. Flask charge le mod\u00e8le sur place. Django et Flutter appellent l'API.

## Pr\u00e9parer

Dans PowerShell, depuis la racine de `tp-mlops`.

```powershell
cd tp11-projet
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r api/requirements.txt -r requirements-web.txt
.\.venv\Scripts\python.exe preparer.py
.\.venv\Scripts\python.exe web_django/manage.py migrate
```

`preparer.py` copie le mod\u00e8le DVC du d\u00e9p\u00f4t et g\u00e9n\u00e8re la configuration priv\u00e9e `api/.env`. Si le mod\u00e8le source manque, r\u00e9cup\u00e9rez-le d'abord dans le dossier `models` du d\u00e9p\u00f4t. Les trois commandes de d\u00e9marrage se lancent dans des terminaux distincts depuis `tp11-projet`.

## D\u00e9marrer les services

**API** sur [localhost:8000/docs](http://localhost:8000/docs).

```powershell
cd api
..\.venv\Scripts\python.exe -m uvicorn api.main:app --host 127.0.0.1 --port 8000 --env-file .env
```

**Flask** sur [localhost:5000](http://localhost:5000).

```powershell
.\.venv\Scripts\python.exe -m flask --app web_flask.app run --port 5000
```

**Django** sur [localhost:8080](http://localhost:8080). Cr\u00e9ez votre compte local si vous souhaitez ouvrir [l'administration](http://localhost:8080/admin/).

```powershell
.\.venv\Scripts\python.exe web_django/manage.py createsuperuser
.\.venv\Scripts\python.exe web_django/manage.py runserver 127.0.0.1:8080 --insecure
```

**Flutter** sur [localhost:8082](http://localhost:8082).

```powershell
cd app_fraude
flutter pub get
flutter run -d chrome --web-port 8082
```

Si 8082 est occup\u00e9 et qu'Expo ne tourne pas, utilisez 8081, d\u00e9j\u00e0 autoris\u00e9 par la configuration initiale. Collez la cl\u00e9 de d\u00e9veloppement `API_KEY` depuis `api/.env` dans le champ masqu\u00e9 de Flutter. Le dossier de Mme Benali est pr\u00e9rempli. La cl\u00e9 mobile du TP sert uniquement \u00e0 la d\u00e9monstration locale.

## Remplacer Uvicorn par Docker

Arr\u00eatez l'API locale, puis lancez la commande suivante depuis `tp11-projet` avec Docker Desktop actif.

```powershell
docker build -t fraude-api:tp11 api
docker run --rm --name fraude-tp11 -p 127.0.0.1:8000:8000 --env-file api/.env fraude-api:tp11
```

Django et Flutter continuent d'utiliser le port 8000. Pour retrouver une transaction, cherchez la r\u00e9f\u00e9rence affich\u00e9e par le client dans la sortie de `docker logs fraude-tp11`.

[Mesures et plan de tests](bilan-tp11.md)
