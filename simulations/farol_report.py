"""Relatório comparativo consolidado de custo, ciclo de vida e cobertura do Farol.

Reaproveita diretamente as funções de sensibilidade de ``simulations.farol_sim``
sem inventar premissas novas nem misturar moedas: todas as referências externas
permanecem rotuladas explicitamente com suas premissas originais.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path
from typing import Any

if __package__ in (None, ""):
    # Execução direta (python3 simulations/farol_report.py): a raiz do
    # repositório precisa estar no sys.path para o import absoluto abaixo,
    # como nos demais módulos executáveis do pacote.
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from simulations.farol_sim import (
    coverage_diminishing_returns_sensitivity,
    eloran_cost_sensitivity,
    lifecycle_cost_sensitivity,
)


def _canonical_sha256(payload: dict[str, Any]) -> str:
    """Calcula SHA-256 determinístico do payload JSON canônico."""
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def build_comparative_report(
    station_counts: tuple[int, ...] = (20, 31, 54),
    years: int = 20,
    discount_rates: tuple[float, ...] = (0.0, 0.03, 0.06, 0.10),
) -> dict[str, Any]:
    """Gera um dicionário auditável comparando custo, VPL e retorno marginal de cobertura."""
    # Tetos declarados (rapidez é qualidade): sem eles, uma lista gigante de
    # contagens ou um horizonte absurdo travavam a chamada por minutos ou
    # estouravam OverflowError nas sensibilidades em vez de ValueError.
    if not station_counts or len(station_counts) > 32:
        raise ValueError("station_counts deve conter de 1 a 32 contagens")
    if any(
        isinstance(s, bool)
        or not isinstance(s, (int, float))
        or not math.isfinite(s)
        or s <= 0
        or s > 100_000
        or int(s) != s
        for s in station_counts
    ):
        raise ValueError(
            "station_counts deve conter apenas inteiros positivos até 100000"
        )
    if (
        isinstance(years, bool)
        or not isinstance(years, (int, float))
        or not math.isfinite(years)
        or years <= 0
        or years > 200
    ):
        raise ValueError("years deve ser um inteiro positivo até 200")
    if not discount_rates or len(discount_rates) > 32:
        raise ValueError("discount_rates deve conter de 1 a 32 taxas")
    if any(
        isinstance(r, bool)
        or not isinstance(r, (int, float))
        or not math.isfinite(r)
        or r < 0.0
        or r > 1.0
        for r in discount_rates
    ):
        raise ValueError(
            "discount_rates deve conter apenas taxas finitas entre 0 e 1"
        )

    cost_rows = eloran_cost_sensitivity(station_counts=station_counts, years=years)
    lifecycle = lifecycle_cost_sensitivity(
        station_counts=station_counts,
        discount_rates=discount_rates,
        years=years,
        phased_stations=station_counts[len(station_counts) // 2],
    )
    diminishing = coverage_diminishing_returns_sensitivity()

    core: dict[str, Any] = {
        "schema_version": 1,
        "parameters": {
            "station_counts": list(station_counts),
            "years": years,
            "discount_rates": list(discount_rates),
        },
        "caveat": (
            "Valores de custo refletem referências estrangeiras publicadas "
            "(GBP 2020, Europa) e NÃO representam orçamento brasileiro. "
            "Curvas de cobertura assumem premissas geométricas declaradas."
        ),
        "eloran_cost": cost_rows,
        "lifecycle": lifecycle,
        "coverage_diminishing_returns": diminishing,
    }
    return {**core, "sha256": _canonical_sha256(core)}


def render_markdown(report: dict[str, Any]) -> str:
    """Formata o relatório comparativo em Markdown legível."""
    params = report["parameters"]
    lines = [
        "# Relatório Comparativo — Farol",
        "",
        f"> **Aviso:** {report['caveat']}",
        "",
        f"- **Estações avaliadas:** {', '.join(str(s) for s in params['station_counts'])}",
        f"- **Horizonte:** {params['years']} anos",
        f"- **Taxas de desconto:** {', '.join(f'{r * 100:.0f}%' for r in params['discount_rates'])}",
        f"- **SHA-256 canônico:** `{report['sha256']}`",
        "",
        "## Custo de Referência por Contagem de Estações (eLoran)",
        "",
    ]

    rows = report["eloran_cost"]
    if rows:
        keys = list(rows[0].keys())
        lines.append("| " + " | ".join(keys) + " |")
        lines.append("| " + " | ".join("---" for _ in keys) + " |")
        for row in rows:
            vals = [str(row.get(k, "")) for k in keys]
            lines.append("| " + " | ".join(vals) + " |")
    else:
        lines.append("_Sem linhas de custo para os parâmetros fornecidos._")

    lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Gera relatório comparativo consolidado do Farol (JSON ou Markdown)."
    )
    parser.add_argument(
        "--format",
        choices=("markdown", "json"),
        default="markdown",
        help="Formato de saída (padrão: markdown).",
    )
    parser.add_argument(
        "--stations",
        default="20,31,54",
        help="Lista de contagens de estações separadas por vírgula (padrão: 20,31,54).",
    )
    parser.add_argument(
        "--years",
        type=int,
        default=20,
        help="Horizonte de análise em anos (padrão: 20).",
    )
    args = parser.parse_args(argv)

    try:
        counts = tuple(int(part.strip()) for part in args.stations.split(",") if part.strip())
        report = build_comparative_report(station_counts=counts, years=args.years)
    except ValueError as exc:
        print(f"erro: {exc}", file=sys.stderr)
        return 2

    if args.format == "json":
        print(json.dumps(report, indent=2, sort_keys=True, ensure_ascii=False))
    else:
        print(render_markdown(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
