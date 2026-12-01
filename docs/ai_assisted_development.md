# How AI coding tools were used

This project was built with an AI coding assistant (Claude Code) as a pair programmer.
The assistant drafted code; every piece was run, tested and reviewed before it was kept.

## Guardrails
- **No PHI in AI tools.** Only synthetic data exists in this repo. In a real
  environment, PHI stays out of any tool not covered by an approved business associate
  agreement; prompts use schemas and column names, never row-level data.
- **Tests decide, not the assistant.** 36 dbt data tests plus source reconciliation
  run on every push. Generated SQL that doesn't reconcile to the source doesn't merge.
- **Failure paths are exercised, not assumed.** `make drift-demo` proves the
  schema-drift alert actually stops a bad file; CI re-runs the load to prove it's
  idempotent.
- **Human review on every change** through pull requests, same as any other code.

## Where it helped most
- Mapping two vendors' different extract formats to one standard shape.
- Writing cross-database macros so the same dbt models run on DuckDB and Snowflake.
- Drafting documentation (runbook, metric definitions) for a person to edit.

## Where judgment was needed
- Metric definitions (e.g. whether cancellations count in the no-show denominator)
  are business decisions for the governance committee, not something to accept from
  generated code.
- Security design (which role sees what) was checked line by line against least
  privilege.
