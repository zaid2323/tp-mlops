import logging
import secrets
from unittest.mock import patch

from fastapi.testclient import TestClient
import pytest

from api.main import app
from api.service import controle_acces, creer_api

BENALI = {"montant": 1800, "anciennete": 30, "freq_24h": 4, "nuit": 1}
client = TestClient(app)


def test_health():
    assert client.get("/health").json() == {"statut": "ok", "modele_charge": True}


def test_prediction_benali():
    reponse = client.post("/v1/predict", json=BENALI)
    assert reponse.status_code == 200
    resultat = reponse.json()
    assert resultat["fraude"] is True
    assert resultat["probabilite"] == 0.6738
    assert resultat["version_modele"] == "1.0.0"
    assert len(resultat["id_requete"]) == 32


def test_montant_negatif():
    assert client.post("/v1/predict", json=dict(BENALI, montant=-5)).status_code == 422


def test_champ_manquant():
    donnees = {k: v for k, v in BENALI.items() if k != "nuit"}
    assert client.post("/v1/predict", json=donnees).status_code == 422


def test_champ_inconnu():
    assert client.post("/v1/predict", json=dict(BENALI, pays="MA")).status_code == 422


@pytest.fixture
def securisee():
    cle = secrets.token_urlsafe(32)
    api = creer_api(controle=controle_acces(cle, 2))
    with TestClient(api, raise_server_exceptions=False) as test:
        yield test, {"X-API-Key": cle}


def test_cle_et_quota(securisee):
    test, entetes = securisee
    assert test.get("/health").status_code == 200
    assert test.get("/v1/model-info").status_code == 401
    assert test.get("/v1/model-info", headers={"X-API-Key": "test-invalide"}).status_code == 401
    assert test.get("/v1/model-info", headers=entetes).status_code == 200
    assert test.post("/v1/predict", json=BENALI, headers=entetes).status_code == 200
    limite = test.get("/v1/model-info", headers=entetes)
    assert limite.status_code == 429
    assert int(limite.headers["Retry-After"]) > 0


def test_validation_et_journal(securisee, caplog):
    test, entetes = securisee
    with caplog.at_level(logging.INFO, logger="uvicorn.error"):
        assert test.post("/v1/predict", json=dict(BENALI, nuit=2), headers=entetes).status_code == 422
        resultat = test.post("/v1/predict", json=BENALI, headers=entetes).json()
    assert resultat["id_requete"] in caplog.text
    assert entetes["X-API-Key"] not in caplog.text
    assert all(nom not in caplog.text for nom in BENALI)


def test_erreur_interne_discrete(securisee):
    test, entetes = securisee
    with patch("api.service.score", side_effect=RuntimeError("detail-interne-test")):
        reponse = test.post("/v1/predict", json=BENALI, headers=entetes)
    assert reponse.status_code == 500
    assert reponse.text == "Internal Server Error"
