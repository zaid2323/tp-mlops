import os

from .service import controle_acces, creer_api

app = creer_api(controle=controle_acces(
    os.environ["API_KEY"], int(os.getenv("LIMITE_PAR_MINUTE", "60"))
))
