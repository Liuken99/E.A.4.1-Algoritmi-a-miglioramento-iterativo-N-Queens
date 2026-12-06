#!/usr/bin/env python3
"""Entry point CLI per eseguire gli algoritmi di ricerca locale su N-Queens."""

from __future__ import annotations

import argparse
import random
from collections.abc import Callable

from nqueens.common import RisultatoRicerca, formatta_risultato, verifica_soluzione
from nqueens.hill_climbing import (
    esegui_hill_climbing,
    esegui_hill_climbing_con_restart,
)
from nqueens.simulated_annealing import esegui_simulated_annealing
from nqueens.steepest_descent import (
    esegui_steepest_descent,
    esegui_steepest_descent_con_restart,
)


def _stampa_riepilogo(risultati: list[RisultatoRicerca]) -> None:
    """Stampa una tabella riepilogativa compatta per il confronto tra algoritmi."""
    print("\nRIEPILOGO ESECUZIONE")
    intestazione = (
        f"{'Algoritmo':<38} | {'Risolto':^7} | {'h fin.':>6} | "
        f"{'Passi':>6} | {'Lat.':>5} | {'Restart':>7} | {'Tempo (ms)':>10}"
    )
    print("-" * len(intestazione))
    print(intestazione)
    print("-" * len(intestazione))

    for r in risultati:
        esito = "SI" if r.risolto else "NO"
        restart_str = (
            str(r.stats.restart_effettuati)
            if "restart" in r.algoritmo.lower()
            else "-"
        )
        print(
            f"{r.algoritmo:<38} | {esito:^7} | {r.nodo.h:>6d} | "
            f"{r.stats.passi:>6d} | {r.stats.mosse_laterali:>5d} | "
            f"{restart_str:>7} | {r.tempo_s * 1000:>10.3f}"
        )

    print("-" * len(intestazione))


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Risolutore N-Queens con Steepest Descent, First-Choice Hill Climbing e Simulated Annealing."
    )
    parser.add_argument(
        "-n",
        type=int,
        default=8,
        help="Dimensione della scacchiera N (default: 8).",
    )
    parser.add_argument(
        "-a",
        "--algoritmo",
        choices=[
            "all",
            "steepest",
            "steepest-restart",
            "hill-climbing",
            "hill-climbing-restart",
            "simulated-annealing",
        ],
        default="all",
        help="Algoritmo da eseguire (default: all).",
    )
    parser.add_argument(
        "--max-laterali",
        type=int,
        default=100,
        help="Limite di mosse laterali consecutive per Steepest Descent e Hill Climbing (default: 100).",
    )
    parser.add_argument(
        "--max-restart",
        type=int,
        default=50,
        help="Numero massimo di random restart per le varianti con restart (default: 50).",
    )
    parser.add_argument(
        "--t-iniziale",
        type=float,
        default=10.0,
        help="Temperatura iniziale T_0 per Simulated Annealing (default: 10.0).",
    )
    parser.add_argument(
        "--alpha",
        type=float,
        default=0.999,
        help="Fattore di decadimento geometrico alpha per Simulated Annealing (default: 0.999).",
    )
    parser.add_argument(
        "--t-min",
        type=float,
        default=1e-3,
        help="Temperatura minima T_min per Simulated Annealing (default: 0.001).",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Seed opzionale per rendere riproducibili le esecuzioni.",
    )
    parser.add_argument(
        "--no-scacchiera",
        action="store_true",
        help="Nasconde la stampa grafica della scacchiera.",
    )
    parser.add_argument(
        "--ascii",
        action="store_true",
        help="Usa solo caratteri ASCII per la scacchiera.",
    )
    args = parser.parse_args()

    runners: dict[str, Callable[[], RisultatoRicerca]] = {
        "steepest": lambda: esegui_steepest_descent(
            args.n, max_laterali=args.max_laterali
        ),
        "steepest-restart": lambda: esegui_steepest_descent_con_restart(
            args.n, max_laterali=args.max_laterali, max_restart=args.max_restart
        ),
        "hill-climbing": lambda: esegui_hill_climbing(
            args.n, max_laterali=args.max_laterali
        ),
        "hill-climbing-restart": lambda: esegui_hill_climbing_con_restart(
            args.n, max_laterali=args.max_laterali, max_restart=args.max_restart
        ),
        "simulated-annealing": lambda: esegui_simulated_annealing(
            args.n,
            t_iniziale=args.t_iniziale,
            alpha=args.alpha,
            t_min=args.t_min,
        ),
    }

    selezionati = list(runners.keys()) if args.algoritmo == "all" else [args.algoritmo]

    if args.seed is not None:
        random.seed(args.seed)

    risultati: list[RisultatoRicerca] = []
    for chiave in selezionati:
        risultato = runners[chiave]()
        if risultato.risolto and not verifica_soluzione(risultato.nodo.stato):
            raise RuntimeError(
                f"Errore interno: stato marcato come risolto non valido per {risultato.algoritmo}."
            )
        risultati.append(risultato)
        print(
            formatta_risultato(
                risultato,
                mostra_scacchiera=not args.no_scacchiera,
                use_unicode=not args.ascii,
            )
        )
        print()

    if len(risultati) > 1:
        _stampa_riepilogo(risultati)


if __name__ == "__main__":
    main()
