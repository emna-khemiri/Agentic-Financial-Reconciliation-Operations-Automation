from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import psycopg

from reconciliation_agent.db import fetch_invoice_summary, record_reconciliation_run
from reconciliation_agent.rag import format_policy_context, retrieve_policies


@dataclass
class ReconciliationResult:
    invoice_number: str
    matched: bool
    variance_cents: int
    resolution: str
    policy_context: str
    reasoning_steps: list[str]

    def to_trace(self) -> dict[str, Any]:
        return {
            "invoice_number": self.invoice_number,
            "matched": self.matched,
            "variance_cents": self.variance_cents,
            "resolution": self.resolution,
            "reasoning_steps": self.reasoning_steps,
        }


def _parse_tolerance_cents(policy_context: str) -> int:
    match = __import__("re").search(r"\$(\d+(?:\.\d+)?)", policy_context)
    if match:
        return int(float(match.group(1)) * 100)
    return 1000  # default $10.00


def reconcile_invoice(conn: psycopg.Connection, invoice_number: str) -> ReconciliationResult:
    """Deterministic ReAct-style reconciliation backed by SQL + RAG policies."""
    steps: list[str] = []

    steps.append(f"Thought: Look up invoice {invoice_number} and applied payments.")
    summary = fetch_invoice_summary(conn, invoice_number)
    if not summary:
        result = ReconciliationResult(
            invoice_number=invoice_number,
            matched=False,
            variance_cents=0,
            resolution="Invoice not found.",
            policy_context="",
            reasoning_steps=steps + ["Action: SQL lookup returned no rows."],
        )
        record_reconciliation_run(
            conn, invoice_number, False, 0, result.resolution, result.to_trace()
        )
        return result

    invoice_cents = int(summary["amount_cents"])
    applied_cents = int(summary["applied_cents"])
    variance = invoice_cents - applied_cents

    steps.append(
        f"Observation: Invoice {invoice_cents} cents, applied {applied_cents} cents, "
        f"variance {variance} cents."
    )

    steps.append("Thought: Retrieve reconciliation policies via RAG.")
    snippets = retrieve_policies(conn, "reconciliation tolerance variance escalation")
    policy_context = format_policy_context(snippets)
    tolerance = _parse_tolerance_cents(policy_context)

    matched = variance == 0
    if not matched and abs(variance) <= tolerance:
        matched = True
        resolution = (
            f"Within tolerance (${tolerance / 100:.2f}). Auto-accept variance of "
            f"${abs(variance) / 100:.2f}."
        )
        steps.append(f"Action: Apply tolerance policy -> auto-match.")
    elif variance == 0:
        resolution = "Exact match. Invoice fully reconciled."
        steps.append("Action: Mark reconciled.")
    elif abs(variance) > 50000:
        resolution = (
            f"Variance ${abs(variance) / 100:.2f} exceeds escalation threshold. "
            "Escalate to finance operations."
        )
        steps.append("Action: Escalate per policy.")
    else:
        resolution = (
            f"Unresolved variance of ${abs(variance) / 100:.2f}. "
            "Review payment allocation."
        )
        steps.append("Action: Flag for manual review.")

    result = ReconciliationResult(
        invoice_number=invoice_number,
        matched=matched,
        variance_cents=variance,
        resolution=resolution,
        policy_context=policy_context,
        reasoning_steps=steps,
    )
    record_reconciliation_run(
        conn,
        invoice_number,
        matched,
        variance,
        resolution,
        result.to_trace(),
    )
    return result
