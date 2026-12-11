from __future__ import annotations

from typing import Annotated, Literal, TypedDict

from langgraph.graph import END, StateGraph

from reconciliation_agent.config import Settings
from reconciliation_agent.db import get_connection
from reconciliation_agent.rag import format_policy_context, retrieve_policies
from reconciliation_agent.reconcile import reconcile_invoice


class AgentState(TypedDict):
    task: str
    invoice_number: str
    agent: Literal["orchestrator", "reconcile", "invoice", "payment"]
    messages: list[str]
    done: bool


def orchestrator_node(state: AgentState) -> AgentState:
    task = state["task"].lower()
    if "invoice" in task and "reconcile" not in task:
        agent = "invoice"
    elif "payment" in task:
        agent = "payment"
    else:
        agent = "reconcile"
    return {
        **state,
        "agent": agent,
        "messages": state["messages"] + [f"Orchestrator routed to {agent} agent."],
    }


def reconcile_node(state: AgentState) -> AgentState:
    with get_connection() as conn:
        result = reconcile_invoice(conn, state["invoice_number"])
    msg = (
        f"Reconcile agent: matched={result.matched}, variance={result.variance_cents}c, "
        f"{result.resolution}"
    )
    return {**state, "messages": state["messages"] + [msg], "done": True}


def invoice_node(state: AgentState) -> AgentState:
    with get_connection() as conn:
        from reconciliation_agent.db import fetch_invoice_summary

        summary = fetch_invoice_summary(conn, state["invoice_number"])
        snippets = retrieve_policies(conn, "invoicing aging collections")
    if not summary:
        msg = "Invoice agent: invoice not found."
    else:
        msg = (
            f"Invoice agent: {summary['invoice_number']} status={summary['status']}, "
            f"amount=${summary['amount_cents'] / 100:.2f}, customer={summary['customer_name']}."
        )
    policy = format_policy_context(snippets)
    return {
        **state,
        "messages": state["messages"] + [msg, policy],
        "done": True,
    }


def payment_node(state: AgentState) -> AgentState:
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT p.payment_ref, p.amount_cents, p.status, c.name AS customer
            FROM payments p
            JOIN customers c ON c.id = p.customer_id
            WHERE p.status != 'settled'
            ORDER BY p.settled_at DESC
            LIMIT 5
            """
        ).fetchall()
    pending = [dict(r) for r in rows]
    msg = f"Payment agent: {len(pending)} non-settled payments in scope."
    return {**state, "messages": state["messages"] + [msg], "done": True}


def route_after_orchestrator(state: AgentState) -> str:
    return state["agent"]


def build_graph() -> StateGraph:
    graph = StateGraph(AgentState)
    graph.add_node("orchestrator", orchestrator_node)
    graph.add_node("reconcile", reconcile_node)
    graph.add_node("invoice", invoice_node)
    graph.add_node("payment", payment_node)

    graph.set_entry_point("orchestrator")
    graph.add_conditional_edges(
        "orchestrator",
        route_after_orchestrator,
        {"reconcile": "reconcile", "invoice": "invoice", "payment": "payment"},
    )
    graph.add_edge("reconcile", END)
    graph.add_edge("invoice", END)
    graph.add_edge("payment", END)
    return graph


def run_agent(task: str, invoice_number: str = "INV-1001", settings: Settings | None = None) -> list[str]:
    _ = settings  # reserved for LLM-backed orchestration
    app = build_graph().compile()
    final = app.invoke(
        {
            "task": task,
            "invoice_number": invoice_number,
            "agent": "orchestrator",
            "messages": [],
            "done": False,
        }
    )
    return final["messages"]
