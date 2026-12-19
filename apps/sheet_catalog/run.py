"""Standalone launcher for the aiyo-draw Web Sheet Catalog."""

from __future__ import annotations

import argparse
from pathlib import Path

from aiyo_au_nsw_cad_drawing.catalog import serve_catalog


def main() -> None:
    parser = argparse.ArgumentParser(description="Serve the aiyo-draw Web Sheet Catalog.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--revision", default="R00")
    parser.add_argument("--study", type=Path, default=None)
    args = parser.parse_args()
    serve_catalog(host=args.host, port=args.port, rev=args.revision, study=args.study)


if __name__ == "__main__":
    main()
