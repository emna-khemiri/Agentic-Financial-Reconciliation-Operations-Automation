from __future__ import annotations

from contextlib import contextmanager
from typing import Any, Iterator

import psycopg
from psycopg.rows import dict_row

from reconciliation_agent.config import Settings


@contextmanager
def get_connection(settings: Settings | None = None) -> Iterator[psycopg.Connection]:
    cfg = settings or Settings.from_env()
    with psycopg.connect(cfg.database_url, row_factory=dict_row) as conn:
        yield conn


def fetch_invoice_summary(conn: psycopg.Connection, invoice_number: str) -> dict[str, Any] | None:
    row = conn.execute(
        """
        SELECT i.invoice_number, i.amount_cents, i.status, i.currency,
               c.name AS customer_name,
               COALESCE(SUM(le.amount_cents) FILTER (WHERE le.entry_type = 'payment_applied'), 0) AS applied_cents
        FROM invoices i
        JOIN customers c ON c.id = i.customer_id
        LEFT JOIN ledger_entries le ON le.invoice_id = i.id
        WHERE i.invoice_number = %s
        GROUP BY i.invoice_number, i.amount_cents, i.status, i.currency, c.name
        """,
        (invoice_number,),
    ).fetchone()
    return dict(row) if row else None


def fetch_open_invoices(conn: psycopg.Connection, limit: int = 20) -> list[dict[str, Any]]:
    rows = conn.execute(
        """
        SELECT invoice_number, amount_cents, status, due_date
        FROM invoices
        WHERE status = 'open'
        ORDER BY due_date
        LIMIT %s
        """,
        (limit,),
    ).fetchall()
    return [dict(r) for r in rows]


def record_reconciliation_run(
    conn: psycopg.Connection,
    invoice_number: str,
    matched: bool,
    variance_cents: int,
    resolution: str,
    agent_trace: dict[str, Any],
) -> None:
    conn.execute(
        """
        INSERT INTO reconciliation_runs (invoice_number, matched, variance_cents, resolution, agent_trace)
        VALUES (%s, %s, %s, %s, %s::jsonb)
        """,
        (invoice_number, matched, variance_cents, resolution, psycopg.types.json.Json(agent_trace)),
    )
    conn.commit()
