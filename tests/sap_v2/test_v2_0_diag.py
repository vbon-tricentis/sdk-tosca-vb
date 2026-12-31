"""DIAGNOSTIC TEMPORAIRE : sous quel nom le parametre de playlist demo arrive-t-il ?"""
import os
from importlib.metadata import version

import pytest


@pytest.mark.tricentis_automation(id="diag-parametre-demo")
def test_0_diagnostic_parametre(tb):
    """V2 0 Diagnostic parametre demo

    Affiche la version du SDK et les variables qui portent le parametre demo."""
    with tb.group(f"SDK {version('tricentis-automation-sdk')}"):
        pass
    for name in ("TOSCA_CP_DEMO", "TOSCA_OVERRIDE_DEMO", "DEMO"):
        with tb.group(f"{name} = {os.environ.get(name, 'absente')}"):
            pass
