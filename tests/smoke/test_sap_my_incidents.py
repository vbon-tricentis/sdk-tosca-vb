"""Creer un incident dans My Incidents (SAP Internet Demo System) et verifier qu'il existe.

Se connecte a SAP Solution Manager (A4H) avec BAUERA, cree un incident fictif de type SMIN, memorise son numero dans le
buffer IncidentNumber, puis controle sa presence dans la liste "Mes incidents".

Le mot de passe est lu dans la variable d'environnement SAP_DEMO_PASSWORD du PC de l'agent (jamais dans le depot).
"""
import time

from tricentis_automation import Secret, V

URL = "https://solman.almdemo.com/sap/bc/ui2/flp"
USER = "BAUERA"
INC_NUMBER = "application-Action-SMMyIncidents-component---detail--incidentNumberForm"

# Une ligne de la liste UI5 ne reagit pas au clic TBox : on declenche son evenement "press".
SELECT_TYPE_SMIN = (
    "var id=document.querySelector('[id*=IncidentTypeSelectionTable]').id.replace(/-listUl$/,'');"
    "var t=sap.ui.getCore().byId(id);"
    "var it=t.getItems().filter(function(i){return i.$().text().indexOf('SMIN')>=0})[0];"
    "t.fireItemPress({listItem:it}); it.firePress(); return 'ok';"
)


def test_creer_et_verifier_incident(tb):
    """Creer un incident dans My Incidents et verifier qu'il existe.

    Cree un incident fictif, memorise son numero dans le buffer IncidentNumber, puis controle sa presence dans la liste.
    """
    title = f"TEST AUTO Tosca SDK {time.strftime('%Y%m%d-%H%M%S')}"  # valeur bidon, unique

    with tb.step("Se connecter au Launchpad Solution Manager"):
        tb.open(URL)
        page = tb.web.page()
        page.textbox(id="USERNAME_FIELD-inner").input(USER)
        page.textbox(id="PASSWORD_FIELD-inner").input(Secret.from_env("SAP_DEMO_PASSWORD"))
        page.button(id="LOGIN_LINK").click()
        page.link(inner_text="Mes incidents*", visible=True).verify(True, prop="Visible", timeout=60000)

    with tb.step("Ouvrir Mes incidents"):
        page.javascript("location.hash='#Action-SMMyIncidents'")
        create = page.button(id="application-Action-SMMyIncidents-component---master--create-button", visible=True)
        create.verify(True, prop="Visible", timeout=60000)

    with tb.step("Creer un incident de type SMIN avec des valeurs fictives"):
        create.click()
        page.table(id='{REGEX["^__xmlview\\d+--IncidentTypeSelectionTable$"]}', visible=True).verify(
            True, prop="Visible", timeout=30000)
        page.javascript(SELECT_TYPE_SMIN)
        page.textbox(id='{REGEX["^__xmlview\\d+--ShortText-inner$"]}', visible=True).input(title)
        page.textbox(id='{REGEX["^__xmlview\\d+--Description-inner$"]}', visible=True).input(
            "Incident de test automatique, donnees fictives.")
        page.button(params={"Text": "Créer"}, visible=True).click()

    with tb.step("Memoriser le numero d'incident dans un buffer"):
        page.element(inner_text=title, visible=True, index=1).verify(True, prop="Visible", timeout=60000)
        page.button(id="application-Action-SMMyIncidents-component---detail--infoFilter-icon").click()
        number = page.label(id=INC_NUMBER, visible=True).read()
        assert number.isdigit(), f"Numero d'incident inattendu : {number!r}"
        # Etape TBox SetBuffer : le numero genere par SAP est stocke dans le buffer IncidentNumber (visible dans les logs Tosca)
        tb.tasks.set_buffer({"IncidentNumber": number})

    with tb.step("Verifier que l'incident figure dans Mes incidents"):
        tb.open(URL)
        page = tb.web.page()
        page.javascript("location.hash='#Action-SMMyIncidents'")
        page.element(inner_text=title, visible=True, index=1).verify(True, prop="Visible", timeout=60000)
        page.element(inner_text=title, visible=True, index=1).click()
        page.button(id="application-Action-SMMyIncidents-component---detail--infoFilter-icon").click()
        # Verification TBox : le numero affiche doit etre egal au buffer (visible dans les logs Tosca)
        page.label(id=INC_NUMBER, visible=True).verify(V.raw("{B[IncidentNumber]}"))
        tb.screenshot("Incident " + tb.buffers.get("IncidentNumber") + " present")


