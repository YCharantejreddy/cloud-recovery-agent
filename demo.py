"""Print reproducible examples or select one by name."""
import argparse
import json
from app import CASES, run


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=list(CASES))
    args = parser.parse_args()
    cases = [args.case] if args.case else list(CASES)
    print(json.dumps({case: run(case) for case in cases}, indent=2))


if __name__ == "__main__":
    main()
