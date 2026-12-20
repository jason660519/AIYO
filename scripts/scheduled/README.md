# Scheduled Tasks

Every recurring job in this repo is registered here. To add one:

1. Put the script in `scripts/scheduled/<task_name>/`.
2. Put the trigger in `.github/workflows/scheduled-<task-name>.yml`, with `workflow_dispatch` so it can also be run by hand.
3. Add a row to the table below. A test fails if a workflow has a schedule but no row here.

Rules:

- Prefer a plain script. Use an AI agent only for the step that needs judgement, and say so in the Purpose column.
- Stay silent when nothing changed. Open one GitHub issue when someone has to act, and never a second one for the same finding.
- Scheduled workflows run only from `main`, in UTC. GitHub can start them late, so do not rely on the exact minute.

| Task | Workflow | Schedule | Owner | Purpose | Output |
| --- | --- | --- | --- | --- | --- |
| [construction_cost_check](construction_cost_check/check_construction_costs.py) | `scheduled-construction-cost-check.yml` | 30 Jan, 1 May, 31 Jul and 31 Oct, 01:00 UTC, after each ABS release | jason660519 | Compare the ABS NSW apartment construction index with the quarter applied to the [cost rates](../../packages/Australia_New_South_Wales_Shared/data/construction_costs/README.md), and flag old sources. No AI | An issue when the index moved over 2% or a source is over 13 months old; otherwise nothing |
