from pathlib import Path
import secrets

import trustme

racine = Path(__file__).resolve().parent
try:
    with (racine / ".env").open("x", encoding="ascii") as fichier:
        fichier.write("API_KEY=" + secrets.token_urlsafe(32) + "\n")
except FileExistsError:
    pass

certs = racine / "certs"
certs.mkdir(exist_ok=True)
chemins = [certs / nom for nom in ("client.pem", "server.pem", "server.key")]
if any(chemin.exists() for chemin in chemins):
    if not all(chemin.is_file() for chemin in chemins):
        raise SystemExit("Jeu de certificats incomplet dans certs/")
else:
    autorite = trustme.CA()
    serveur = autorite.issue_cert("localhost", "127.0.0.1", "::1")
    autorite.cert_pem.write_to_path(chemins[0])
    serveur.cert_chain_pems[0].write_to_path(chemins[1])
    serveur.private_key_pem.write_to_path(chemins[2])
print("Configuration HTTPS locale disponible.")
