"""Ricerca obbligazioni EuroTLX"""

import datetime
import dateparser as dp
from dataclasses import asdict, dataclass
from urllib.parse import urlencode

from .lista import (
    _MAX_PAGINE_LISTA,
    _PAUSA_TRA_PAGINE,
    _estrai_strumenti,
    _scarica_lista,
)
from .sessione import Sessione

# from .tipi import StrumentoLista

__URL_ETLX_RICERCA_BASE = "https://www.borsaitaliana.it/borsa/obbligazioni/eurotlx/ricerca-avanzata.html"

__URL_ETLX_RISULTATI_BASE = "https://www.borsaitaliana.it/borsa/obbligazioni/eurotlx/ricerca-avanzata/risultati.html"

__OPTIONS_LABELS = {
    "Tipologia": "category",
    "Valuta": "currency",
    "Emittente": "issuer",
    "Tipologia di emissione": "bondSectorization",
}

# COME VIENE FORMATA LA URL DI RICERCA
# function submitSearchForm(){
# 		    var categoryValue = (document.getElementById('category')).value;
# 		var category = composeUrl("category", categoryValue);
# 		    var datefromValue = (document.getElementById('altExpirationDateFrom')).value;
# 		var expirydatefrom =  composeUrl("expirationDateFrom", datefromValue);
# 		    var datetoValue =(document.getElementById('altExpirationDateTo')).value;
# 		var expirydateto = composeUrl("expirationDateTo",datetoValue);
# 		    var isinValue = (document.getElementById('isin')).value;
# 		var isin = composeUrl("isin",isinValue);
# 		    var issuerValue = (document.getElementById('issuer')).value;
# 		var issuer = composeUrl("issuer",issuerValue);
# 		    var currencyValue = (document.getElementById('currency')).value;
# 		var currency = composeUrl("currency",currencyValue);
# 		    var sectorizationValue = (document.getElementById('hiddenSectorization')).value;
# 		var sectorization = composeUrl("bondSectorization",sectorizationValue);
#
# 		onLoadingTableResults();
# 		var queryString = "?" + category + expirydatefrom + expirydateto + isin + issuer + currency + sectorization + "lang=" + lang;
# 		jQuery('#tableResults').load('/borsa/obbligazioni/eurotlx/ricerca-avanzata/risultati.html' + encodeURI(queryString));


@dataclass
class RicercaETLX:
    """
    Struttura di input per ricerca sul form di ricerca EuroTLX.
    Vedi lista_opzioni_etlx() per i possibili valori selezionabili.
    """

    # ------------------------------ #
    # Tipologia
    #    lista_opzioni_etls()['Tipologia']
    #
    #  'ABS'
    #  'ABS STS'
    #  'ABS STS Sintetiche'
    #  'ABS Sintetiche'
    #  'Altri Titoli di Debito'
    #  'Altri Titoli di Stato Europei'
    #  'Altri Titoli di Stato Italiani'
    #  'BOBL'
    #  'BTAN'
    #  etc ...
    category: str | None = None
    # ------------------------------ #
    # Valuta
    #     lista_opzioni_etlx()['Valuta']
    #
    # Il valore di default e' "EUR"
    currency: str | None = ("EUR",)
    # ------------------------------ #
    # Tipologia di emissione
    #     lista_opzioni_etlx()['Tipologia di emissione']
    #
    bondSectorization: str | None = None
    # ------------------------------ #
    # ------------------------------ #
    # Data Scadenza minima in forma YYYYMMDD: p.es. 20271130
    expirationDateFrom: datetime.date | None = None
    # ------------------------------ #
    # Data Scadenza massima in forma YYYYMMDD: p.es. 20271130
    expirationDateTo: datetime.date | None = None
    # ------------------------------ #


def lista_opzioni_etlx(sessione: Sessione | None = None, lingua: str = "it") -> dict:
    """Scarica la lista di opzioni nella forma di ricerca"""

    url_with_form = __URL_ETLX_RICERCA_BASE

    _params = {"lang": lingua}

    if not isinstance(sessione, Sessione):
        _sessione = Sessione()
        _sessionelocale = True
    else:
        _sessione = sessione
        _sessionelocale = False

    try:
        soup = _sessione.get_html(url_with_form, _params)

        div_tags = soup.find_all("div", class_="m-form__dropdown")
        _drowpdown_inputs_names = [h4.get_text().strip() for h4 in [h4t.find("h4") for h4t in div_tags]]
        _sel_labels = ["" if h4 is None else h4.attrs["id"].strip() for h4 in [h4t.find("select") for h4t in div_tags]]
        _labels = [[t.get_text().strip() for t in opt] for opt in [h4t.find_all("option") for h4t in div_tags]]
        _values = [[t.attrs["value"].strip() for t in opt] for opt in [h4t.find_all("option") for h4t in div_tags]]

        n_labs = len(_labels)
        _d_options = {}
        for nl in range(n_labs):
            _opt_name = _drowpdown_inputs_names[nl].strip()
            _opt_sel = _sel_labels[nl].strip()
            _opt_type = [l.strip() for l in _labels[nl] if (l.find("Cerca") < 0)]
            _vals = [v.strip() for v in _values[nl] if (v != "") and (v.find("Cerca") < 0)]
            if _vals:
                _opts_dict_tmp = {
                    "opzione": _opt_name,
                    "elemento_opzione": __OPTIONS_LABELS.get(_opt_name),
                    "titolo_opzione": _opt_sel,
                    "selection_label": _opt_type,
                    "selection": _vals,
                }
                _d_options[_opt_name] = _opts_dict_tmp
        _d_out = {
            k: {
                "opzione": d["opzione"],
                "elemento_url": d["elemento_opzione"],
                "elemento_js": d["titolo_opzione"],
                "selezione": dict(zip(d["selection_label"], d["selection"])),
            }
            for k, d in _d_options.items()
        }
        return _d_out
    finally:
        if _sessionelocale:
            _sessione.chiudi()


# ?category=BOT&expirationDateFrom=20271130&expirationDateTo=20321130&currency=EUR&lang=it
def _costruisci_url_ricerca_etlx(parametri_ricerca: RicercaETLX | None = None) -> str:
    """Costruisci una URL di ricerca per obbligazioni"""

    if parametri_ricerca is None:
        _search_url = __URL_ETLX_RISULTATI_BASE
    else:
        if isinstance(parametri_ricerca.bondSectorization, list):
            _bsect = ",".join([p.strip() for p in parametri_ricerca.bondSectorization])
            parametri_ricerca.bondSectorization = _bsect
        if isinstance(parametri_ricerca.expirationDateFrom, datetime.datetime):
            parametri_ricerca.expirationDateFrom = parametri_ricerca.expirationDateFrom.stftime("%Y%m%d")
        if isinstance(parametri_ricerca.expirationDateFrom, str):
            parametri_ricerca.expirationDateFrom = dp.parse(
                parametri_ricerca.expirationDateFrom, date_formats=["%Y-%m-%d", "%Y%m%d"]
            ).strftime("%Y%m%d")
        if isinstance(parametri_ricerca.expirationDateTo, str):
            parametri_ricerca.expirationDateTo = dp.parse(
                parametri_ricerca.expirationDateTo, date_formats=["%Y-%m-%d", "%Y%m%d"]
            ).strftime("%Y%m%d")
        if isinstance(parametri_ricerca.expirationDateTo, datetime.datetime):
            parametri_ricerca.expirationDateTo = parametri_ricerca.expirationDateFrom.stftime("%Y%m%d")

        _search_opts = {k: v for k, v in asdict(parametri_ricerca).items() if v not in [None, "", [], {}]}
        _search_url = __URL_ETLX_RISULTATI_BASE + "?" + urlencode(_search_opts)
    return _search_url


def lista_ricerca_etlx(
    parametri_ricerca: dict | None = None,
    lingua: str = "it",
    sessione: Sessione | None = None,
    pausa_tra_pagine: float = _PAUSA_TRA_PAGINE,
    max_pagine: int = _MAX_PAGINE_LISTA,
) -> dict:
    """
    Raccogli la lista di obbligazioni per una ricerca su EuroTLX.
    La scheda di ricerca e' al link:
    https://www.borsaitaliana.it/borsa/obbligazioni/eurotlx/ricerca-avanzata.html

    Args:
        parametri_ricerca (RicercaETLX): una dataclass con i parametri della ricerca.
                                    Vedi esempio sotto e i commenti nella definizione
                                    della dataclass RicercaMOT per come compilare i parametri
                                    di ricerca. Vedi anche la funzione lista_opzioni_etlx.
        lingua (str): 'it' Italiano - 'en' Inglese
        sessione (Sessione): una sessione gia' aperta di borsa_italiana_scraping.
                             Se e' ``None`` una sessione interna e' aperta.

    Returns:
        (dict) un dictionary con i risultati della ricerca.
               {"parametri": parametri_ricerca, "risultati": bond_list}

    """

    # TODO: add search_options validator
    _bond_list = []

    if isinstance(sessione, Sessione):
        _sessione = sessione
        _sessionelocale = False
    else:
        _sessione = Sessione()
        _sessionelocale = True

    try:
        _url = _costruisci_url_ricerca_etlx(parametri_ricerca)
        _bond_list = _scarica_lista(
            _url,
            estrattore=_estrai_strumenti,
            lingua=lingua,
            sessione=_sessione,
            nome_lista="Ricerca ETLX",
            pausa_tra_pagine=pausa_tra_pagine,
            max_pagine=max_pagine,
        )

    finally:
        if _sessionelocale:
            _sessione.chiudi()
    return {"parametri": parametri_ricerca, "risultati": _bond_list}
