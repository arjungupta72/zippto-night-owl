"""User-randomized fee-waiver analysis. Only arm-level summaries leave SQLite."""

import argparse
import csv
import math
from datetime import date, timedelta
from pathlib import Path
import sqlite3
from statistics import stdev

LAUNCH = date(2026, 9, 28)
STOP = date(2026, 11, 23)  # Exclusive
ROOT = Path(__file__).resolve().parent
ARMS = ("control", "treatment")


def ratio(rows, numerator, denominator):
    """Estimate sum(x)/sum(y) and its standard error from one row per user."""
    total_y = sum(r[denominator] for r in rows)
    if total_y == 0:
        return None, None
    estimate = sum(r[numerator] for r in rows) / total_y
    # Delta method. Each user's orders stay together, even for order-level ratios.
    residuals = (r[numerator] - estimate * r[denominator] for r in rows)
    se = stdev(residuals) * math.sqrt(len(rows)) / total_y
    return estimate, se


def compare(period, metric, control, treatment):
    c, c_se = control
    t, t_se = treatment
    diff = lift = low = high = p = None
    if c is not None and t is not None:
        diff = t - c
        lift = 100 * diff / c if c > 0 else None
        se = math.hypot(c_se, t_se)
        if se > 0:
            low, high = diff - 1.96 * se, diff + 1.96 * se
            p = math.erfc(abs(diff) / (se * math.sqrt(2)))
    return dict(period=period, metric=metric, control=c, treatment=t,
                difference=diff, lift_pct=lift, ci_low=low, ci_high=high, p_value=p)


def user_metrics(db, start, stop, night=True):
    # Filter in the JOIN. A WHERE clause on orders would drop non-buyers.
    rows = {arm: [] for arm in ARMS}
    sql = """
        SELECT a.arm, count(o.user_id), sum(o.gmv), sum(o.margin)
        FROM assignments a
        LEFT JOIN orders o ON a.user_id = o.user_id
            AND o.date >= ? AND o.date < ?
            AND (? = 0 OR o.hour BETWEEN 0 AND 3)
        GROUP BY a.arm, a.user_id
    """
    for arm, n, gmv, margin in db.execute(sql, (start.isoformat(), stop.isoformat(), int(night))):
        if n and (gmv is None or margin is None):
            raise ValueError("Missing order values in the experiment")
        rows[arm].append((1, int(n > 0), n, gmv or 0, margin or 0, int(n >= 2)))
    return rows


def analyze(db):
    sizes = dict(db.execute("SELECT arm, count(*) FROM assignments GROUP BY arm"))
    if set(sizes) != set(ARMS) or min(sizes.values()) < 2:
        raise ValueError("Expected at least two assigned users in each of control and treatment")
    total = sum(sizes.values())
    if db.execute("SELECT count(DISTINCT user_id) FROM assignments").fetchone()[0] != total:
        raise ValueError("Assignment must be unique and non-null by user")
    srm_p = math.erfc(abs(sizes["control"] - sizes["treatment"]) / math.sqrt(2 * total))
    stop = STOP
    cities = list(db.execute("""
        SELECT coalesce(city, 'Unknown'), sum(arm = 'control'), sum(arm = 'treatment')
        FROM assignments GROUP BY city ORDER BY city
    """))
    if db.execute("SELECT 1 FROM orders WHERE gmv IS NULL OR margin IS NULL LIMIT 1").fetchone():
        raise ValueError("Missing GMV or variable contribution")
    results = []

    def summarize(period, groups, metrics):
        for label, x, y in metrics:
            values = [ratio(groups[arm], x, y) for arm in ARMS]
            results.append(compare(period, label, *values))

    # Tuple positions: 0 assigned, 1 converted, 2 orders, 3 GMV, 4 contribution, 5 repeat.
    frequency = ("Orders / assigned user", 2, 0)
    summarize("Pre-launch (all hours)", user_metrics(db, LAUNCH - (stop - LAUNCH), LAUNCH, False),
              [frequency, ("GMV / assigned user (INR)", 3, 0)])
    summarize("Post-launch nights", user_metrics(db, LAUNCH, stop), [
        frequency, ("Conversion", 1, 0), ("Orders / buyer", 2, 1),
        ("AOV (INR)", 3, 2), ("Margin / assigned user (INR)", 4, 0),
        ("Margin / order (INR)", 4, 2), ("2+ orders / assigned user", 5, 0)])
    start = LAUNCH
    while start < stop:
        end = min(stop, start + timedelta(days=7))
        label = start.isoformat() + (" (partial)" if (end - start).days < 7 else "")
        summarize(label, user_metrics(db, start, end), [frequency])
        start = end
    return sizes, srm_p, cities, results


def fmt(x):
    if x is None:
        return "—"
    if x and abs(x) < 0.0001:
        return f"{x:.2g}"
    return f"{x:,.4f}"


def fmt_p(p):
    # Extremely small normal tail probabilities may round to zero in floating point.
    return "< 0.0001" if p is not None and p < 0.0001 else fmt(p)


def report(sizes, srm_p, cities, results):
    balance = "Check the allocation before interpreting effects." if srm_p < .05 else "No detectable count imbalance."
    lines = [
        "# Night delivery fee experiment", "",
        f"Control has {sizes['control']:,} assigned users and the waiver has {sizes['treatment']:,}. "
        f"The 50/50 allocation check gives p = {fmt(srm_p)} (Pearson chi-square, 1 df). {balance} "
        "Pre-launch differences below check baseline behavior. Neither check proves random assignment.", "",
        "| City | Control | Waiver | Control mix | Waiver mix |",
        "|---|---:|---:|---:|---:|",
        *(f"| {city} | {c:,} | {t:,} | {c / sizes['control']:.2%} | {t / sizes['treatment']:.2%} |"
          for city, c, t in cities), "",
        f"From {LAUNCH} through {STOP - timedelta(days=1)}, count delivered orders placed from midnight "
        "to before 04:00 IST. Keep every assigned user, including non-buyers. Conversion and repeat "
        "are proportions of assigned users with at least one and at least two orders, respectively. "
        "AOV and margin per order describe the realized order mix. Margin here uses variable "
        "contribution before shared store costs, which do not vary by a user's assignment.", "",
        "Differences equal waiver minus control. Intervals and two-sided p-values use large-sample "
        "user-level standard errors, with the delta method for ratios. A dash marks an undefined value "
        "or a test without estimable variation. Relative lift requires a positive control baseline.", ""
    ]
    for row in (results[2], results[6]):
        if row["p_value"] is not None:
            finding = "statistically significant" if row["p_value"] < 0.05 else "inconclusive"
            lines.extend([f"**{row['metric']}** changed by {fmt(row['difference'])} "
                          f"(95% CI {fmt(row['ci_low'])} to {fmt(row['ci_high'])}, "
                          f"p {'< 0.0001' if row['p_value'] < 0.0001 else '= ' + fmt(row['p_value'])}). "
                          f"The difference is {finding} at 5%.", ""])
    for label, subset in [("Balance and outcomes", results[:9]), ("Weekly orders per assigned user", results[9:])]:
        lines.extend([f"## {label}", "",
                      "| Period or outcome | Control | Waiver | Difference | 95% CI | Lift (%) | p |",
                      "|---|---:|---:|---:|---:|---:|---:|"])
        for row in subset:
            name = row["period"] if label.startswith("Weekly") else row["metric"]
            if row["period"].startswith("Pre"):
                name = "Pre-launch, all hours / " + name
            ci = "—" if row["ci_low"] is None else f"[{fmt(row['ci_low'])}, {fmt(row['ci_high'])}]"
            values = [name, fmt(row["control"]), fmt(row["treatment"]), fmt(row["difference"]),
                      ci, fmt(row["lift_pct"]), fmt_p(row["p_value"])]
            lines.append("| " + " | ".join(values) + " |")
        lines.append("")
    weeks = [r for r in results[9:] if "partial" not in r["period"]]
    if len(weeks) >= 2:
        lines.append(f"The gap changed from {fmt(weeks[0]['difference'])} orders per assigned user "
                     f"in the first full week to {fmt(weeks[-1]['difference'])} in the last. "
                     "Weekly comparisons are exploratory and unadjusted for multiple tests. "
                     "Demand during a waiver cannot establish retention after fees return.")
    return "\n".join(lines) + "\n"


def run(connection, output_dir=ROOT):
    sizes, p, cities, results = analyze(connection)
    root = Path(output_dir)
    (root / "data").mkdir(parents=True, exist_ok=True)
    with (root / "data" / "experiment.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)
    (root / "experiment.md").write_text(report(sizes, p, cities, results), encoding="utf-8")
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path)
    parser.add_argument("output_dir", nargs="?", type=Path, default=ROOT)
    args = parser.parse_args()
    if not args.database.is_file():
        parser.error("Supply an existing private SQLite database")
    with sqlite3.connect(args.database.resolve().as_uri() + "?mode=ro", uri=True) as db:
        run(db, args.output_dir)
