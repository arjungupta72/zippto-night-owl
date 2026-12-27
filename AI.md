# AI use and verification

ChatGPT (Codex) and its subagents helped inspect the v1.1 schema, write Python and SQLite, build the dashboard, draft the CFO memo and test results. The dashboard's question box uses local rules. It sends no prompts to a model.

## A mistake caught during analysis

An initial check tried to match the negative rows to deliveries using the full order ID. It found zero matches, which conflicted with the data dictionary. Inspecting the IDs showed that refunds carry an extra -R suffix. The corrected code checks the suffix, removes it only from refund IDs and verifies uniqueness and reconciliation. All 10,005 cleaned refunds matched original deliveries. None count as another delivery.

A separate check found only 1,133 byte-equivalent parsed rows but 3,702 repeated IDs. Source systems sometimes represented the same event with different clocks or city labels. After normalization, every repeated ID agreed on the business fields. The ID-based count is used in Q10.

## Verification evidence

- A second Python pass using CSV records and datetime arithmetic reproduced all 12 SQL results at displayed precision.
- SQLite reconstructs the full fixed-cost calendar by hour and checks the Python dashboard allocation against all 96 city-hour totals. The 896 store-nights cost ₹2,060,800 in total.
- Independent sample moments confirmed the primary experiment interval. The original display rounded extremely small p-values to zero. The report now shows p < 0.0001 where appropriate.
- Local tests exercised the dashboard filters, reset, drill-down, empty results and supported questions. Hosted access must be checked separately after deployment.

These are automated checks. They do not represent a personal review or sign-off by the candidate.
