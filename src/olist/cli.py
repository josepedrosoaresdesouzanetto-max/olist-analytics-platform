"""Command-line entry point; explicit nonzero exit on failures."""

import argparse
import json
import logging
from .config import root_path
from .ingestion import download, register_source
from .pipeline import run


def main() -> None:
    parser = argparse.ArgumentParser(description="Olist Analytics Platform")
    parser.add_argument("command", choices=["download", "pipeline", "register-source"])
    parser.add_argument("--root")
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--source")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    root = root_path(args.root)
    try:
        if args.command == "download":
            download(root)
        elif args.command == "register-source":
            if not args.source:
                parser.error("--source URL is required")
            register_source(root, args.source)
        else:
            print(json.dumps(run(root, args.offline), indent=2))
    except Exception as exc:
        logging.error("%s: %s", type(exc).__name__, exc)
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
