"""Scraping delle liste strumenti (BTP, BOT, ecc.) da Borsa Italiana."""

import urllib
from dataclasses import asdict

from borsa_italiana_scraping.lista_mot import catalogo_mot
from borsa_italiana_scraping.ricerca_etlx import (
    RicercaETLX,
    _costruisci_url_ricerca_etlx,
    lista_opzioni_etlx,
    lista_ricerca_etlx,
)
from borsa_italiana_scraping.ricerca_obbligazioni import (
    RicercaMOT,
    _costruisci_url_ricerca_mot,
    lista_opzioni_mot,
    lista_ricerca_mot,
)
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


DO_MOT: bool = False
if DO_MOT:
    d_opzioni_mot = lista_opzioni_mot(sessione=s_bit)

    parametri_ricerca_mot = RicercaMOT()
    parametri_ricerca_mot.market = "EXTRAMOT"  #    EXTRAMOT    Euronext Access Milan
    parametri_ricerca_mot.typology = "CRP"  #       CRP         Corporate
    parametri_ricerca_mot.structure = 1  #          1           Plain Vanilla
    parametri_ricerca_mot.issuer = None  #          1108        Telekom Finanzmanagement
    parametri_ricerca_mot.country = None  #         13          Austria
    parametri_ricerca_mot.lot = "100000"
    parametri_ricerca_mot.subordination = 2  #      2           Subordinazione: No
    parametri_ricerca_mot.currency = "EUR"
    parametri_ricerca_mot.expirydatefrom = "2026-11-30"
    parametri_ricerca_mot.expirydateto = "2031-12-31"
    parametri_ricerca_mot.bondSectorization = None  # Example: ["ESG General", "ESG Social"]

    url_ricerca_mot = _costruisci_url_ricerca_mot(parametri_ricerca_mot)

    mot_ricerca_listings = lista_ricerca_mot(parametri_ricerca_mot, lingua="it", sessione=s_bit)
    print(len(mot_ricerca_listings["risultati"]))
    #  mot_ricerca_listings
    # {'parametri': RicercaMOT(market='EXTRAMOT', typology='CRP', structure=1, type=None, expirydatefrom='01/12/2026', expirydateto='31/12/2026', issuer='1108', country=13, lot=100000, currency='EUR', callable=None, subordination=2, bondSectorization=None),
    # 'risultati': [StrumentoLista(isin='XS1405762805', nome='Telekom Finm Tf 1,5% Dc26 Call Eur', ultimo_prezzo=None, cedola=Decimal('1.50'), scadenza=datetime.date(2026, 12, 7), mic='MOTX', link='https://www.borsaitaliana.it/borsa/search/scheda.html?code=XS1405762805&mic=XMOT&lang=it')]}

# ---------------------------------------------------------------------------- #

# ---------------------------------------------------------------------------- #
# SCARICA RICERCA SU ETLX
d_etlx_opzioni = lista_opzioni_etlx()

DO_ETLX: bool = False
if DO_ETLX:

    opzioni_ricerca_etlx = RicercaETLX()
    opzioni_ricerca_etlx.category = None  # "CORPORATE_BONDS"
    opzioni_ricerca_etlx.currency = "EUR"
    opzioni_ricerca_etlx.bondSectorization = ["ESG General", "ESG Social"]
    opzioni_ricerca_etlx.expirationDateFrom = "2027-12-31"
    opzioni_ricerca_etlx.expirationDateTo = "2031-12-31"

    query_url = _costruisci_url_ricerca_etlx(opzioni_ricerca_etlx)

    etlx_ricerca_listings = lista_ricerca_etlx(opzioni_ricerca_etlx, sessione=s_bit)
    print([f.scadenza.strftime("%Y-%m-%d") for f in etlx_ricerca_listings["risultati"]])
    # ---------------------------------------------------------------------------- #

DO_SCHEDA: bool = True
if DO_SCHEDA:
    opzioni_ricerca_bond = RicercaETLX()
    opzioni_ricerca_bond.category = "T-BONDS"  # "CORPORATE_BONDS"
    opzioni_ricerca_bond.currency = "USD"
    opzioni_ricerca_bond.bondSectorization = None
    opzioni_ricerca_bond.expirationDateFrom = None
    opzioni_ricerca_bond.expirationDateTo = None

    query_url = _costruisci_url_ricerca_etlx(opzioni_ricerca_bond)

    etlx_tbond_listings = lista_ricerca_etlx(opzioni_ricerca_bond, sessione=s_bit)
    print([f.scadenza.strftime("%Y-%m-%d") for f in etlx_tbond_listings["risultati"]])
    isin_bond: str = "US912803GY33"

    url_bond = next(s.link for s in etlx_tbond_listings["risultati"] if s.isin == isin_bond)

    scheda_bond = ottieni_scheda(
        isin=isin_bond,
        # mic="MOTX",
        # platform="ETLX",
        url_diretto=url_bond,
        lingua="it",
        sessione=s_bit,
    )
    print(scheda_bond)
