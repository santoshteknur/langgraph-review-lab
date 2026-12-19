"""A checkpointed human decision and an idempotent simulated refund ledger."""
import argparse
import sqlite3
from typing import TypedDict


class Request(TypedDict):
    request_id: str
    cents: int
    decision: str
    status: str


class RefundLedger:
    def __init__(self, path=":memory:"):
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.db.execute("CREATE TABLE IF NOT EXISTS refunds (id TEXT PRIMARY KEY, cents INTEGER NOT NULL)")

    def apply(self, state):
        if state["decision"] != "approve":
            return {"status": "rejected"}
        key, cents = state["request_id"], state["cents"]
        if not key.strip() or type(cents) is not int or cents <= 0:
            raise ValueError("Supply a request ID and positive integer cents")
        with self.db:
            result = self.db.execute("INSERT INTO refunds VALUES (?, ?) ON CONFLICT(id) DO NOTHING",
                                     (key, cents))
            previous = self.db.execute("SELECT cents FROM refunds WHERE id = ?", (key,)).fetchone()
            if previous != (cents,):
                raise ValueError("This request ID has a different amount")
        return {"status": "recorded" if result.rowcount else "replayed"}


def workflow(ledger):
    from langgraph.checkpoint.memory import InMemorySaver
    from langgraph.graph import END, START, StateGraph
    from langgraph.types import interrupt

    def review(state):
        decision = interrupt({"id": state["request_id"], "refund_cents": state["cents"]})
        if decision not in ("approve", "reject"):
            raise ValueError("Review must be approve or reject")
        return {"decision": decision}

    graph = StateGraph(Request)
    graph.add_node("review", review)
    graph.add_node("settle", ledger.apply)
    graph.add_edge(START, "review")
    graph.add_edge("review", "settle")
    graph.add_edge("settle", END)
    return graph.compile(checkpointer=InMemorySaver())


def run(ledger, key, cents, decide):
    from langgraph.types import Command

    graph = workflow(ledger)
    config = {"configurable": {"thread_id": key}}
    paused = graph.invoke({"request_id": key, "cents": cents, "status": "pending",
                           "decision": ""}, config)
    prompt = paused["__interrupt__"][0].value
    return graph.invoke(Command(resume=decide(prompt)), config)["status"]


def valid(events):
    if not events or events[0] != "pause":
        return False
    timeline = [e for e in events if e != "resume"]
    return timeline in (["pause"], ["pause", "reject"], ["pause", "approve", "refund"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("key")
    parser.add_argument("cents", type=int)
    args = parser.parse_args()
    print(run(RefundLedger("refunds.sqlite"), args.key, args.cents,
              lambda prompt: input(f"{prompt} — approve or reject? ").strip().lower()))
