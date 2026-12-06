"""Funzioni comuni, strutture dati, strategie di scelta del vicino e visualizzazione per N-Queens."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass, field


@dataclass
class Nodo:
    """Rappresenta uno stato del problema N-Queens e il relativo numero di conflitti h."""

    stato: list[int]
    h: int


@dataclass
class StatisticheCorsa:
    """Metriche raccolte durante l'esecuzione di un algoritmo di ricerca locale."""

    h_iniziale: int = 0
    passi: int = 0
    mosse_laterali: int = 0
    mosse_peggiorative: int = 0
    restart_effettuati: int = 0
    iterazioni: int = 0


@dataclass
class RisultatoRicerca:
    """Risultato completo di una ricerca, comprensivo di nodo finale e statistiche."""

    algoritmo: str
    n: int
    nodo: Nodo
    risolto: bool
    tempo_s: float
    stats: StatisticheCorsa = field(default_factory=StatisticheCorsa)
    parametri: dict[str, int | float] = field(default_factory=dict)


# =============================================================================
# FUNZIONI COMUNI
# =============================================================================


def inizializza(n: int) -> list[int]:
    """Inizializza uno stato casuale per il problema delle N-Regine.

    Lo stato è una lista monodimensionale di lunghezza ``n`` in cui l'elemento
    ``S[c]`` rappresenta la riga (``0 <= S[c] < n``) della regina nella colonna ``c``.
    """
    if n < 1:
        raise ValueError(f"N deve essere >= 1, ricevuto {n}.")
    return [random.randint(0, n - 1) for _ in range(n)]


def conflitti(stato: list[int], n: int | None = None) -> int:
    """Ritorna il numero di coppie di regine in conflitto (stessa riga o stessa diagonale)."""
    lunghezza = len(stato) if n is None else n
    num_conflitti = 0

    for c1 in range(lunghezza - 1):
        r1 = stato[c1]
        for c2 in range(c1 + 1, lunghezza):
            r2 = stato[c2]
            if r1 == r2 or abs(r1 - r2) == (c2 - c1):
                num_conflitti += 1

    return num_conflitti


def crea_nodo(stato: list[int], n: int | None = None) -> Nodo:
    """Crea e ritorna un Nodo composto da ``(stato, h)``, dove ``h`` è il numero di conflitti."""
    return Nodo(stato=stato, h=conflitti(stato, n))


def verifica_soluzione(stato: list[int] | None) -> bool:
    """Verifica che uno stato sia una configurazione valida senza conflitti."""
    if stato is None or len(stato) == 0:
        return False
    n = len(stato)
    if any(not (0 <= r < n) for r in stato):
        return False
    return conflitti(stato, n) == 0


# =============================================================================
# STRATEGIE DI SCELTA DEL VICINO
# =============================================================================


def miglior_vicino(nodo_corrente: Nodo, n: int) -> Nodo:
    """Ritorna il miglior vicino tra tutte le mosse possibili di una singola regina.

    In caso di parità tra più vicini con lo stesso ``h`` minimo, ne sceglie uno casualmente.
    Utilizzato da Steepest Descent.
    """
    if n < 2:
        raise ValueError("Impossibile generare vicini per N < 2.")

    h_minima = math.inf
    nodi_migliori: list[Nodo] = []

    for c in range(n):
        riga_corrente = nodo_corrente.stato[c]
        for r in range(n):
            if r != riga_corrente:
                s_vicino = nodo_corrente.stato.copy()
                s_vicino[c] = r
                h_vicino = conflitti(s_vicino, n)

                if h_vicino < h_minima:
                    h_minima = h_vicino
                    nodi_migliori = [Nodo(stato=s_vicino, h=h_vicino)]
                elif h_vicino == h_minima:
                    nodi_migliori.append(Nodo(stato=s_vicino, h=h_vicino))

    return random.choice(nodi_migliori)


def primo_vicino_accettabile(
    nodo_corrente: Nodo,
    n: int,
    permetti_laterale: bool,
) -> Nodo | None:
    """Genera le mosse possibili in ordine casuale e ritorna il primo vicino accettabile.

    Ritorna il primo vicino strettamente migliore (``vicino.h < nodo_corrente.h``),
    oppure anche un vicino con lo stesso valore di ``h`` se ``permetti_laterale`` è ``True``.
    Ritorna ``None`` se non esiste alcun vicino accettabile.
    Utilizzato da First-Choice Hill Climbing.
    """
    if n < 2:
        return None

    mosse = [
        (c, r)
        for c in range(n)
        for r in range(n)
        if r != nodo_corrente.stato[c]
    ]
    random.shuffle(mosse)

    for c, r in mosse:
        s_vicino = nodo_corrente.stato.copy()
        s_vicino[c] = r
        vicino = crea_nodo(s_vicino, n)

        if vicino.h < nodo_corrente.h:
            return vicino
        if permetti_laterale and vicino.h == nodo_corrente.h:
            return vicino

    return None


def vicino_casuale(nodo_corrente: Nodo, n: int) -> Nodo:
    """Sceglie e ritorna un vicino casuale spostando una regina in una nuova riga.

    Utilizzato da Simulated Annealing.
    """
    if n < 2:
        raise ValueError("Impossibile generare un vicino casuale per N < 2.")

    c = random.randint(0, n - 1)
    riga_corrente = nodo_corrente.stato[c]

    r = random.randint(0, n - 1)
    while r == riga_corrente:
        r = random.randint(0, n - 1)

    s_vicino = nodo_corrente.stato.copy()
    s_vicino[c] = r
    return crea_nodo(s_vicino, n)


# =============================================================================
# VISUALIZZAZIONE E STAMPA
# =============================================================================


def formatta_scacchiera(stato: list[int], use_unicode: bool = True) -> str:
    """Restituisce una rappresentazione testuale della scacchiera N x N."""
    n = len(stato)
    if n == 0:
        return "(scacchiera vuota)"

    regina = "♛" if use_unicode else "Q"
    vuota = "·" if use_unicode else "."
    larghezza_indice = max(2, len(str(n - 1)))

    if use_unicode:
        bordo_sup = " " * (larghezza_indice + 1) + "┌" + "───" * n + "┐"
        bordo_inf = " " * (larghezza_indice + 1) + "└" + "───" * n + "┘"
        barra = "│"
    else:
        bordo_sup = " " * (larghezza_indice + 1) + "+" + "---" * n + "+"
        bordo_inf = bordo_sup
        barra = "|"

    intestazione_colonne = (
        " " * (larghezza_indice + 2)
        + "".join(f"{c:^3d}" for c in range(n))
    )

    righe = [intestazione_colonne, bordo_sup]
    for r in range(n):
        celle = "".join(
            f" {regina} " if stato[c] == r else f" {vuota} "
            for c in range(n)
        )
        righe.append(f"{r:>{larghezza_indice}d} {barra}{celle}{barra}")
    righe.append(bordo_inf)
    return "\n".join(righe)


def formatta_risultato(
    risultato: RisultatoRicerca,
    mostra_scacchiera: bool = True,
    use_unicode: bool = True,
) -> str:
    """Formatta un report leggibile con stato, scacchiera e statistiche di esecuzione."""
    stato_esito = "SOLUZIONE TROVATA (h = 0)" if risultato.risolto else (
        f"OTTIMO LOCALE / NON RISOLTO (h = {risultato.nodo.h})"
    )
    linea = "=" * 64
    righe = [
        linea,
        f"Algoritmo : {risultato.algoritmo}",
        f"N         : {risultato.n}",
        f"Esito     : {stato_esito}",
    ]

    if risultato.parametri:
        params_str = ", ".join(f"{k}={v}" for k, v in risultato.parametri.items())
        righe.append(f"Parametri : {params_str}")

    righe.extend(
        [
            f"Stato S   : {risultato.nodo.stato}",
            f"Conflitti : h_iniziale = {risultato.stats.h_iniziale} -> h_finale = {risultato.nodo.h}",
            f"Passi     : {risultato.stats.passi} (mosse laterali: {risultato.stats.mosse_laterali})",
        ]
    )

    if risultato.stats.mosse_peggiorative > 0 or risultato.stats.iterazioni > 0:
        righe.append(
            f"Dettagli  : iterazioni = {risultato.stats.iterazioni}, "
            f"mosse peggiorative accettate = {risultato.stats.mosse_peggiorative}"
        )

    if "restart" in risultato.algoritmo.lower():
        righe.append(f"Restart   : {risultato.stats.restart_effettuati}")

    righe.append(f"Tempo     : {risultato.tempo_s * 1000:.3f} ms")
    righe.append(linea)

    if mostra_scacchiera:
        righe.append(formatta_scacchiera(risultato.nodo.stato, use_unicode=use_unicode))

    return "\n".join(righe)
