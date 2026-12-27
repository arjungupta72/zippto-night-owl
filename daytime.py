"""Check daytime substitution with equal pre/post windows and the randomized waiver."""

import argparse
import sqlite3
from datetime import timedelta
from pathlib import Path
from statistics import mean

from experiment import ARMS, LAUNCH, ROOT, STOP, compare, fmt, fmt_p, ratio


def run(db, output=ROOT):
    start = LAUNCH - (STOP - LAUNCH)
    query = """
        SELECT a.arm, 1 AS assigned,
               count(*) FILTER (WHERE date < :launch AND hour >= 4) AS pre_day,
               count(*) FILTER (WHERE date >= :launch AND hour >= 4) AS post_day,
               count(*) FILTER (WHERE date >= :launch AND hour < 4) AS post_night,
               coalesce(sum(margin) FILTER (WHERE date >= :launch), 0) AS post_variable
        FROM assignments a LEFT JOIN orders o
        ON o.user_id = a.user_id AND date >= :start AND date < :stop
        GROUP BY a.user_id, a.arm
    """
    params = dict(start=start.isoformat(), launch=LAUNCH.isoformat(), stop=STOP.isoformat())
    users = list(db.execute(query, params))
    n, distinct = db.execute("SELECT count(*), count(DISTINCT user_id) FROM assignments").fetchone()
    assert n == distinct == len(users) and {r[0] for r in users} == set(ARMS)
    lines = [
        "# Did night orders replace daytime orders?", "",
        f"Compare {start} through {LAUNCH - timedelta(days=1)} with {LAUNCH} through "
        f"{STOP - timedelta(days=1)}. Both windows cover eight weeks. Daytime includes orders "
        "placed from 04:00 until midnight IST. Count cleaned, delivered orders and retain all "
        f"{n:,} assigned users, including those with zero orders.", "",
        "## Daytime orders per user by subsequent behavior", "",
        "| Post-launch cohort | Users | Before | After | Change | Night orders after launch |",
        "|---|---:|---:|---:|---:|---:|"
    ]
    changes = []
    for night, label in [(True, "Night buyers"), (False, "No night orders")]:
        cohort = [r for r in users if (r[4] > 0) == night]
        pre, post, overnight = [mean(r[i] for r in cohort) for i in (2, 3, 4)]
        changes.append(post - pre)
        lines.append(f"| {label} | {len(cohort):,} | {pre:.4f} | {post:.4f} | "
                     f"{post - pre:+.4f} | {overnight:.4f} |")
    lines.extend([
        "", f"The change for night buyers minus the change for other users was "
        f"{changes[0] - changes[1]:+.4f} daytime orders per user. Night buyers selected themselves "
        "after launch. Baseline demand, changing habits and the waiver itself can influence who "
        "enters that group. This comparison cannot identify how many orders moved to night.", "",
        "## Randomized check for spillover from the waiver", "",
        "Each row compares assigned groups, including non-buyers. Differences are waiver minus "
        "control. The 95% intervals and two-sided p-values use independent arm means and "
        "user-level sample variances. These exploratory tests have no multiplicity adjustment.", "",
        "| Outcome per assigned user | Control | Waiver | Difference | 95% CI | p |",
        "|---|---:|---:|---:|---:|---:|"
    ])
    groups = {arm: [(*r, r[3] - r[2], r[3] + r[4]) for r in users if r[0] == arm] for arm in ARMS}
    effects = {}
    for index, label in [(2, "Daytime before launch"), (3, "Daytime after launch"),
                         (6, "Daytime change"), (4, "Night after launch"),
                         (7, "All orders after launch"), (5, "All-hours variable contribution after launch (INR)")]:
        result = compare("Eight weeks", label, *(ratio(groups[a], index, 1) for a in ARMS))
        effects[index] = result
        c, t, d, low, high, p = (result[k] for k in (
            "control", "treatment", "difference", "ci_low", "ci_high", "p_value"))
        interval = f"[{fmt(low)}, {fmt(high)}]" if low is not None else "Undefined"
        lines.append(f"| {label} | {fmt(c)} | {fmt(t)} | {fmt(d)} | {interval} | {fmt_p(p)} |")
    day = effects[3]
    if day["p_value"] is None or day["p_value"] >= .05:
        interpretation = "The daytime estimate is inconclusive. Some displacement remains possible."
    elif day["difference"] < 0:
        interpretation = "The waiver reduced daytime demand, consistent with some displacement."
    else:
        interpretation = "The waiver increased average daytime demand."
    lines.extend([
        "", f"{interpretation} Across all hours the estimated waiver effect was "
        f"{effects[7]['difference']:+.4f} orders and INR {effects[5]['difference']:+.2f} "
        "in contribution per assigned user before shared store costs.", "",
        "Both groups could order at night. To isolate the effect of opening at midnight, "
        "randomize opening dates across comparable store catchments and track all-hours "
        "contribution including fixed costs. Monitor neighboring stores for displaced demand."
    ])
    (Path(output) / "daytime.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path)
    args = parser.parse_args()
    with sqlite3.connect(args.database.resolve().as_uri() + "?mode=ro", uri=True) as db:
        run(db)
