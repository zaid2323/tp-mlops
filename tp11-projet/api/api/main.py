import os

from fastapi.middleware.cors import CORSMiddleware

from .service import controle_acces, creer_api, journal

origines = [x.strip() for x in os.getenv("ORIGINES_WEB", "").split(",") if x.strip()]
if "*" in origines:
    raise ValueError("ORIGINES_WEB doit contenir des origines explicites")
app = creer_api(controle=controle_acces(
    os.environ["API_KEY"], int(os.getenv("LIMITE_PAR_MINUTE", "60"))
))
app.add_middleware(CORSMiddleware, allow_origins=origines,
                   allow_methods=["GET", "POST"], allow_headers=["X-API-Key", "Content-Type"])
journal.info("Origines Web autorisees : %s", origines)
