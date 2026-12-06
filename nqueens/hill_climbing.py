"""Implementazione di First-Choice Hill Climbing (con e senza random restart) per N-Queens."""

from __future__ import annotations

import argparse
import random
import time

from .common import (
    Nodo,
    RisultatoRicerca,
    StatisticheCorsa,
    crea_nodo,
    formatta_risultato,
    inizializza,
    primo_vicino_accettabile,
)


def first_choice_hill_climbing(
    n: int,
    max_laterali: int = 100,
    *,
    stats: StatisticheCorsa | None = None,
) -> Nodo:
    """Cerca una configurazione (ottimo locale o globale) con First-Choice Hill Climbing.

    Esplora i vicini in ordine casuale e si sposta sul primo vicino strettamente
    migliore, oppure sul primo vicino laterale se non è stato raggiunto ``max_laterali``.
    """
    if max_laterali < 0:
        raise ValueError(f"max_laterali deve essere >= 0, ricevuto {max_laterali}.")

    nodo_corrente = crea_nodo(inizializza(n), n)
    mosse_laterali = 0
    if stats is not None:
        stats.h_iniziale = nodo_corrente.h

    while nodo_corrente.h > 0:
        vicino = primo_vicino_accettabile(
            nodo_corrente,
            n,
            permetti_laterale=(mosse_laterali < max_laterali),
        )

        if vicino is None:
            # Nessun vicino migliore (o laterale consentito): ottimo locale
            return nodo_corrente

        if vicino.h < nodo_corrente.h:
            # Mossa strettamente migliorativa
            nodo_corrente = vicino
            mosse_laterali = 0
            if stats is not None:
                stats.passi += 1
        else:
            # Mossa laterale (vicino.h == nodo_corrente.h)
            nodo_corrente = vicino
            mosse_laterali += 1
            if stats is not None:
                stats.passi += 1
                stats.mosse_laterali += 1

    return nodo_corrente  # Soluzione trovata: nodo_corrente.h == 0


def first_choice_hill_climbing_con_restart(
    n: int,
    max_laterali: int = 100,
    max_restart: int = 50,
    *,
    stats: StatisticheCorsa | None = None,
    ultimo_miglior_nodo: list[Nodo] | None = None,
) -> list[int] | None:
    """Esegue First-Choice Hill Climbing fino a trovare h == 0 o al massimo ``max_restart`` riavvii.

    Ritorna lo stato soluzione (lista di int) oppure ``None`` se nessuna soluzione è trovata.
    """
    if max_restart < 0:
        raise ValueError(f"max_restart deve essere >= 0, ricevuto {max_restart}.")

    n_restart = 0
    migliore: Nodo | None = None

    while n_restart <= max_restart:
        corsa_stats = StatisticheCorsa() if stats is not None else None
        ris = first_choice_hill_climbing(n, max_laterali, stats=corsa_stats)

        if migliore is None or ris.h < migliore.h:
            migliore = ris

        if stats is not None and corsa_stats is not None:
            if n_restart == 0:
                stats.h_iniziale = corsa_stats.h_iniziale
            stats.passi += corsa_stats.passi
            stats.mosse_laterali += corsa_stats.mosse_laterali
            stats.restart_effettuati = n_restart

        if ris.h == 0:
            if ultimo_miglior_nodo is not None:
                ultimo_miglior_nodo[:] = [ris]
            return ris.stato

        n_restart += 1

    if ultimo_miglior_nodo is not None and migliore is not None:
        ultimo_miglior_nodo[:] = [migliore]
    return None  # Non è stata trovata una soluzione


def esegui_hill_climbing(
    n: int,
    max_laterali: int = 100,
) -> RisultatoRicerca:
    """Esegue First-Choice Hill Climbing misurando tempo e statistiche."""
    stats = StatisticheCorsa()
    t0 = time.perf_counter()
    nodo = first_choice_hill_climbing(n, max_laterali=max_laterali, stats=stats)
    tempo_s = time.perf_counter() - t0
    return RisultatoRicerca(
        algoritmo="First-Choice Hill Climbing",
        n=n,
        nodo=nodo,
        risolto=(nodo.h == 0),
        tempo_s=tempo_s,
        stats=stats,
        parametri={"max_laterali": max_laterali},
    )


def esegui_hill_climbing_con_restart(
    n: int,
    max_laterali: int = 100,
    max_restart: int = 50,
) -> RisultatoRicerca:
    """Esegue First-Choice Hill Climbing con restart misurando tempo e statistiche."""
    stats = StatisticheCorsa()
    miglior_nodo_ref: list[Nodo] = []
    t0 = time.perf_counter()
    stato = first_choice_hill_climbing_con_restart(
        n,
        max_laterali=max_laterali,
        max_restart=max_restart,
        stats=stats,
        ultimo_miglior_nodo=miglior_nodo_ref,
    )
    tempo_s = time.perf_counter() - t0
    nodo_finale = crea_nodo(stato, n) if stato is not None else miglior_nodo_ref[0]
    return RisultatoRicerca(
        algoritmo="First-Choice Hill Climbing con Restart",
        n=n,
        nodo=nodo_finale,
        risolto=(stato is not None),
        tempo_s=tempo_s,
        stats=stats,
        parametri={"max_laterali": max_laterali, "max_restart": max_restart},
    )


def _main() -> None:
    parser = argparse.ArgumentParser(
        description="Esegue First-Choice Hill Climbing per il problema delle N-Regine."
    )
    parser.add_argument("-n", type=int, default=8, help="Dimensione della scacchiera N (default: 8)")
    parser.add_argument("--max-laterali", type=int, default=100, help="Limite mosse laterali consecutive")
    parser.add_argument("--restart", action="store_true", help="Abilita la variante con random restart")
    parser.add_argument("--max-restart", type=int, default=50, help="Numero massimo di restart (default: 50)")
    parser.add_argument("--seed", type=int, default=None, help="Seed opzionale per riproducibilità")
    parser.add_argument("--no-scacchiera", action="store_true", help="Non stampare la scacchiera")
    args = parser.parse_args()

    if args.seed is not None:
        random.seed(args.seed)

    if args.restart:
        risultato = esegui_hill_climbing_con_restart(
            args.n, max_laterali=args.max_laterali, max_restart=args.max_restart
        )
    else:
        risultato = esegui_hill_climbing(args.n, max_laterali=args.max_laterali)

    print(formatta_risultato(risultato, mostra_scacchiera=not args.no_scacchiera))


if __name__ == "__main__":
    _main()
