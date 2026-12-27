# Zippto Night Owl | Operating decision

**Modify night service and discontinue the blanket fee waiver.** Over eight weeks, 29,343 night deliveries generated ₹1,429,287 before fixed costs and lost ₹631,513 after them. The randomized waiver increased night orders per assigned user by 14.86% while reducing variable contribution per user by ₹12.48. Keep a monitored paid pilot in Bengaluru, gate Mumbai on cost coverage and pause the two highest-loss markets if staffing costs are avoidable.

[Decision memo and report](report.pdf) · [Live dashboard](https://arjungupta72.github.io/zippto-night-owl/) · [12 answers and SQL](answers.md) · [Experiment](experiment.md) · [AI use](AI.md)

## Live links

- **Public GitHub repository:** https://github.com/arjungupta72/zippto-night-owl
- **Live interactive dashboard (GitHub Pages):** https://arjungupta72.github.io/zippto-night-owl/ *(serves `index.html`; alternative to the platforms listed in the brief — Streamlit source `app.py` is also included below)*
- **Public report (PDF):** https://arjungupta72.github.io/zippto-night-owl/report.pdf *(also at [report.pdf](report.pdf) in this repository)*

## Explore the dashboard

Open the downloaded [index.html](index.html) in a browser. It runs offline. Alternatively run `python -m pip install -r requirements.txt` then `python -m streamlit run app.py`. The app reads only the bundled aggregates. On Streamlit Community Cloud select the main branch and `app.py`.

Start with Night and all other filters at All. Compare day and night, change week, city or treatment, then select a breakdown row to inspect the next level. Reset restores launch-to-date nights. The local question box recognizes supported metric and city-ranking prompts for the current filters. It has no external AI service. Group-filtered dashboard totals describe deliveries. Use the experiment analysis for effects per assigned user, including non-buyers.

## Evidence by requirement

| Item | Evidence |
|---|---|
| M1 | [Audit counts](data/audit.csv), report page 3 and [cleaning logic](build.py) |
| M2 | [City and hourly economics](data/economics.csv) for all 96 combinations and [independent SQL](economics.sql) |
| M3 | [Answer tables](answers.md) generated from [12 queries](answers.sql), also in the PDF appendix |
| M4 | [User-level comparison](experiment.md), [method](experiment.py), [unrounded estimates](data/experiment.csv) |
| M5 | [Streamlit entry point](app.py) and [dashboard source](dashboard.html) |
| M6 | [One-page CFO memo](report.pdf) on page 1 |
| M7 | [Tool use, verification and correction](AI.md) |
| Bonus | [Daytime comparison](daytime.md), [four-week forecast](forecast.md) and the dashboard question box |

## Reproduce from the private v1.1 files

Use a fresh environment with Python 3.11 or later, SQLite with window functions, pandas 2.2+ and NumPy. Run from this folder. Supply your own extracted dataset outside the checkout. The second argument creates a private working database containing customer-level observations. Use a new file and keep it outside the checkout.

```bash
python -m pip install "pandas>=2.2,<4" "numpy>=1.26"
python build.py "../private/input" "../analysis.db"
python validate.py "../analysis.db"
python daytime.py "../analysis.db"
python forecast.py
python app.py --build
```

The build regenerates audit, dashboard aggregates, hourly economics, answer tables and experiment estimates. The PDF is an editorial snapshot for v1.1. Rerun the SQL against the private database with any SQLite client. The tables are orders (delivered, one row per order), assignments (one row per assigned user), fixed (one row per enabled store and launch night) and audit (named counts). No raw dataset is needed to explore the dashboard.

## Definitions and checks

- The full sample runs 3 August to 22 November 2026. Launch was 28 September. Weeks start Monday. Night is [00:00, 04:00) IST by placement time. Normalize UTC and resolve city via store before testing duplicate consistency.
- Remove duplicate IDs and tests before matching each negative refund to its delivered order. Strip the final -R. Deduct the amount once for net GMV. Refund rate is refunded value divided by gross GMV. For AOV use gross GMV per delivery. On-time includes equality with the promise.
- Follow the cost sheet literally. Variable contribution is 22% of (GMV less discount) plus delivery fee, less hourly rider cost and ₹7 packaging. Report refunds separately. The PDF shows a sensitivity to reversing goods margin on refunds.
- Spread ₹2,300 across each enabled store-night's orders. The calendar includes all 896 store-nights, even if empty. An idle night would split its cost across four hours and evenly between arms for descriptive reporting. There were no idle nights. A blank per-order ratio means no deliveries. Fixed allocations by hour do not measure savings from closing one hour earlier.
- [Rollups](rollup.py) recompute distinct buyers for every selection. Repeat means at least two orders among customers with at least one in that selection. The randomized repeat outcome instead divides by everyone assigned. Store charges are shared, so the experiment measures variable contribution.
- [Validation](validate.py) compares all filter selections to SQL from delivered orders. The build independently checks fixed costs and city-hour totals. The experiment uses user-level uncertainty, exploratory weekly checks and a pre-launch balance comparison. No experiment randomized the availability of night service itself.
