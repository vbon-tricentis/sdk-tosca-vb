"""Creer une commande de vente dans SAP GUI, puis la verifier dans SAP Fiori (S/4HANA).

Scenario :
  1. SAP GUI : creer une commande standard (VA01), memoriser numero, reference client et montant net dans des buffers.
  2. Fiori "Manage Sales Orders" : retrouver la commande et comparer avec les buffers.

Chaque execution cree une nouvelle commande de test dans le systeme.
Prerequis : `tx auth`, SAP GUI avec scripting actif, et les variables d'environnement SAP_S4H_CONNECTION (nom dans
SAP Logon), SAP_S4H_FIORI_URL, SAP_S4H_USER et SAP_S4H_PASSWORD (rien de tout cela n'est ecrit dans le code).
"""
import os
import re
import time

import pytest
from tricentis_automation import Secret

SAPLOGON = r"C:\Program Files\SAP\FrontEnd\SAPGUI\saplogon.exe"
CLIENT = "100"
SOLD_TO, MATERIAL, QUANTITY = "17100001", "TG11", "2"

ITEMS = (r"/usr/tabsTAXI_TABSTRIP_OVERVIEW/tabpT\01/ssubSUBSCREEN_BODY:SAPMV45A:4400"
         r"/subSUBSCREEN_TC:SAPMV45A:4900/tblSAPMV45ATCTRL_U_ERF_AUFTRAG")
ENTER, SAVE, COMMAND = "/tbar[0]/btn[0]", "/tbar[0]/btn[11]", "/tbar[0]/okcd"


@pytest.mark.tricentis_automation(id="commande-gui-vers-fiori")
def test_commande_gui_vers_fiori(tb):
    """Creer une commande dans SAP GUI et la verifier dans Fiori

    Cree une commande de vente (VA01), memorise numero, reference et montant, puis les controle dans Manage Sales Orders."""
    user, fiori = os.environ["SAP_S4H_USER"], os.environ["SAP_S4H_FIORI_URL"]
    reference = f"TXSDK-{time.strftime('%m%d%H%M%S')}"
    tb.buffers.set("CustomerReference", reference)

    with tb.group("SAP GUI - se connecter"):
        tb.tasks.call("OpenSapConnection", {"SapLogonPath": SAPLOGON, "SapConnection": os.environ["SAP_S4H_CONNECTION"]},
                      engine="SapEngine")
        win = tb.sap.window()
        win.textbox(id="/usr/txtRSYST-MANDT").input(CLIENT)
        win.textbox(id="/usr/txtRSYST-BNAME").input(user)
        win.textbox(id="/usr/pwdRSYST-BCODE").input(Secret.from_env("SAP_S4H_PASSWORD"))
        win.textbox(id="/usr/txtRSYST-LANGU").input("EN")
        win.button(id=ENTER).click()

    try:
        with tb.group("SAP GUI - creer la commande de vente"):
            win = tb.sap.window()
            win.textbox(id=COMMAND).input("/nVA01", then="ENTER")
            win = tb.sap.window()
            win.textbox(id="/usr/ctxtVBAK-AUART").input("OR")
            win.textbox(id="/usr/ctxtVBAK-VKORG").input("1710")
            win.textbox(id="/usr/ctxtVBAK-VTWEG").input("10")
            win.textbox(id="/usr/ctxtVBAK-SPART").input("00")
            win.button(id=ENTER).click()

            win = tb.sap.window()
            win.textbox(name="VBKD-BSTKD").input(tb.buffers.get("CustomerReference"))
            win.textbox(name="KUAGV-KUNNR").input(SOLD_TO)
            row = win.table(id=ITEMS).row(index=2)  # index 1 = ligne de titre depuis la 1.x
            row.cell("Material").input(MATERIAL)
            row.cell("Order Quantity").input(QUANTITY)
            win.button(id=ENTER).click()
            win = tb.sap.window()
            win.button(id=ENTER).click()  # valide l'avertissement "free goods"

        with tb.group("SAP GUI - enregistrer et memoriser numero et montant"):
            win = tb.sap.window()
            net_value = win.textbox(name="VBAK-NETWR").read().strip()
            assert net_value, "Montant net vide avant enregistrement"
            tb.buffers.set("NetValue", net_value)
            win.button(id=SAVE).click()
            message = tb.sap.window().statusbar().read()
            match = re.search(r"(\d+) has been saved", message)
            assert match, f"Commande non enregistree : {message!r}"
            tb.buffers.set("SalesOrder", match.group(1))
    finally:
        with tb.group("SAP GUI - se deconnecter"):
            tb.sap.window().textbox(id=COMMAND).input("/nex", then="ENTER")

    order = tb.buffers.get("SalesOrder")

    with tb.group("Fiori - se connecter"):
        tb.open(fiori)
        page = tb.web.page()
        page.textbox(id="USERNAME_FIELD-inner").input(user)
        page.textbox(id="PASSWORD_FIELD-inner").input(Secret.from_env("SAP_S4H_PASSWORD"))
        page.button(id="LOGIN_LINK").click()
        page.element(id="shell-header").verify(True, prop="Visible", timeout=60000)

    with tb.group("Fiori - rechercher la commande dans Manage Sales Orders"):
        tb.open(fiori + "#SalesOrder-manage")
        page = tb.web.page()
        page.textbox(id="*listReportFilter-filterItemControl_BASIC-SalesOrder-inner").input(order, timeout=60000)
        page.button(id="*listReportFilter-btnGo").click()
        page.link(text=order).verify(True, prop="Visible", timeout=30000)

    with tb.group("Fiori - comparer avec les valeurs memorisees dans SAP GUI"):
        # Une seule ligne apres filtrage : on controle son texte complet
        line = page.element(css="[id$='responsiveTable-listUl'] tbody tr")
        for expected in (order, SOLD_TO, tb.buffers.get("CustomerReference"), tb.buffers.get("NetValue")):
            line.verify(f"*{expected}*")
        tb.screenshot_step(f"Commande {order} visible dans Fiori")

    print(f"Commande {order} | reference {reference} | montant {tb.buffers.get('NetValue')}")
