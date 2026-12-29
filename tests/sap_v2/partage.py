"""Passer des valeurs d'un test a l'autre par un fichier local au PC de l'agent.

Meme PC et meme utilisateur Windows obligatoires. Jamais de mot de passe dans ce fichier.
"""
import json
import time
from pathlib import Path

FICHIER = Path.home() / "tosca_buffers_v2.json"
AGE_MAX = 3600  # secondes : au-dela, la valeur est consideree comme perimee


def publier(valeurs):
    FICHIER.write_text(json.dumps({"date": time.time(), "lu": False, "valeurs": valeurs}), encoding="utf-8")


def effacer():
    FICHIER.unlink(missing_ok=True)


def consommer():
    """Rend les valeurs une seule fois ; echoue si elles sont absentes, deja lues ou trop anciennes."""
    assert FICHIER.exists(), "Aucune valeur publiee : lancer d'abord le test SAP GUI"
    data = json.loads(FICHIER.read_text(encoding="utf-8"))
    assert not data["lu"], "Valeurs deja utilisees : relancer le test SAP GUI"
    assert time.time() - data["date"] < AGE_MAX, "Valeurs perimees : relancer le test SAP GUI"
    data["lu"] = True
    FICHIER.write_text(json.dumps(data), encoding="utf-8")
    return data["valeurs"]
