"""Monitora schede NOT FOUND che sembrano esistere"""

import datetime
from dataclasses import asdict, dataclass
from urllib.parse import urlencode

import dateparser as dp

from .lista import _MAX_PAGINE_LISTA, _PAUSA_TRA_PAGINE, _estrai_strumenti, _scarica_lista
from .sessione import Sessione

# from .tipi import StrumentoLista

# __URL_BIT_SEARCH_SAMPLE = "https://www.borsaitaliana.it/borsa/obbligazioni/advanced-search.html?market=MOT&typology=CRP&structure=1&type=5&expirydatefrom=31/12/2026&expirydateto=30/11/2031&issuer=1634&country=92&lot=1000&currency=EUR&callable=N&subordination=2&bondSectorization=ESG%20Green%20/%20Environmental,ESG%20General,ESG%20Social&lang=it"
__URL_MOT_RICERCA_EN = "https://www.borsaitaliana.it/borsa/obbligazioni/advanced-search.html"
__URL_MOT_RICERCA_IT = "https://www.borsaitaliana.it/borsa/obbligazioni/ricerca-avanzata.html"

_URL_ESEMPIO = "https://www.borsaitaliana.it/borsa/obbligazioni/advanced-search.html?market=MOT&structure=1&expirydatefrom=31/12/2026&expirydateto=30/11/2031&country=92&currency=EUR&subordination=2&lang=it&page=4"
"""
ESEMPIO URL DI RICERCA:

https://www.borsaitaliana.it/borsa/obbligazioni/advanced-search.html
market=MOT
typology=CRP
structure=1
type=5
expirydatefrom=31/12/2026
expirydateto=30/11/2031
issuer=1634
country=92
lot=1000
currency=EUR
callable=N
subordination=2
bondSectorization=ESG%20Green%20/%20Environmental,ESG%20General,ESG%20Social
lang=it"
"""


__OPTIONS_LABELS = {
    "Mercato": "market",
    "Valuta": "currency",
    "Paese": "country",
    "Tipologia": "typology",
    "Rimborso Anticipato": "callable",
    "Tipo Cedola": "type",
    "Subordinazione": "subordination",
    "Struttura": "structure",
    "Emittente": "issuer",
    "Tipologia di emissione": "bondSectorization",
}


@dataclass
class RicercaMOT:
    """
    Struttura di input per ricerca sul form di ricerca MOT.
    Vedi lista_opzioni_mot() per i possibili valori selezionabili.
    """

    # ------------------------------ #
    # Mercato
    #    lista_opzioni_mot()['Mercato']
    #
    #   "MOT"	                           "MOT"
    #   "Euronext Access Milan"	           "EXTRAMOT"
    #   "Euronext Access Milan Professi…   "EXTRAMOT-PRO"
    #   "Euronext Access Milan Professi…   "EXTRAMOT-PROCUBE"        market: str | None = None
    market: str | None = None
    # ------------------------------ #
    # Tipologia
    #    lista_opzioni_mot()['Tipologia']
    #
    #  "BNC"    'Banche'
    #  "CRP"    'Corporate'
    #  "ERI"    'Eurobonds Republic Of Italy'
    #  "SEC"    'Secured'
    #  "TSE"    'Titoli Di Stato Esteri'
    #  "TSI"    'Titoli Di Stato Italiani'
    typology: str | None = None
    # ------------------------------ #
    # Struttura
    #    lista_opzioni_mot()['Struttura']
    #
    #    "Index Linked"	         "4"
    #    "Inflation Linked"	     "6"
    #    "Plain Vanilla"	     "1"
    #    "Strutturate Su Tassi"	 "2"
    structure: str | None = None
    # ------------------------------ #
    # Tipo Cedola
    #    lista_opzioni_mot()['Tipo Cedola']
    #
    #    "Multi Coupon"          "5"
    #    "One Coupon"            "4"
    #    "Step Coupon"           "9"
    #    "Titolo Con Cedole Tf"  "1"
    #    "Titolo Con Cedole Tv"  "2"
    #    Zero Coupon"            "3"
    type: str | None = None
    # ------------------------------ #
    # Data Scadenza minima in forma dd/mm/yyyy: p.es. 31/10/2026
    expirydatefrom: datetime.date | None = None
    # ------------------------------ #
    # Data Scadenza massima in forma dd/mm/yyyy: p.es. 31/10/2026
    expirydateto: datetime.date | None = None
    # ------------------------------ #
    # Emittente
    # Per la lista corrente vedi:
    #     lista_opzioni_mot()['Emittente']
    issuer: str | None = None
    # ------------------------------ #
    # Paese
    #    lista_opzioni_mot()['Paese']
    #
    country: str | None = None
    # ------------------------------ #
    # Lotto minimo: valore numerico (float | str | None)
    lot: float | str | None = None
    # ------------------------------ #
    # Valuta
    #     lista_opzioni_mot()['Valuta']
    #
    # Il valore di default e' "EUR"
    currency: str | None = "EUR"
    # ------------------------------ #
    # Rimborso Anticipato
    #     lista_opzioni_mot()['Rimborso Anticipato']
    #
    #    Si'     S
    #    No      N
    callable: str | None = None
    # ------------------------------ #
    # Subordinazione
    #     lista_opzioni_mot()['Subordinazione']
    #
    #    Si'     "1"
    #    No      "2"
    subordination: str | None = None
    # ------------------------------ #
    # Tipologia di emissione
    #     lista_opzioni_mot()['Tipologia di emissione']
    #
    bondSectorization: str | None = None
    # ------------------------------ #


# https://www.borsaitaliana.it/borsa/obbligazioni/advanced-search.html?market=MOT&typology=CRP&structure=1&type=5&country=13&lot=1000&currency=EUR&callable=S&subordination=1&bondSectorization=ESG%20General,ESG%20Social&lang=it

# function submitSearchForm(){
# 		    var marketValue = (document.getElementById('markets')).value;
# 		var market = composeUrl("market", marketValue);
# 		    var typeValue = (document.getElementById('types')).value;
# 		var type =  composeUrl("type", typeValue);
# 		    var typologyValue = (document.getElementById('typologies')).value;
# 		var typology = composeUrl("typology", typologyValue);
# 		    var stuctureValue = (document.getElementById('structures')).value;
# 		var structure = composeUrl("structure",stuctureValue);
# 		    var datefromValue = (document.getElementById('altexpirydatefrom')).value;
# 		var expirydatefrom =  composeUrl("expirydatefrom", datefromValue);
# 		    var datetoValue =(document.getElementById('altexpirydateto')).value;
# 		var expirydateto = composeUrl("expirydateto",datetoValue);
# 		    var issuerValue = (document.getElementById('issuers')).value;
# 		var issuer = composeUrl("issuer",issuerValue);
# 		    var lotValue = (document.getElementById('lotSize')).value;
# 		var lot = composeUrl("lot",lotValue);
# 		    var countryValue = (document.getElementById('countries')).value;
# 		var country = composeUrl("country",countryValue);
# 		    var currencyValue = (document.getElementById('currencies')).value;
# 		var currency = composeUrl("currency",currencyValue);
# 		    var callableValue = (document.getElementById('callable')).value;
# 		var callable = composeUrl("callable",callableValue);
# 		    var subordinationValue = (document.getElementById('subordination')).value;
# 		var subordination = composeUrl("subordination",subordinationValue);
# 		    var sectorizationValue = (document.getElementById('hiddenSectorization')).value;
# 		var sectorization = composeUrl("bondSectorization",sectorizationValue);
# 		var lang = "it";

# 		onLoadingTableResults();
# 		var queryString = "?" + market + typology + structure + type + expirydatefrom + expirydateto + issuer + country + lot + currency + callable + subordination+ sectorization +  "lang=" + lang;
# 		jQuery('#tableResults').load('/borsa/obbligazioni/advanced-search.html' + encodeURI(queryString));
# 	}


def lista_opzioni_mot(sessione: Sessione | None = None, lingua: str = "it") -> dict:
    """
    Scarica la lista di opzioni nella forma di ricerca dal sito:
    https://www.borsaitaliana.it/borsa/obbligazioni/ricerca-avanzata.html

    Returns:
        (dict): un dizionario con la lista di opzioni nei campi della forma dove
                            esiste un menu' drop-down.
    """

    url_with_form = __URL_MOT_RICERCA_IT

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
        _drowpdown_inputs_names = [h4.get_text() for h4 in [h4t.find("h4") for h4t in div_tags]]
        _sel_labels = ["" if h4 is None else h4.attrs["id"] for h4 in [h4t.find("select") for h4t in div_tags]]
        _labels = [[t.get_text().strip() for t in opt] for opt in [h4t.find_all("option") for h4t in div_tags]]
        _values = [[t.attrs["value"].strip() for t in opt] for opt in [h4t.find_all("option") for h4t in div_tags]]
        _opt_names = [d.strip() for d in _drowpdown_inputs_names]

        n_labs = len(_labels)
        _d_options = {}
        for nl in range(n_labs):
            _opt_name = _opt_names[nl]
            _opt_sel = _sel_labels[nl]
            _opt_type = [l for l in _labels[nl] if (l.find("Cerca") < 0)]
            _vals = [v for v in _values[nl] if (v != "") and (v.find("Cerca") < 0)]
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


def _costruisci_url_ricerca_mot(parametri_ricerca: RicercaMOT | None = None) -> str:
    """
    Costruisci una URL di ricerca per obbligazioni.
    Vedi gli esempi sotto per come costruire le 'search_opts'.
    """
    url_base = __URL_MOT_RICERCA_EN
    if parametri_ricerca is None:
        search_url = url_base  # + "?page={page_num}"
    else:
        if isinstance(parametri_ricerca.bondSectorization, list):
            _bsect = ",".join([p.strip() for p in parametri_ricerca.bondSectorization])
            parametri_ricerca.bondSectorization = _bsect
        if isinstance(parametri_ricerca.expirydatefrom, datetime.datetime):
            parametri_ricerca.expirydatefrom = parametri_ricerca.expirydatefrom.stftime("%d/%m/%Y")
        if isinstance(parametri_ricerca.expirydatefrom, str):
            parametri_ricerca.expirydatefrom = dp.parse(
                parametri_ricerca.expirydatefrom, date_formats=["%Y-%m-%d", "%Y%m%d"]
            ).strftime("%d/%m/%Y")
        if isinstance(parametri_ricerca.expirydateto, str):
            parametri_ricerca.expirydateto = dp.parse(
                parametri_ricerca.expirydateto, date_formats=["%Y-%m-%d", "%Y%m%d"]
            ).strftime("%d/%m/%Y")
        if isinstance(parametri_ricerca.expirydateto, datetime.datetime):
            parametri_ricerca.expirydateto = parametri_ricerca.expirydatefrom.stftime("%d/%m/%Y")

        _search_opts = {k: v for k, v in asdict(parametri_ricerca).items() if v not in [None, "", [], {}]}
        # search_opts = dict(search_opts, page="{page_num}")
        params_str = urlencode(_search_opts)
        search_url = url_base + "?" + params_str  # + "&page={page_num}"
    return search_url


def lista_ricerca_mot(
    parametri_ricerca: RicercaMOT | None = None,
    lingua: str = "it",
    sessione: Sessione | None = None,
    pausa_tra_pagine: float = _PAUSA_TRA_PAGINE,
    max_pagine: int = _MAX_PAGINE_LISTA,
) -> dict:
    """
    Esegui una ricerca nel mercato MOT utilizzanto la interfaccia:
       https://www.borsaitaliana.it/borsa/obbligazioni/ricerca-avanzata.html

    Args:
        parametri_ricerca (RicercaMOT): una dataclass con i parametri della ricerca.
                                    Vedi esempio sotto e i commenti nella definizione
                                    della dataclass RicercaMOT per come compilare i parametri
                                    di ricerca. Vedi anche la funzione lista_opzioni_mot.
        lingua (str): 'it' Italiano - 'en' Inglese
        session (Sessione): una sessione borsa_italiana_scraping gia' aperta.
                            Se e' None, una sessione interna e' aperta.

    Returns:
        (dict) un dictionary con i risultati della ricerca.
               {"parametri": parametri_ricerca, "risultati": bond_list}
    """

    # TODO: add parametri_ricerca validator
    if isinstance(sessione, Sessione):
        _sessione = sessione
        _sessionelocale = False
    else:
        _sessione = Sessione()
        _sessionelocale = True

    bond_list = []

    try:
        _url = _costruisci_url_ricerca_mot(parametri_ricerca)
        bond_list = _scarica_lista(
            _url,
            estrattore=_estrai_strumenti,
            lingua=lingua,
            sessione=_sessione,
            nome_lista="Ricerca MOT",
            pausa_tra_pagine=pausa_tra_pagine,
            max_pagine=max_pagine,
        )
    finally:
        if _sessionelocale:
            _sessione.chiudi()
    return {"parametri": parametri_ricerca, "risultati": bond_list}
