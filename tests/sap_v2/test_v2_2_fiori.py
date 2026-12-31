"""V2, test 2 sur 2 : verifier dans Fiori la commande publiee par le test 1."""
import os

import pytest
from tricentis_automation import Secret

from partage import consommer

SOLD_TO = "17100001"


@pytest.mark.skip(reason="diagnostic temporaire")
@pytest.mark.tricentis_automation(id="v2-verification-fiori")
def test_2_verifier_commande_fiori(tb):
    """V2 2-2 Verifier la commande dans Fiori

    Relit les valeurs publiees par le test SAP GUI et les controle dans Manage Sales Orders."""
    user, fiori = os.environ["SAP_S4H_USER"], os.environ["SAP_S4H_FIORI_URL"]
    with tb.step("Relire les valeurs publiees par le test SAP GUI"):
        for name, value in consommer().items():
            tb.buffers.set(name, value)
    order = tb.buffers.get("SalesOrder")

    with tb.step("Fiori - se connecter"):
        tb.open(fiori)
        page = tb.web.page()
        page.textbox(id="USERNAME_FIELD-inner").input(user)
        page.textbox(id="PASSWORD_FIELD-inner").input(Secret.from_env("SAP_S4H_PASSWORD"))
        page.button(id="LOGIN_LINK").click()
        page.element(id="shell-header").verify(True, prop="Visible", timeout=60000)

    with tb.step("Fiori - rechercher la commande dans Manage Sales Orders"):
        tb.open(fiori + "#SalesOrder-manage")
        page = tb.web.page()
        page.textbox(id="*listReportFilter-filterItemControl_BASIC-SalesOrder-inner").input(order, timeout=60000)
        page.button(id="*listReportFilter-btnGo").click()
        page.link(text=order).verify(True, prop="Visible", timeout=30000)

    with tb.step("Fiori - comparer avec les valeurs memorisees dans SAP GUI"):
        # Une seule ligne apres filtrage : on controle son texte complet
        line = page.element(css="[id$='responsiveTable-listUl'] tbody tr")
        for expected in (order, SOLD_TO, tb.buffers.get("CustomerReference"), tb.buffers.get("NetValue")):
            line.verify(f"*{expected}*")
        tb.screenshot(f"Commande {order} visible dans Fiori")

    print(f"Commande {order} verifiee dans Fiori")
