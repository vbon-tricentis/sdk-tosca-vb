"""Recherche d'un produit sur la demo web shop Tricentis.

Verifie que la recherche "laptop" renvoie "14.1-inch Laptop" en premier resultat.
"""
import pytest


@pytest.mark.tricentis_automation(id="demowebshop-search-laptop", tags=["smoke"])
def test_search_laptop(tb):
    """Rechercher un laptop

    Ouvre la demo web shop, cherche "laptop" et verifie le premier resultat.
    """
    tb.open("https://demowebshop.tricentis.com/")
    page = tb.web.page()
    page.textbox(id="small-searchterms").input("laptop")
    page.button(value="Search").click()
    page.element(css="h2.product-title", index=1).verify("14.1-inch Laptop")
