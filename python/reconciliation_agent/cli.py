from __future__ import annotations

import argparse
import json
import sys

from reconciliation_agent.config import Settings
from reconciliation_agent.db import get_connection
from reconciliation_agent.graph import run_agent
from reconciliation_agent.reconcile import reconcile_invoice


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Fintech autonomous reconciliation agent CLI"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    reconcile = sub.add_parser("reconcile", help="Reconcile an invoice against payments")
    reconcile.add_argument("--invoice", default="INV-1001", help="Invoice number")

    run = sub.add_parser("run", help="Run multi-agent orchestration")
    run.add_argument("--task", default="reconcile open invoice", help="Natural language task")
    run.add_argument("--invoice", default="INV-1001", help="Invoice number")

    list_cmd = sub.add_parser("list-open", help="List open invoices")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    settings = Settings.from_env()

    if args.command == "reconcile":
        with get_connection(settings) as conn:
            result = reconcile_invoice(conn, args.invoice)
        print(json.dumps(result.to_trace(), indent=2))
        if result.policy_context:
            print("\n" + result.policy_context)
        return 0

    if args.command == "run":
        messages = run_agent(args.task, args.invoice, settings)
        for line in messages:
            print(line)
        return 0

    if args.command == "list-open":
        with get_connection(settings) as conn:
            from reconciliation_agent.db import fetch_open_invoices

            rows = fetch_open_invoices(conn)
        print(json.dumps(rows, indent=2, default=str))
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
