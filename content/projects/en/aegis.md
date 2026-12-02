## What I did

I designed and built the backend of Aegis, a financial agent system where the model may propose but never move money on its own authority. Agent orchestration is a separate service from the banking core; the browser holds no service token, and the agent reaches the core only through registered tools. Every privileged action needs a short-lived, single-use grant bound to its payload, amounts are computed server-side in `Decimal`, and writes go through an idempotent ledger. Three risk tiers, 142 pytest cases.

## What I learned

The agent is the untrusted component, so validation belongs at the core's boundary, not at the edge of the agent process. I also learned to build the reconciliation path before the happy path: once the core commits and the response is lost, an agent that cannot query status has no safe next move.
