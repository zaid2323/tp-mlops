from fastapi import FastAPI
import joblib

from api.service import MODELE, Transaction, score

app = FastAPI()
modele = joblib.load(MODELE)


@app.get("/health")
def health():
    return {"statut": "ok"}


@app.post("/predict")
def predict(transaction: Transaction):
    probabilite = score(modele, transaction)
    return {"fraude": probabilite > 0.5, "probabilite": round(probabilite, 4)}
