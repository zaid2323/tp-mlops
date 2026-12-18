from collections import deque
import logging
from pathlib import Path
import secrets
from threading import Lock
import time
import uuid

from fastapi import Depends, FastAPI, HTTPException, Security
from fastapi.security import APIKeyHeader
import joblib
import pandas as pd
from pydantic import BaseModel, ConfigDict, Field

VERSION_MODELE = "1.0.0"
MODELE = Path(__file__).resolve().parents[1] / "models" / "model.pkl"
journal = logging.getLogger("uvicorn.error")


class Transaction(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    montant: float = Field(gt=0, le=1_000_000)
    anciennete: int = Field(ge=0, le=600)
    freq_24h: int = Field(ge=0, le=500)
    nuit: int = Field(ge=0, le=1)


class Prediction(BaseModel):
    fraude: bool
    probabilite: float
    version_modele: str
    id_requete: str


def score(modele, transaction):
    donnees = pd.DataFrame([transaction.model_dump()])
    return float(modele.predict_proba(donnees)[0, 1])


def controle_acces(cle_api, limite):
    if not cle_api or limite < 1:
        raise ValueError("Configuration API_KEY ou LIMITE_PAR_MINUTE invalide")
    attendue = cle_api.encode()
    schema = APIKeyHeader(name="X-API-Key", auto_error=False)
    appels = deque()
    verrou = Lock()

    def verifier(cle: str | None = Security(schema)):
        if cle is None or not secrets.compare_digest(cle.encode(), attendue):
            raise HTTPException(401, "Cle d'API absente ou invalide")
        with verrou:
            maintenant = time.monotonic()
            while appels and maintenant - appels[0] >= 60:
                appels.popleft()
            if len(appels) >= limite:
                delai = max(1, 60 - int(maintenant - appels[0]))
                raise HTTPException(429, "Trop de requetes", {"Retry-After": str(delai)})
            appels.append(maintenant)

    return verifier


def creer_api(*, recharger=False, controle=None):
    modele = joblib.load(MODELE)
    app = FastAPI(title="API de detection de fraude", version=VERSION_MODELE)
    dependances = [Depends(controle)] if controle else []

    @app.get("/health")
    def health():
        return {"statut": "ok", "modele_charge": True}

    @app.get("/v1/model-info", dependencies=dependances)
    def model_info():
        return {"version_modele": VERSION_MODELE, "variables": list(modele.feature_names_in_)}

    @app.post("/v1/predict", response_model=Prediction, dependencies=dependances)
    def predict(transaction: Transaction):
        debut = time.perf_counter()
        probabilite = score(joblib.load(MODELE) if recharger else modele, transaction)
        identifiant = uuid.uuid4().hex
        journal.info("prediction id=%s version=%s proba=%.4f duree_ms=%.1f",
                     identifiant, VERSION_MODELE, probabilite, (time.perf_counter() - debut) * 1000)
        return Prediction(fraude=probabilite > 0.5, probabilite=round(probabilite, 4),
                          version_modele=VERSION_MODELE, id_requete=identifiant)

    return app
