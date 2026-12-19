# Human review before a refund

**Can a paused workflow safely resume twice?**

A LangGraph exercise on pausing, resuming and replaying a decision without duplicate effects.

## Scope

This is a companion lab for [langchain-ai/langchain-academy](https://github.com/langchain-ai/langchain-academy). The application and its history belong to the upstream contributors. The lab adds synthetic examples, a decision rule and a procedure for evaluating observations. The examples are test inputs, not measured results from a running application. The upstream project does not promise this lab's proposed behavior.

```mermaid
flowchart TD
  A[Request] --> B[Pause for review]
  B --> C{Decision}
  C -->|Approve| D[Record simulated refund]
  C -->|Reject| E[Close without refund]
  D --> F[Resume again]
  F --> G[Verify effect count]
```

## Try the rule offline

With jq 1.6 or newer, run the following in this directory.

```sh
jq -e -f check.jq cases.json
```

All 6 cases should match their expected verdicts. A mismatch exits with an error. To evaluate your own observations, copy the JSON, keep each case ID unique and set `expected` to `true` for every outcome that must satisfy the rule. Keep test data fictional.

One timeline corresponds to one request. Only pause, approve, reject, resume and refund are represented. The rule requires a pause before review and exactly one refund after approval, even if the graph resumes multiple times.

## Collect observations

1. Use the upstream human-in-the-loop and persistence lessons as the starting point. Keep all effects simulated with a local counter.
2. Suspend a test request, record the timeline and resume it with approval. Reuse the same thread and request ID on a replay.
3. Repeat on a new thread with rejection. Record each committed effect, including duplicated effects, in order. Ignore internal state updates.
4. Compare the normalized events against the examples. Checkpoint restoration alone cannot guarantee that an external effect runs once.


Record the upstream revision, runtime, input, observed outcome and any limitations in a separate results file. Never commit credentials, real customer records or raw private traces. If the sample lacks a required observation, record that gap instead of treating it as a pass.

## Attribution

The [upstream project](https://github.com/langchain-ai/langchain-academy) retains its own license and notices. Follow the linked project README for setup instructions. The offline check needs no cloud services.
