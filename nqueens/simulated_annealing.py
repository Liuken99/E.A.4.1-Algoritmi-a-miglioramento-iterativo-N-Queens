"""Implementazione di Simulated Annealing con cooling schedule geometrico per N-Queens."""

from __future__ import annotations

import argparse
import math
import random
import time

from .common import (
    Nodo,
    RisultatoRicerca,
    StatisticheCorsa,
    crea_nodo,
    formatta_risultato,
    inizializza,
    vicino_casuale,
)


def velocita_raffredd(
    t: int,
    t_iniziale: float,
    alpha: float,
    t_min: float,
) -> float:
    """Mappa il passo ``t`` alla temperatura ``T`` con decadimento geometrico.

    Formula: ``T(t) = T_iniziale * (alpha ** t)``.
    Sotto ``t_min`` ritorna ``0.0`` per far terminare l'algoritmo.
    """
    if t < 0:
        raise ValueError(f"Il passo t deve essere >= 0, ricevuto {t}.")
    if t_iniziale <= 0:
        raise ValueError(f"t_iniziale deve essere > 0, ricevuto {t_iniziale}.")
    if not (0.0 < alpha < 1.0):
        raise ValueError(f"alpha deve essere compreso in (0, 1), ricevuto {alpha}.")
    if t_min <= 0:
        raise ValueError(f"t_min deve essere > 0, ricevuto {t_min}.")

    temperatura = t_iniziale * (alpha**t)
    if temperatura < t_min:
        return 0.0
    return temperatura


def simulated_annealing(
    n: int,
    t_iniziale: float = 10.0,
    alpha: float = 0.999,
    t_min: float = 1e-3,
    *,
    stats: StatisticheCorsa | None = None,
) -> Nodo:
    """Cerca una soluzione per N-Queens utilizzando Simulated Annealing.

    Ritorna il nodo soluzione (``h == 0``) oppure l'ultimo nodo raggiunto quando ``T == 0``.
    """
    nodo_corrente = crea_nodo(inizializza(n), n)
    t = 0
    if stats is not None:
        stats.h_iniziale = nodo_corrente.h

    while nodo_corrente.h > 0:
        temperatura = velocita_raffredd(t, t_iniziale, alpha, t_min)
        if temperatura == 0.0:
            if stats is not None:
                stats.iterazioni = t
            return nodo_corrente  # Temperatura esaurita: ritorno lo stato raggiunto

        vicino = vicino_casuale(nodo_corrente, n)

        if vicino.h <= nodo_corrente.h:
            # Mossa migliorativa (o laterale, dove delta_E = 0 => e^0 = 1)
            if stats is not None:
                stats.passi += 1
                if vicino.h == nodo_corrente.h:
                    stats.mosse_laterali += 1
            nodo_corrente = vicino
        else:
            # Mossa peggiorativa: calcolo delta_E > 0 e accetto con prob. e^(-delta_E / T)
            delta_e = vicino.h - nodo_corrente.h
            prob = math.exp(-delta_e / temperatura)
            p = random.random()
            if p < prob:
                nodo_corrente = vicino
                if stats is not None:
                    stats.passi += 1
                    stats.mosse_peggiorative += 1

        t += 1

    if stats is not None:
        stats.iterazioni = t
    return nodo_corrente  # Soluzione trovata: nodo_corrente.h == 0


def esegui_simulated_annealing(
    n: int,
    t_iniziale: float = 10.0,
    alpha: float = 0.999,
    t_min: float = 1e-3,
) -> RisultatoRicerca:
    """Esegue Simulated Annealing misurando tempo e statistiche."""
    stats = StatisticheCorsa()
    t0 = time.perf_counter()
    nodo = simulated_annealing(
        n,
        t_iniziale=t_iniziale,
        alpha=alpha,
        t_min=t_min,
        stats=stats,
    )
    tempo_s = time.perf_counter() - t0
    return RisultatoRicerca(
        algoritmo="Simulated Annealing",
        n=n,
        nodo=nodo,
        risolto=(nodo.h == 0),
        tempo_s=tempo_s,
        stats=stats,
        parametri={
            "T_iniziale": t_iniziale,
            "alpha": alpha,
            "T_min": t_min,
        },
    )


def _main() -> None:
    parser = argparse.ArgumentParser(
        description="Esegue Simulated Annealing per il problema delle N-Regine."
    )
    parser.add_argument("-n", type=int, default=8, help="Dimensione della scacchiera N (default: 8)")
    parser.add_argument("--t-iniziale", type=float, default=10.0, help="Temperatura iniziale T_0 (default: 10.0)")
    parser.add_argument("--alpha", type=float, default=0.999, help="Fattore di decadimento geometrico (default: 0.999)")
    parser.add_argument("--t-min", type=float, default=1e-3, help="Soglia minima temperatura T_min (default: 0.001)")
    parser.add_argument("--seed", type=int, default=None, help="Seed opzionale per riproducibilità")
    parser.add_argument("--no-scacchiera", action="store_true", help="Non stampare la scacchiera")
    args = parser.parse_args()

    if args.seed is not None:
        random.seed(args.seed)

    risultato = esegui_simulated_annealing(
        args.n,
        t_iniziale=args.t_iniziale,
        alpha=args.alpha,
        t_min=args.t_min,
    )
    print(formatta_risultato(risultato, mostra_scacchiera=not args.no_scacchiera))


if __name__ == "__main__":
    _main()
