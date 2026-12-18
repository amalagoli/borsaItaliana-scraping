"""
Scopri le ragioni del fallimento di questa scheda che esiste.
"""

from borsa_italiana_scraping.eccezioni import StrumentoNonRisolto
from borsa_italiana_scraping.lista_mot import catalogo_mot
from borsa_italiana_scraping.scheda import ottieni_scheda
from borsa_italiana_scraping.sessione import Sessione

bs = Sessione()

# mot_catalog = catalogo_mot(sessione=bs)

isin_critico = "BE0000340498"
url_critico = (
    "https://www.borsaitaliana.it/borsa/obbligazioni/mot/euro-obbligazioni/scheda/BE0000340498-MOTX.html?lang=it"
)
s_scheda = ottieni_scheda(isin=isin_critico, url_diretto=url_critico, sessione=bs)


# 2
isin_critico = "IT0005066144"
url_critico = "https://www.borsaitaliana.it/borsa/search/scheda.html?code=IT0005066144&mic=XMOT&lang=it"

s_scheda = ottieni_scheda(isin=isin_critico, url_diretto=url_critico, sessione=bs, lingua='it')
s_scheda = ottieni_scheda(isin=isin_critico, mic="XMOT", sessione=bs, lingua="it")

soup, url = bs.get_html_con_url(url_critico, params={"lang": "it"})

try:
    ottieni_scheda(isin=isin_critico, mic="MOTX", lingua="it")
except StrumentoNonRisolto:
    ottieni_scheda(isin=isin_critico, lingua="it")
