#!/usr/bin/env python3
"""Benchmark comparativo degli algoritmi di ricerca locale per il problema N-Queens."""

from __future__ import annotations

import argparse
import random
import statistics
from collections.abc import Callable

from nqueens.common import RisultatoRicerca
from nqueens.hill_climbing import (
    esegui_hill_climbing,
    esegui_hill_climbing_con_restart,
)
from nqueens.simulated_annealing import esegui_simulated_annealing
from nqueens.steepest_descent import (
    esegui_steepest_descent,
    esegui_steepest_descent_con_restart,
)


def valuta_algoritmo(
    nome: str,
    esegui_fn: Callable[[], RisultatoRicerca],
    prove: int,
) -> dict[str, float | str]:
    """Esegue ``prove`` corse indipendenti e calcola statistiche aggregate."""
    risultati = [esegui_fn() for _ in range(prove)]
    successi = sum(1 for r in risultati if r.risolto)

    return {
        "algoritmo": nome,
        "successo_pct": (successi / prove) * 100.0,
        "h_finale_medio": statistics.fmean(r.nodo.h for r in risultati),
        "passi_medi": statistics.fmean(r.stats.passi for r in risultati),
        "laterali_medi": statistics.fmean(r.stats.mosse_laterali for r in risultati),
        "restart_medi": statistics.fmean(r.stats.restart_effettuati for r in risultati),
        "peggiorative_medie": statistics.fmean(
            r.stats.mosse_peggiorative for r in risultati
        ),
        "tempo_medio_ms": statistics.fmean(r.tempo_s * 1000.0 for r in risultati),
    }


def stampa_tabella_markdown(n: int, prove: int, righe: list[dict[str, float | str]]) -> None:
    """Stampa i risultati di un benchmark in formato Markdown pulito."""
    print(f"\n### N = {n} ({prove} prove per algoritmo)\n")
    print(
        "| Algoritmo | Successo (%) | h fin. medio | Passi medi | "
        "Mosse lat. medie | Restart medi | Peggiorative medie | Tempo medio (ms) |"
    )
    print(
        "|---|---:|---:|---:|---:|---:|---:|---:|"
    )
    for riga in righe:
        nome = str(riga["algoritmo"])
        restart_col = (
            f"{riga['restart_medi']:.2f}" if "restart" in nome.lower() else "-"
        )
        pegg_col = (
            f"{riga['peggiorative_medie']:.1f}"
            if "annealing" in nome.lower()
            else "-"
        )
        print(
            f"| {nome} | {riga['successo_pct']:.1f}% | {riga['h_finale_medio']:.2f} | "
            f"{riga['passi_medi']:.1f} | {riga['laterali_medi']:.1f} | "
            f"{restart_col} | {pegg_col} | {riga['tempo_medio_ms']:.2f} |"
        )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Confronta le prestazioni degli algoritmi N-Queens su più dimensioni e prove."
    )
    parser.add_argument(
        "--n",
        type=int,
        nargs="+",
        default=[4, 8, 12, 16],
        help="Lista dei valori di N da testare (default: 4 8 12 16).",
    )
    parser.add_argument(
        "--prove",
        type=int,
        default=30,
        help="Numero di esecuzioni indipendenti per ogni coppia (algoritmo, N) (default: 30).",
    )
    parser.add_argument(
        "--max-laterali",
        type=int,
        default=100,
        help="Limite mosse laterali consecutive (default: 100).",
    )
    parser.add_argument(
        "--max-restart",
        type=int,
        default=50,
        help="Numero massimo di random restart (default: 50).",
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
        help="Fattore alpha per Simulated Annealing (default: 0.999).",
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
        default=42,
        help="Seed per riproducibilità del benchmark (default: 42).",
    )
    args = parser.parse_args()

    if args.prove < 1:
        raise ValueError("--prove deve essere >= 1.")

    random.seed(args.seed)

    print("BENCHMARK COMPARATIVO N-QUEENS")
    print(
        f"Parametri: max_laterali={args.max_laterali}, max_restart={args.max_restart}, "
        f"T_0={args.t_iniziale}, alpha={args.alpha}, T_min={args.t_min}, seed={args.seed}"
    )

    for n in args.n:
        algoritmi: list[tuple[str, Callable[[], RisultatoRicerca]]] = [
            (
                "Steepest Descent",
                lambda n=n: esegui_steepest_descent(n, max_laterali=args.max_laterali),
            ),
            (
                "Steepest Descent + Restart",
                lambda n=n: esegui_steepest_descent_con_restart(
                    n, max_laterali=args.max_laterali, max_restart=args.max_restart
                ),
            ),
            (
                "First-Choice Hill Climbing",
                lambda n=n: esegui_hill_climbing(n, max_laterali=args.max_laterali),
            ),
            (
                "First-Choice Hill Climbing + Restart",
                lambda n=n: esegui_hill_climbing_con_restart(
                    n, max_laterali=args.max_laterali, max_restart=args.max_restart
                ),
            ),
            (
                "Simulated Annealing",
                lambda n=n: esegui_simulated_annealing(
                    n,
                    t_iniziale=args.t_iniziale,
                    alpha=args.alpha,
                    t_min=args.t_min,
                ),
            ),
        ]

        righe = [valuta_algoritmo(nome, fn, args.prove) for nome, fn in algoritmi]
        stampa_tabella_markdown(n, args.prove, righe)


if __name__ == "__main__":
    main()
