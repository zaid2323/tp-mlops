import argparse
from collections import Counter
import json
import time
from urllib.request import Request, urlopen

BENALI = {"montant": 1800, "anciennete": 30, "freq_24h": 4, "nuit": 1}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("duree", type=int, nargs="?", default=10)
    parser.add_argument("--url", default="http://fraude-api/predict")
    parser.add_argument('--probabilite-attendue', type=float)
    args = parser.parse_args()
    requete = Request(args.url, json.dumps(BENALI).encode(),
                      {"Content-Type": "application/json", "Connection": "close"})
    par_pod = Counter()
    total_versions = Counter()
    total_erreurs = 0
    fin = time.monotonic() + args.duree

    while time.monotonic() < fin:
        versions = Counter()
        pods = set()
        erreurs = 0
        fin_periode = min(fin, time.monotonic() + 2)
        while time.monotonic() < fin_periode:
            try:
                with urlopen(requete, timeout=2) as reponse:
                    resultat = json.load(reponse)
                version = "v" + resultat["version"]
                hote = resultat["hote"]
                if (args.probabilite_attendue is not None and
                        resultat["probabilite"] != args.probabilite_attendue):
                    raise ValueError("Probabilite inattendue")
            except (OSError, KeyError, ValueError):
                erreurs += 1
            else:
                versions[version] += 1
                pods.add(hote)
                par_pod[hote] += 1
            time.sleep(0.05)

        total_versions.update(versions)
        total_erreurs += erreurs
        print(time.strftime("%H:%M:%S"), dict(versions), "pods:", len(pods),
              "erreurs:", erreurs, flush=True)

    print("Reponses par pod:", dict(par_pod))
    print("TOTAL", json.dumps({"versions": dict(total_versions), "pods": dict(par_pod),
                               "erreurs": total_erreurs}), flush=True)


if __name__ == "__main__":
    main()
