import argparse
from pathlib import Path
from urllib.parse import urlsplit

from dotenv import dotenv_values
import requests

BENALI = {"montant": 1800, "anciennete": 30, "freq_24h": 4, "nuit": 1}
DOSSIER = Path(__file__).resolve().parent


def valeur(texte):
    for conversion in (int, float):
        try:
            return conversion(texte)
        except ValueError:
            continue
    return texte


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("methode", choices=("GET", "POST"))
    parser.add_argument("url")
    parser.add_argument("champs", nargs="*")
    parser.add_argument("--auth", action="store_true", help="Lire la cle locale dans .env")
    args = parser.parse_intermixed_args()
    donnees = BENALI.copy()
    for champ in args.champs:
        nom, separateur, texte = champ.partition("=")
        if not separateur:
            parser.error("Les champs utilisent nom=valeur")
        donnees[nom] = valeur(texte)
    adresse = urlsplit(args.url)
    https_local = (adresse.scheme == 'https' and adresse.hostname in {'localhost', '127.0.0.1', '::1'}
                   and adresse.username is None and adresse.password is None)
    entetes = {}
    autorite = True
    if args.auth:
        if not https_local:
            parser.error("--auth est reserve au serveur HTTPS local du TP")
        cle = dotenv_values(DOSSIER / ".env").get("API_KEY")
        if not cle:
            parser.error("API_KEY est absente de .env")
        entetes["X-API-Key"] = cle
    if https_local:
        autorite = str(DOSSIER / "certs" / "client.pem")
    reponse = requests.request(args.methode, args.url, headers=entetes, verify=autorite,
                               json=donnees if args.methode == "POST" else None,
                               timeout=10, allow_redirects=False)
    print(reponse.status_code, reponse.reason)
    print(reponse.text)


if __name__ == "__main__":
    main()
