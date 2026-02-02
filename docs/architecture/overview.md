# Architecture overview

Components:
- Snapshot subsystem, selects variants to refresh within hourly budget, records freshness metadata.
- Solver subsystem, proposes prices using fees, shipping, reserves.
- Strict verifier subsystem, computes worst case strict break even independently.
- Apply gate, enforces sell stop rules, fail closed category mapping, schema drift block, then applies in dry run or live mode.

Key interfaces:
- Proposals are structured dicts with full breakdown to allow audits.
- Decisions are persisted for every variant, even dry runs.
