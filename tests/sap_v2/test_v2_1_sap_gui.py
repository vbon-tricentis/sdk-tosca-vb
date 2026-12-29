"""V2, test 1 sur 2 : creer la commande dans SAP GUI et publier les valeurs pour le test 2."""
import os
import re
import time

import pytest
from tricentis_automation import Secret

from partage import consommer, effacer, publier

SAPLOGON = r"C:\Program Files\SAP\FrontEnd\SAPGUI\saplogon.exe"
CLIENT = "100"
SOLD_TO, MATERIAL, QUANTITY = "17100001", "TG11", "2"

ITEMS = (r"/usr/tabsTAXI_TABSTRIP_OVERVIEW/tabpT\01/ssubSUBSCREEN_BODY:SAPMV45A:4400"
         r"/subSUBSCREEN_TC:SAPMV45A:4900/tblSAPMV45ATCTRL_U_ERF_AUFTRAG")
ENTER, SAVE, COMMAND = "/tbar[0]/btn[0]", "/tbar[0]/btn[11]", "/tbar[0]/okcd"


@pytest.mark.tricentis_automation(id="v2-commande-sap-gui")
def test_1_creer_commande_sap_gui(tb):
    """V2 1-2 Creer la commande dans SAP GUI

    Cree une commande de vente et publie numero, reference et montant."""
    effacer()  # evite qu'un echec laisse la valeur du run precedent
    user = os.environ["SAP_S4H_USER"]
    reference = f"TXSDK-{time.strftime('%m%d%H%M%S')}"

    # Parametre de playlist {CP[demo]} : le SDK le lit dans la variable TOSCA_CP_DEMO
    demo = os.environ.get("TOSCA_CP_DEMO", "")

    # DIAGNOSTIC TEMPORAIRE : ou le Cloud met-il le parametre ? Noms seulement, valeurs uniquement pour "demo"
    import json
    import sys
    from pathlib import Path
    hit = lambda text: "demo" in text.lower() or "hello" in text.lower()
    (Path.home() / "tosca_diag.json").write_text(json.dumps({
        "noms": sorted(os.environ),
        "variables_demo": {k: v[:60] for k, v in os.environ.items() if k.lower().endswith("demo") or "hello valentin" in v},
        "arguments": [a[:120] for a in sys.argv if hit(a)],
        "nb_arguments": len(sys.argv),
    }, indent=1), encoding="utf-8")

    with tb.step(f"Parametre demo : {demo or 'absent'}"):
        if demo:
            reference = f"{reference} {demo}"[:35]  # la reference client SAP est limitee a 35 caracteres
        tb.buffers.set("CustomerReference", reference)

    with tb.step("SAP GUI - se connecter"):
        tb.tasks.call("OpenSapConnection", {"SapLogonPath": SAPLOGON, "SapConnection": os.environ["SAP_S4H_CONNECTION"]},
                      engine="SapEngine")
        win = tb.sap.window()
        win.textbox(id="/usr/txtRSYST-MANDT").input(CLIENT)
        win.textbox(id="/usr/txtRSYST-BNAME").input(user)
        win.textbox(id="/usr/pwdRSYST-BCODE").input(Secret.from_env("SAP_S4H_PASSWORD"))
        win.textbox(id="/usr/txtRSYST-LANGU").input("EN")
        win.button(id=ENTER).click()

    try:
        with tb.step("SAP GUI - creer la commande de vente"):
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
            row = win.table(id=ITEMS).row(index=1)
            row.cell("Material").input(MATERIAL)
            row.cell("Order Quantity").input(QUANTITY)
            win.button(id=ENTER).click()
            win = tb.sap.window()
            win.button(id=ENTER).click()  # valide l'avertissement "free goods"

        with tb.step("SAP GUI - enregistrer et memoriser numero et montant"):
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
        with tb.step("SAP GUI - se deconnecter"):
            tb.sap.window().textbox(id=COMMAND).input("/nex", then="ENTER")

    with tb.step("Publier les valeurs pour le test Fiori"):
        publier({name: tb.buffers.get(name) for name in ("SalesOrder", "CustomerReference", "NetValue")})
    print(f"Commande {tb.buffers.get('SalesOrder')} publiee")
