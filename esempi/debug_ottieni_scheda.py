"""
Scopri le ragioni del fallimento di questa scheda che esiste.
"""

from borsa_italiana_scraping.scheda import ottieni_scheda

isin_critico = "BE0000340498"
url_critico = (
    "https://www.borsaitaliana.it/borsa/obbligazioni/mot/euro-obbligazioni/scheda/BE0000340498-MOTX.html?lang=it"
)

s_scheda = ottieni_scheda(isin=isin_critico, url_diretto=url_critico)
