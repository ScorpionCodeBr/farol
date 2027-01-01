"""Testes unitários para simulations.farol_resilience."""
from __future__ import annotations

import unittest

from simulations.farol_resilience import evaluate_n_minus_k


class FarolResilienceTests(unittest.TestCase):
    def test_rede_redundante_mantem_cobertura_em_n_minus_1_e_cai_em_n_minus_2(self) -> None:
        # 4 estações próximas cobrindo 2 pontos de demanda
        stations = [(0.0, 0.0), (10.0, 0.0), (0.0, 10.0), (10.0, 10.0)]
        points = [(5.0, 5.0), (4.0, 4.0)]
        res = evaluate_n_minus_k(stations, points, radius_km=20.0, min_stations=3, max_k=2)

        by_k = {lvl["k_failed"]: lvl["worst_coverage_fraction"] for lvl in res["levels"]}
        self.assertEqual(by_k[0], 1.0)
        self.assertEqual(by_k[1], 1.0)
        self.assertEqual(by_k[2], 0.0)
        self.assertEqual(len(res["sha256"]), 64)

    def test_tetos_hostis_declarados(self) -> None:
        # Regressão: max_k=20 em 40 estações enumerava C(40,20) ~ 1,4e11
        # combinações e travava por minutos; a enumeração exata é k <= 2.
        stations = [(float(i), 0.0) for i in range(40)]
        with self.assertRaises(ValueError):
            evaluate_n_minus_k(stations, [(0.0, 0.0)], radius_km=10.0, max_k=20)
        with self.assertRaises(ValueError):
            evaluate_n_minus_k(stations, [(0.0, 0.0)], radius_km=10.0, max_k=3)
        # Orçamento de trabalho: combinações × pontos acima do teto rejeita.
        many = [(float(i), 0.0) for i in range(2_000)]
        with self.assertRaises(ValueError):
            evaluate_n_minus_k(many, [(0.0, 0.0)] * 100, radius_km=10.0, max_k=2)
        # Coordenadas/raio não finitos rejeitam em vez de degradar em silêncio.
        with self.assertRaises(ValueError):
            evaluate_n_minus_k([(float("nan"), 0.0), (1.0, 0.0)], [(0.0, 0.0)], radius_km=10.0, max_k=1)
        with self.assertRaises(ValueError):
            evaluate_n_minus_k([(0.0, 0.0), (1.0, 0.0)], [(0.0, 0.0)], radius_km=float("inf"), max_k=1)

    def test_valida_parametros(self) -> None:
        with self.assertRaises(ValueError):
            evaluate_n_minus_k([], [(0.0, 0.0)], radius_km=10.0)
        with self.assertRaises(ValueError):
            evaluate_n_minus_k([(0.0, 0.0)], [], radius_km=10.0)
        with self.assertRaises(ValueError):
            evaluate_n_minus_k([(0.0, 0.0)], [(0.0, 0.0)], radius_km=0.0)
        with self.assertRaises(ValueError):
            evaluate_n_minus_k([(0.0, 0.0)], [(0.0, 0.0)], radius_km=10.0, min_stations=0)
        with self.assertRaises(ValueError):
            evaluate_n_minus_k([(0.0, 0.0)], [(float("nan"), 0.0)], radius_km=10.0, max_k=0)
        with self.assertRaises(ValueError):
            evaluate_n_minus_k([(0.0, 0.0)], [(0.0, 0.0)], radius_km=10.0, max_k=1)


if __name__ == "__main__":
    unittest.main()
