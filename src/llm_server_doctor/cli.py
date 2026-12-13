import argparse
import json
import sys
from .core import check_models, diagnose


def main(argv=None):
    parser = argparse.ArgumentParser(prog="llm-server-doctor")
    sub = parser.add_subparsers(dest="command", required=True)
    check = sub.add_parser("check")
    check.add_argument("base_url")
    check.add_argument("--model")
    check.add_argument("--timeout", type=int, default=10)
    models = sub.add_parser("models")
    models.add_argument("base_url")
    args = parser.parse_args(argv)
    if args.command == "models":
        result = check_models(args.base_url)
    else:
        result = diagnose(args.base_url, args.model, args.timeout)
    print(json.dumps(result, indent=2))
    return 0 if result.get("ok") else 1

if __name__ == "__main__":
    sys.exit(main())
