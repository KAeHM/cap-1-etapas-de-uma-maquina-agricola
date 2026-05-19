#!/usr/bin/env python3
"""
FarmTech Solutions — Fase 3 Cap1
Valida o CSV de telemetria (mesma base importada no Oracle TELEMETRIA_FARM).
Uso: python3 scripts/validar_telemetria.py
"""

from __future__ import annotations

import csv
import statistics
from pathlib import Path


def main() -> None:
    base = Path(__file__).resolve().parent.parent
    csv_path = base / "data" / "telemetria_exemplo.csv"

    if not csv_path.is_file():
        raise SystemExit(f"Arquivo nao encontrado: {csv_path}")

    rows: list[dict[str, str]] = []
    with csv_path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)

    if not rows:
        raise SystemExit("CSV vazio.")

    umidades = [float(r["umidade"]) for r in rows]
    phs = [float(r["ph_sim"]) for r in rows]
    bombas_on = sum(1 for r in rows if int(r["bomba_esp"]) == 1)
    nutrientes_falha = sum(
        1 for r in rows if int(r["N"]) == 0 or int(r["P"]) == 0 or int(r["K"]) == 0
    )
    umidade_baixa = sum(1 for u in umidades if u < 45)

    print("=== Validacao telemetria FarmTech ===")
    print(f"Arquivo: {csv_path.name}")
    print(f"Registros: {len(rows)}")
    print()
    print("Umidade (%):")
    print(f"  media  = {statistics.mean(umidades):.2f}")
    print(f"  min    = {min(umidades):.2f}")
    print(f"  max    = {max(umidades):.2f}")
    print()
    print("pH simulado:")
    print(f"  media  = {statistics.mean(phs):.2f}")
    print(f"  min    = {min(phs):.2f}")
    print(f"  max    = {max(phs):.2f}")
    print()
    print(f"Bomba ligada (bomba_esp=1): {bombas_on} leituras")
    print(f"Umidade < 45%: {umidade_baixa} leituras")
    print(f"Algum nutriente inadequado (N/P/K=0): {nutrientes_falha} leituras")
    print()
    print("Compare estes totais com as consultas em sql/consultas.sql no Oracle.")


if __name__ == "__main__":
    main()
