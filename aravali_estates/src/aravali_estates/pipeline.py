"""Command-line entry point for the Aravali Estates data pipeline."""

from __future__ import annotations


def main() -> int:
    """Run the starter pipeline.

    The data-ingestion and SLA-calculation stages will be added after the
    source files and contractual rules have been confirmed.
    """
    print("Aravali Estates pipeline is ready. No source data has been processed yet.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
