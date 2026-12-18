from django.conf import settings
from django.shortcuts import render
import requests

from .forms import TransactionForm
from .models import Verification


def verifier(request):
    formulaire = TransactionForm(request.POST if request.method == "POST" else None)
    resultat = erreur = None
    statut = 200
    if request.method == "POST":
        if formulaire.is_valid():
            donnees = formulaire.cleaned_data
            try:
                reponse = requests.post(settings.API_URL.rstrip("/") + "/v1/predict",
                                        json={**donnees, "nuit": int(donnees["nuit"])},
                                        headers={"X-API-Key": settings.API_KEY}, timeout=5,
                                        allow_redirects=False)
                reponse.raise_for_status()
                contenu = reponse.json()
                champs = ("fraude", "probabilite", "version_modele", "id_requete")
                prediction = {nom: contenu[nom] for nom in champs}
            except (requests.RequestException, ValueError, KeyError, TypeError):
                erreur = "Service de prédiction indisponible, réessayez plus tard."
                statut = 503
            else:
                resultat = Verification.objects.create(**donnees, **prediction)
        else:
            statut = 422
    return render(request, "fraude/verifier.html",
                  {"formulaire": formulaire, "resultat": resultat, "erreur": erreur}, status=statut)
