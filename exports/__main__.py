"""Command line: propositions.json -> CCTP CSV per lot + suivi.csv + matrice.csv.

Example:
    python -m exports examples/propositions.example.json --output out/
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from exports.cctp_csv import ExportError, export_csv_by_lot
from exports.matrix import export_matrix
from exports.tracking import export_tracking


def load_propositions(path: str | Path) -> list[dict]:
    """Accept the full envelope (`{"propositions": [...]}`) or a bare list."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return data["propositions"] if isinstance(data, dict) else data


def export_all(propositions: list[dict], output_dir: str | Path, excel: bool = False) -> list[Path]:
    """Write every export into `output_dir`; return the created paths."""
    output_dir = Path(output_dir)
    paths = export_csv_by_lot(propositions, output_dir, excel)
    paths.append(export_tracking(propositions, output_dir / "suivi.csv", excel))
    paths.append(export_matrix(propositions, output_dir / "matrice.csv", excel))
    return paths


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m exports", description="Propositions -> CCTP CSV per lot + tracking + matrix.")
    parser.add_argument("propositions", help="propositions.json (envelope or list)")
    parser.add_argument("--output", default="out", help="Output directory (git-ignored)")
    parser.add_argument("--excel", action="store_true", help="UTF-8 with BOM and ';' separator, for French Excel")
    args = parser.parse_args(argv)
    try:
        paths = export_all(load_propositions(args.propositions), args.output, args.excel)
    except ExportError as error:
        print(f"ERREUR {error}", file=sys.stderr)
        return 1
    for path in paths:
        print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
