from flask import Flask, jsonify, request
import joblib
from pydantic import ValidationError

from api.service import MODELE, Transaction, score

app = Flask(__name__)
modele = joblib.load(MODELE)


@app.get("/health")
def health():
    return jsonify(statut="ok")


@app.post("/predict")
def predict():
    try:
        transaction = Transaction.model_validate(request.get_json(silent=True))
    except ValidationError as erreur:
        return jsonify(detail=erreur.errors(include_input=False, include_context=False,
                                             include_url=False)), 422
    probabilite = score(modele, transaction)
    return jsonify(fraude=probabilite > 0.5, probabilite=round(probabilite, 4))
