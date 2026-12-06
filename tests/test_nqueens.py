"""Test unitari per il pacchetto nqueens."""

from __future__ import annotations

import math
import random
import unittest

from nqueens.common import (
    Nodo,
    conflitti,
    crea_nodo,
    formatta_scacchiera,
    inizializza,
    miglior_vicino,
    primo_vicino_accettabile,
    verifica_soluzione,
    vicino_casuale,
)
from nqueens.hill_climbing import (
    first_choice_hill_climbing,
    first_choice_hill_climbing_con_restart,
)
from nqueens.simulated_annealing import simulated_annealing, velocita_raffredd
from nqueens.steepest_descent import steepest_descent, steepest_descent_con_restart


class TestFunzioniComuni(unittest.TestCase):
    def test_inizializza_lunghezza_e_range(self) -> None:
        random.seed(123)
        stato = inizializza(8)
        self.assertEqual(len(stato), 8)
        self.assertTrue(all(0 <= r < 8 for r in stato))

    def test_inizializza_invalido(self) -> None:
        with self.assertRaises(ValueError):
            inizializza(0)

    def test_conflitti_soluzione_valida_4_regine(self) -> None:
        # Soluzione nota per N=4: [1, 3, 0, 2]
        self.assertEqual(conflitti([1, 3, 0, 2], 4), 0)
        self.assertTrue(verifica_soluzione([1, 3, 0, 2]))

    def test_conflitti_tutte_stessa_riga(self) -> None:
        # 4 regine sulla stessa riga -> C(4, 2) = 6 conflitti
        self.assertEqual(conflitti([0, 0, 0, 0], 4), 6)
        self.assertFalse(verifica_soluzione([0, 0, 0, 0]))

    def test_conflitti_diagonale_principale(self) -> None:
        # 4 regine sulla diagonale principale -> C(4, 2) = 6 conflitti
        self.assertEqual(conflitti([0, 1, 2, 3], 4), 6)

    def test_crea_nodo(self) -> None:
        nodo = crea_nodo([1, 3, 0, 2], 4)
        self.assertEqual(nodo, Nodo(stato=[1, 3, 0, 2], h=0))

    def test_formatta_scacchiera(self) -> None:
        scacchiera = formatta_scacchiera([1, 3, 0, 2], use_unicode=False)
        self.assertEqual(scacchiera.count("Q"), 4)


class TestStrategieVicino(unittest.TestCase):
    def test_miglior_vicino_riduce_conflitti(self) -> None:
        random.seed(7)
        nodo = crea_nodo([0, 0, 0, 0], 4)
        vicino = miglior_vicino(nodo, 4)
        self.assertLess(vicino.h, nodo.h)
        # Esattamente una colonna deve differire
        differenze = sum(a != b for a, b in zip(nodo.stato, vicino.stato))
        self.assertEqual(differenze, 1)

    def test_primo_vicino_accettabile_migliorativo(self) -> None:
        random.seed(7)
        nodo = crea_nodo([0, 0, 0, 0], 4)
        vicino = primo_vicino_accettabile(nodo, 4, permetti_laterale=False)
        self.assertIsNotNone(vicino)
        assert vicino is not None
        self.assertLess(vicino.h, nodo.h)

    def test_primo_vicino_accettabile_su_soluzione_senza_laterali(self) -> None:
        nodo = crea_nodo([1, 3, 0, 2], 4)
        vicino = primo_vicino_accettabile(nodo, 4, permetti_laterale=False)
        self.assertIsNone(vicino)

    def test_vicino_casuale_cambia_una_sola_colonna(self) -> None:
        random.seed(7)
        nodo = crea_nodo([1, 3, 0, 2], 4)
        vicino = vicino_casuale(nodo, 4)
        differenze = sum(a != b for a, b in zip(nodo.stato, vicino.stato))
        self.assertEqual(differenze, 1)
        self.assertEqual(vicino.h, conflitti(vicino.stato, 4))


class TestCoolingSchedule(unittest.TestCase):
    def test_decadimento_geometrico(self) -> None:
        self.assertAlmostEqual(velocita_raffredd(0, 10.0, 0.9, 1e-3), 10.0)
        self.assertAlmostEqual(velocita_raffredd(1, 10.0, 0.9, 1e-3), 9.0)
        self.assertAlmostEqual(velocita_raffredd(5, 10.0, 0.9, 1e-3), 10.0 * (0.9**5))

    def test_soglia_t_min_ritorna_zero(self) -> None:
        # 10 * 0.5^20 < 1e-3 -> deve ritornare 0.0
        self.assertEqual(velocita_raffredd(20, 10.0, 0.5, 1e-3), 0.0)

    def test_parametri_invalidi(self) -> None:
        with self.assertRaises(ValueError):
            velocita_raffredd(-1, 10.0, 0.9, 1e-3)
        with self.assertRaises(ValueError):
            velocita_raffredd(0, 0.0, 0.9, 1e-3)
        with self.assertRaises(ValueError):
            velocita_raffredd(0, 10.0, 1.0, 1e-3)
        with self.assertRaises(ValueError):
            velocita_raffredd(0, 10.0, 0.9, 0.0)


class TestAlgoritmi(unittest.TestCase):
    def test_n_uguale_1(self) -> None:
        self.assertEqual(steepest_descent(1).h, 0)
        self.assertEqual(steepest_descent_con_restart(1), [0])
        self.assertEqual(first_choice_hill_climbing(1).h, 0)
        self.assertEqual(first_choice_hill_climbing_con_restart(1), [0])
        self.assertEqual(simulated_annealing(1).h, 0)

    def test_n_impossibili_2_e_3(self) -> None:
        random.seed(42)
        self.assertIsNone(steepest_descent_con_restart(2, max_laterali=5, max_restart=3))
        self.assertIsNone(steepest_descent_con_restart(3, max_laterali=5, max_restart=3))
        self.assertIsNone(
            first_choice_hill_climbing_con_restart(3, max_laterali=5, max_restart=3)
        )
        ris_sa = simulated_annealing(3, t_iniziale=5.0, alpha=0.95, t_min=1e-2)
        self.assertGreater(ris_sa.h, 0)

    def test_steepest_descent_con_restart_risolve_8_regine(self) -> None:
        random.seed(42)
        stato = steepest_descent_con_restart(8, max_laterali=100, max_restart=50)
        self.assertTrue(verifica_soluzione(stato))

    def test_hill_climbing_con_restart_risolve_8_regine(self) -> None:
        random.seed(42)
        stato = first_choice_hill_climbing_con_restart(8, max_laterali=100, max_restart=50)
        self.assertTrue(verifica_soluzione(stato))

    def test_simulated_annealing_risolve_8_regine(self) -> None:
        random.seed(42)
        nodo = simulated_annealing(8, t_iniziale=10.0, alpha=0.999, t_min=1e-3)
        self.assertEqual(nodo.h, 0)
        self.assertTrue(verifica_soluzione(nodo.stato))

    def test_simulated_annealing_con_temperatura_minima_subito_raggiunta(self) -> None:
        # Se t_iniziale < t_min, velocita_raffredd(0) == 0 -> ritorno immediato dello stato iniziale
        random.seed(1)
        nodo = simulated_annealing(8, t_iniziale=1e-4, alpha=0.99, t_min=1e-3)
        self.assertEqual(len(nodo.stato), 8)
        self.assertEqual(nodo.h, conflitti(nodo.stato, 8))
        self.assertFalse(math.isnan(nodo.h))


if __name__ == "__main__":
    unittest.main()
