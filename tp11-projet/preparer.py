from pathlib import Path
from secrets import token_urlsafe
from shutil import copyfile

racine = Path(__file__).resolve().parent
modele = racine / "api/models/model.pkl"
if not modele.is_file():
    modele.parent.mkdir(parents=True, exist_ok=True)
    copyfile(racine.parent / "models/model.pkl", modele)
try:
    with (racine / "api/.env").open("x", encoding="ascii") as fichier:
        fichier.write(f"API_KEY={token_urlsafe(32)}\n")
        fichier.write(f"DJANGO_SECRET_KEY={token_urlsafe(48)}\n")
        fichier.write("ORIGINES_WEB=http://localhost:8081,http://localhost:8082,"
                      "http://127.0.0.1:8081,http://127.0.0.1:8082\n")
except FileExistsError:
    pass
print("Modele et configuration locale disponibles.")
