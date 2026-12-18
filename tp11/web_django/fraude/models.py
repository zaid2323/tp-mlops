from django.db import models


class Verification(models.Model):
    montant = models.FloatField()
    anciennete = models.PositiveIntegerField()
    freq_24h = models.PositiveIntegerField()
    nuit = models.BooleanField()
    fraude = models.BooleanField()
    probabilite = models.FloatField()
    version_modele = models.CharField(max_length=24)
    id_requete = models.CharField(max_length=64, unique=True)
    date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.id_requete
