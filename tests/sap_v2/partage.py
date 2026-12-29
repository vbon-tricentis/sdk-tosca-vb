"""Passer des valeurs d'un test a l'autre par un fichier local au PC de l'agent.

Meme PC et meme utilisateur Windows obligatoires. Jamais de mot de passe dans ce fichier.
Dans Tosca Cloud, les valeurs sont marquees avec l'identifiant du run : le lecteur attend
celles de son propre run, jamais celles d'un ancien run. Le test SAP GUI doit pouvoir tourner
avant ou pendant l'attente : un agent qui execute Fiori seul en premier finit en echec.
"""
import json
import os
import time
from pathlib import Path

FICHIER = Path.home() / "tosca_buffers_v2.json"
AGE_MAX = 3600  # secondes : au-dela, la valeur est consideree comme perimee
ATTENTE_MAX = 240  # secondes : temps laisse au test SAP GUI du meme run


def _run():
    return os.environ.get("TOSCA_EXECUTIONRUNID", "")


def _ecrire(data):
    # Ecriture puis renommage : le lecteur ne voit jamais un fichier a moitie ecrit
    temporaire = FICHIER.with_suffix(".tmp")
    temporaire.write_text(json.dumps(data), encoding="utf-8")
    temporaire.replace(FICHIER)


def _lire():
    try:
        return json.loads(FICHIER.read_text(encoding="utf-8"))
    except (FileNotFoundError, PermissionError):
        return None


def publier(valeurs):
    _ecrire({"date": time.time(), "run": _run(), "lu": False, "valeurs": valeurs})


def effacer():
    FICHIER.unlink(missing_ok=True)


def consommer():
    """Rend les valeurs une seule fois.

    Dans Tosca Cloud : attend celles du run en cours. En local (pas d'identifiant de run) :
    echoue tout de suite si elles sont absentes. Echoue aussi si elles sont deja lues ou trop anciennes.
    """
    run = _run()
    fin = time.monotonic() + (ATTENTE_MAX if run else 0)
    while True:
        data = _lire()
        if data and (not run or data.get("run") == run):
            break
        assert time.monotonic() < fin, (
            "Aucune valeur publiee pour ce run : lancer le test SAP GUI "
            "avant celui-ci"
        )
        time.sleep(3)
    assert not data["lu"], "Valeurs deja utilisees : relancer le test SAP GUI"
    assert time.time() - data["date"] < AGE_MAX, "Valeurs perimees : relancer le test SAP GUI"
    data["lu"] = True
    _ecrire(data)
    return data["valeurs"]
