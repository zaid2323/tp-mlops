from flask import Flask, render_template, request
import joblib
from pydantic import ValidationError

from api.api.service import MODELE, Transaction, score

app = Flask(__name__)
modele = joblib.load(MODELE)


@app.route("/", methods=["GET", "POST"])
def verifier():
    values = {"montant": "1800", "anciennete": "30", "freq_24h": "4", "nuit": True}
    resultat = erreur = None
    if request.method == "POST":
        values = {nom: request.form.get(nom, "") for nom in ("montant", "anciennete", "freq_24h")}
        values["nuit"] = "nuit" in request.form
        try:
            transaction = Transaction.model_validate({**values, "nuit": int(values["nuit"])})
        except ValidationError:
            erreur = "Vérifiez le montant, l’ancienneté et la fréquence."
        else:
            probabilite = score(modele, transaction)
            resultat = {"fraude": probabilite > 0.5, "probabilite": f"{probabilite:.4f}"}
    return render_template("verifier.html", valeurs=values, resultat=resultat, erreur=erreur), 422 if erreur else 200
