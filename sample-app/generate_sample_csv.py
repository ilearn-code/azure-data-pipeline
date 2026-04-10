#!/usr/bin/env python3
"""Generate a simple CSV file for the Azure Storage source-data container.

This is intentionally small and dependency-free so beginners can run it quickly.
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

DEFAULT_ROWS = [
    {"id": 1, "name": "Product A", "value": 100},
    {"id": 2, "name": "Product B", "value": 200},
    {"id": 3, "name": "Product C", "value": 300},
]


def build_rows(count: int) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for index in range(1, count + 1):
        rows.append(
            {
                "id": index,
                "name": f"Product {chr(64 + ((index - 1) % 26) + 1)}",
                "value": index * 100,
            }
        )
    return rows


def write_csv(output_path: Path, rows: list[dict[str, object]]) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", newline="", encoding="utf-8") as file_handle:
        writer = csv.DictWriter(file_handle, fieldnames=["id", "name", "value"])
        writer.writeheader()
        writer.writerows(rows)


def parse_args() -> argparse.Namespace:
    default_output = Path(__file__).resolve().parent / "output" / "sample-data.csv"
    parser = argparse.ArgumentParser(
        description="Generate sample CSV data for the Azure Storage source-data container."
    )
    parser.add_argument(
        "--output",
        default=str(default_output),
        help="Path to the CSV file to create.",
    )
    parser.add_argument(
        "--rows",
        type=int,
        default=3,
        help="Number of sample rows to generate.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    output_path = Path(args.output)
    rows = build_rows(args.rows) if args.rows > 0 else DEFAULT_ROWS
    write_csv(output_path, rows)
    print(f"Created sample CSV at: {output_path.resolve()}")


if __name__ == "__main__":
    main()
