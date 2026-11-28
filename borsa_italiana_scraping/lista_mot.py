"""Scraping delle liste strumenti (BTP, BOT, ecc.) dal MOT di Borsa Italiana."""

from .lista import (
    _MAX_PAGINE_LISTA,
    _PAUSA_TRA_PAGINE,
    _estrai_green_social,
    _estrai_strumenti,
    _scarica_lista,
)
from .sessione import Sessione
from .tipi import StrumentoGreenSocial, StrumentoLista

_URL_BORSA_ITALIANA = "https://www.borsaitaliana.it"


_MOT_MARKETS_URLS = {
    "Domestic MOT": "https://www.borsaitaliana.it/borsa/obbligazioni/mot/obbligazioni-euro/lista.html",
    "Euro MOT": "https://www.borsaitaliana.it/borsa/obbligazioni/mot/euro-obbligazioni/lista.html",
    "BOT": "https://www.borsaitaliana.it/borsa/obbligazioni/mot/bot/lista.html",
    "BTP": "https://www.borsaitaliana.it/borsa/obbligazioni/mot/bot/lista.html",
    "CCT": "https://www.borsaitaliana.it/borsa/obbligazioni/mot/cct/lista.html",
    "CTZ": "https://www.borsaitaliana.it/borsa/obbligazioni/mot/ctz/lista.html",
    "Green & Social Bond": "https://www.borsaitaliana.it/borsa/obbligazioni/green-e-social-bond/lista.html",
}

_MOT_MARKETS_EXTRACTORS = {
    "Domestic MOT": _estrai_strumenti,
    "Euro MOT": _estrai_strumenti,
    "BOT": _estrai_strumenti,
    "BTP": _estrai_strumenti,
    "CCT": _estrai_strumenti,
    "CTZ": _estrai_strumenti,
    "Green & Social Bond": _estrai_green_social,
}


def lista_mot_obbligazioni(
    mercato: str = "BTP",
    lingua: str = "en",
    sessione: Sessione | None = None,
    *,
    pausa_tra_pagine: float = _PAUSA_TRA_PAGINE,
    max_pagine: int = _MAX_PAGINE_LISTA,
) -> list[StrumentoLista | StrumentoGreenSocial]:
    """Ottiene la lista degli strumenti nelle categorie di obbligazioni MOT."""
    if mercato not in [m for m in _MOT_MARKETS_URLS]:
        raise ValueError(f"mercato deve essere uno di: {[m for m in _MOT_MARKETS_URLS]}")
    if lingua not in ("it", "en"):
        raise ValueError("lingua deve essere 'it' oppure 'en'")
    if pausa_tra_pagine < 0:
        raise ValueError("pausa_tra_pagine non può essere negativa")
    if not isinstance(max_pagine, int):
        raise TypeError("max_pagine deve essere un intero")
    if max_pagine < 1:
        raise ValueError("max_pagine deve essere almeno 1")

    sessione_locale = sessione is None
    if sessione_locale:
        _sessione = Sessione()
    else:
        _sessione = sessione

    try:
        return _scarica_lista(
            _MOT_MARKETS_URLS[mercato],
            _MOT_MARKETS_EXTRACTORS[mercato],
            lingua,
            _sessione,
            nome_lista=mercato,
            pausa_tra_pagine=pausa_tra_pagine,
            max_pagine=max_pagine,
        )
    finally:
        if sessione_locale:
            _sessione.chiudi()


def catalogo_mot(
    lingua: str = "it",
    sessione: Sessione | None = None,
    pausa_tra_pagine: float = _PAUSA_TRA_PAGINE,
    max_pagine: int = _MAX_PAGINE_LISTA,
    verbose: bool = False,
) -> dict:
    """
    Crea un catalogo dei principali mercati MOT.
    Le URLs sono del tipo: https://www.borsaitaliana.it/borsa/obbligazioni/{mercato_}/lista.html
    dove mercato_ e' uno di:
        "Domestic": "mot/obbligazioni-euro",
        "Euro": "mot/euro-obbligazioni",
        "Bot": "mot/bot",
        "Btp": "mot/btp",
        "CCT": "mot/cct",
        "Green e Social Bond": "green-e-social-bond"

    Args:
        lingua (str): 'it' per italiano - 'en' per inglese.
        sessione (Sessione): una sessione di borsa_italiana_scraping
                             gia' aperta, o None (apre una sessione interna).
        pausa_tra_pagine (float): la pausa, in secondi, tra una pagina e un'altra.

    Returns:s
        Un Polars dataframe con la lista dei prodotti trovati.
    """
    lingua = lingua.lower()
    if lingua not in ("it", "en"):
        raise ValueError("lingua deve essere 'it' oppure 'en'")
    if pausa_tra_pagine < 0:
        raise ValueError("pausa_tra_pagine non può essere negativa")
    if not isinstance(max_pagine, int):
        raise TypeError("max_pagine deve essere un intero")
    if max_pagine < 1:
        raise ValueError("max_pagine deve essere almeno 1")

    sessione_locale = sessione is None
    if sessione_locale:
        sessione_ = Sessione()
    else:
        sessione_ = sessione

    try:
        d_cat: dict = {}
        for i, mercato in enumerate(_MOT_MARKETS_URLS):
            if verbose:
                print(f"Scaricando lista per il mercato: {mercato}")
            bond_list = lista_mot_obbligazioni(
                mercato,
                lingua=lingua.lower(),
                sessione=sessione_,
                pausa_tra_pagine=pausa_tra_pagine,
                max_pagine=max_pagine,
            )
            d_cat[mercato] = bond_list
    finally:
        if sessione_locale:
            sessione_.chiudi()
    return d_cat
