import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from math import ceil
import statistics
import time

import requests

from appel import BENALI


def mesurer(port, nombre, clients):
    url = f"http://127.0.0.1:{port}/v1/predict"

    def une(_):
        debut = time.perf_counter()
        reponse = requests.post(url, json=BENALI, timeout=30)
        reponse.raise_for_status()
        if reponse.json()["probabilite"] != 0.6738:
            raise RuntimeError("Prediction differente du modele local")
        return (time.perf_counter() - debut) * 1000

    debut = time.perf_counter()
    with ThreadPoolExecutor(max_workers=clients) as groupe:
        latences = sorted(groupe.map(une, range(nombre)))
    return {
        "requetes": nombre,
        "clients": clients,
        "req_s": round(nombre / (time.perf_counter() - debut), 2),
        "mediane_ms": round(statistics.median(latences), 2),
        "p95_ms": round(latences[ceil(.95 * nombre) - 1], 2),
    }

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Mesure de l'API sur la boucle locale.")
    parser.add_argument("port", type=int)
    parser.add_argument("requetes", type=int, choices=(200, 400))
    parser.add_argument("clients", type=int, choices=(1, 20))
    args = parser.parse_args()
    print(json.dumps(mesurer(args.port, args.requetes, args.clients), indent=2))
