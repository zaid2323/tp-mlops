from django import forms


class TransactionForm(forms.Form):
    montant = forms.FloatField(label="Montant (MAD)", min_value=0.01, max_value=1_000_000, initial=1800)
    anciennete = forms.IntegerField(label="Ancienneté (mois)", min_value=0, max_value=600, initial=30)
    freq_24h = forms.IntegerField(label="Opérations sur 24 h", min_value=0, max_value=500, initial=4)
    nuit = forms.BooleanField(label="Opération de nuit", required=False, initial=True)
