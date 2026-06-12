#!/usr/bin/env python3
"""PerfPilot Agent — CLI entry point.

Usage:
  python app.py                      # interactive
  python app.py --input FILE        # one-shot from a text file
  python app.py --demo              # recorded run, no Azure credentials needed
  python app.py --json              # also print the raw JSON plan
"""

import argparse
import json
import sys
import os

# Load .env file if present
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from perfpilot.agent import PerfPilotAgent
from perfpilot.formatter import render_report
from perfpilot.demo_data import DEMO_INPUT, DEMO_SPEC, DEMO_PLAN

BANNER = r"""
  ____            __ ____  _ _       _
 |  _ \ ___ _ __ / _|  _ \(_) | ___ | |_
 | |_) / _ \ '__| |_| |_) | | |/ _ \| __|
 |  __/  __/ |  |  _|  __/| | | (_) | |_
 |_|   \___|_|  |_| |_|   |_|_|\___/ \__|
        plain English -> performance test plan
        powered by Microsoft Foundry IQ
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="PerfPilot Agent")
    parser.add_argument("--input", help="path to a text file with the description")
    parser.add_argument("--demo", action="store_true",
                        help="run the recorded demo (no credentials needed)")
    parser.add_argument("--json", action="store_true",
                        help="also print the raw JSON plan")
    args = parser.parse_args()

    print(BANNER)

    if args.demo:
        description, spec, plan = DEMO_INPUT, DEMO_SPEC, DEMO_PLAN
        print("[demo mode — recorded expert run, no Foundry call made]\n")
        print(f"INPUT:\n  {description}\n")
    else:
        if args.input:
            with open(args.input, encoding="utf-8") as f:
                description = f.read().strip()
            print(f"INPUT (from {args.input}):\n  {description}\n")
        else:
            print("Describe the application you want to load test "
                  "(end with an empty line):\n")
            chunks = []
            for line in sys.stdin:
                if not line.strip():
                    break
                chunks.append(line.rstrip())
            description = " ".join(chunks).strip()
            if not description:
                print("No description provided. Exiting.")
                return 1

        agent = PerfPilotAgent()
        print("→ Stage 1/2: Foundry IQ intent extraction ...")
        spec = agent.extract_intent(description)
        print("→ Stage 2/2: Expert plan synthesis ...\n")
        plan = agent.synthesize_plan(spec)

    print(render_report(spec, plan))

    if args.json:
        print("\nRAW PLAN JSON:\n" + json.dumps(plan, indent=2))

    return 0


if __name__ == "__main__":
    sys.exit(main())
