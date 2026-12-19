# Human approval with LangGraph and SQLite

This [Python workflow](review.py) suspends a synthetic refund request, asks for human review and records approved requests in SQLite. A unique request ID prevents duplicate ledger entries.

## Run locally

```sh
python -m pip install -r requirements.txt
python -m unittest -v
python review.py demo-17 1250
```

Use Python 3.11+. Type approve or reject when prompted. Approve the same ID and amount twice to see recorded and then replayed. A different amount for the same approved ID raises an error. Rejected requests create no new entry.

LangGraph checkpoints are in memory for one invocation. The simulated ledger persists in refunds.sqlite. A second CLI run starts a fresh review against the same ledger. Tests use isolated in-memory databases. No real refund is issued.

## Scenario

```mermaid
flowchart TD
  A[Request] --> B[Pause for review]
  B --> C{Decision}
  C -->|Approve| D[Record simulated refund]
  C -->|Reject| E[Close without refund]
  D --> F[Resume again]
  F --> G[Verify effect count]
```

## Test data and credits

The examples in [cases.json](cases.json) include both accepted and rejected outcomes. The original jq check is optional. The application runs independently.

The [upstream project](https://github.com/langchain-ai/langchain-academy) retains its own license and notices. The implementation here is a separate demonstration using synthetic data. No production service or real transaction is involved.
