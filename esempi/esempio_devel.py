"""Scraping delle liste strumenti (BTP, BOT, ecc.) da Borsa Italiana."""

from dataclasses import asdict
import urllib

from borsa_italiana_scraping.lista_mot import catalogo_mot
from borsa_italiana_scraping.ricerca_etlx import (
    RicercaETLX,
    _costruisci_url_ricerca_etlx,
    lista_opzioni_etlx,
    lista_ricerca_etlx,
)
from borsa_italiana_scraping.ricerca_obbligazioni import RicercaMOT, lista_opzioni_mot, lista_ricerca_mot
from borsa_italiana_scraping.scheda import ottieni_scheda
from borsa_italiana_scraping.sessione import Sessione


# ------------------------------------------------------------------
#
# Costruisci una url con i parametri inclusi.
#
# Costruisci la url con i parametri inclusi. Questa modifica e'
# applicata per sostenere richieste da url che gia' contengono
# gia' dei parametri (per esempio le url di ricerca da ricerca_mot
# e ricerca_etlx).
# ------------------------------------------------------------------
def _appendi_parametri_url(url: str | None = None, parametri: dict | None = None) -> str:
    """
    Aggiungi/modifica parametri in una URL anche se una URL ha gia' parametri di ricerca.
    Se un parametro esiste, viene modificato. Questa funzione viene usata al posto di passare
    il dict di parametri a sessione.het_html.

    Args:
        url (str): la URL da modificare. Puo' contenere altri parametri o no.
        parametry (dict): i paramteri da aggiungere alla URL in forma &key=value

    Per esempio:
        url = 'https://www.borsaitaliana.it/borsa/obbligazioni/eurotlx/ricerca-avanzata/risultati.html?category=T-BONDS&currency=USD'
        parametri = {"lang": 'it', "page": "3"}
    ritorna:
        'https://www.borsaitaliana.it/borsa/obbligazioni/eurotlx/ricerca-avanzata/risultati.html?category=T-BONDS&currency=USD&lang=it&page=3'

    """
    if not parametri:
        return url

    _url_parsed = urllib.parse.urlparse(url)

    # Questo va aggiunto per non far fallire i tests che usano sessioni fake.
    if not all([_url_parsed.scheme, _url_parsed.netloc]):
        _parametri_encode = urllib.parse.urlencode(parametri)
        return url + "?" + _parametri_encode

    _pairs = [
        (name, item)
        for name, item in urllib.parse.parse_qsl(_url_parsed.query, keep_blank_values=True)
        if name not in list(parametri.keys())
    ]

    _nothing = [_pairs.append((k, parametri.get(k))) for k in parametri]

    return urllib.parse.urlunsplit(
        (
            _url_parsed.scheme,
            _url_parsed.netloc,
            _url_parsed.path,
            urllib.parse.urlencode(_pairs),
            _url_parsed.fragment,
        )
    )


s_bit = Sessione()

do_cat: bool = False
if do_cat:
    # ---------------------------------------------------------------------------- #
    # SCARICA CATALOGO DI OBBLIGAZINI MOT
    d_mot = catalogo_mot(lingua="it", sessione=s_bit, verbose=True)
    print([len(v) for k, v in d_mot.items()])
    # ---------------------------------------------------------------------------- #

    # ---------------------------------------------------------------------------- #
    # SCARICA RICERCA SU MOT
    d_opzioni_mot = lista_opzioni_mot(sessione=s_bit)

do_mot: bool = False
if do_mot:
    parametri_ricerca_mot = RicercaMOT()
    parametri_ricerca_mot.market = "EXTRAMOT"
    parametri_ricerca_mot.currency = "EUR"

    mot_ricerca_listings = lista_ricerca_mot(parametri_ricerca_mot, sessione=s_bit)
    print(len(mot_ricerca_listings["risultati"]))
# ---------------------------------------------------------------------------- #

# ---------------------------------------------------------------------------- #
# SCARICA RICERCA SU ETLX
do_etlx: bool = False
if do_etlx:
    d_etlx_opzioni = lista_opzioni_etlx()

    opzioni_ricerca_etlx = RicercaETLX()
    opzioni_ricerca_etlx.category = "T-BONDS"
    opzioni_ricerca_etlx.currency = "USD"

    query_url = _costruisci_url_ricerca_etlx(opzioni_ricerca_etlx)

    etlx_ricerca_listings = lista_ricerca_etlx(opzioni_ricerca_etlx, sessione=s_bit)
    # ---------------------------------------------------------------------------- #

do_scheda: bool = True
if do_scheda:
    isin_us_bond = "US912803GY33"

    url_us_bond = [s.link for s in etlx_ricerca_listings["risultati"] if s.isin == isin_us_bond]

    scheda_us_bond = ottieni_scheda(
        isin=isin_us_bond,
        # mic="MOTX",
        # platform="ETLX",
        url_diretto=url_us_bond[0],
        lingua="it",
        sessione=s_bit,
    )
    print(scheda_us_bond)
