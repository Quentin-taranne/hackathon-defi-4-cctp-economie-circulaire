"""Command-line entry point (no UI).

Example:
    python -m core.cli \
        --export examples/export_fictif.csv \
        --inputs examples/redacteur_inputs.example.json \
        --index examples/clauses_index.example.json \
        --pem-table examples/flux_to_pem.example.json \
        --projet examples/projet.example.json \
        --output out/
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from core.pipeline import process


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m core.cli",
        description="AGYRE export + drafter inputs -> CCTP clause propositions.",
    )
    parser.add_argument("--export", required=True, help="AGYRE export (.xlsx, sheet 'Export') or example CSV")
    parser.add_argument("--inputs", required=True, help="Drafter inputs (RedacteurInput JSON)")
    parser.add_argument("--index", default="examples/clauses_index.example.json", help="Clause index (JSON)")
    parser.add_argument("--pem-table", default="examples/flux_to_pem.example.json", help="Flux -> PEM table (JSON)")
    parser.add_argument("--projet", default=None, help="Project context (ContexteProjet JSON): intervention, location, radius")
    parser.add_argument("--output", default="out", help="Output directory (git-ignored)")
    args = parser.parse_args(argv)

    result = process(args.export, args.inputs, args.index, args.pem_table, args.projet)

    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / "propositions.json"
    path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Propositions written to {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
