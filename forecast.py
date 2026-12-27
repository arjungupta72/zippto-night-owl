"""Four-week planning baseline from published aggregate counts only."""
import csv
from collections import Counter
from datetime import date, timedelta
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent
LAUNCH = date(2026, 9, 28)


def run():
    cities = {}
    total = Counter()
    with (ROOT / "data/hourly.csv").open(encoding="utf-8-sig") as stream:
        for row in csv.DictReader(stream):
            if 0 <= int(row["hour"]) < 4:
                week = (int(row["week"]) if "week" in row else
                        (date.fromisoformat(row["date"]) - LAUNCH).days // 7 + 1)
                count = int(row["orders"])
                cities.setdefault(row["city"], Counter())[week] += count
                total[week] += count
    weeks = set(range(1, 9))
    assert set(total) == weeks and len(cities) == 4
    assert all(set(series) == weeks for series in cities.values())

    def evaluate(series):
        # A single four-week holdout matches the four-week planning horizon.
        train = [series[w] for w in range(1, 5)]
        test = [series[w] for w in range(5, 9)]
        errors = [abs(actual - mean(train)) for actual in test]
        naive = [abs(actual - train[-1]) for actual in test]
        return [mean(train), sum(test), mean(errors), sum(errors) / sum(test),
                mean(naive), mean(test), min(test), max(test)]

    base, actual, mae, wape, naive, prediction, low, high = evaluate(total)
    first = LAUNCH + timedelta(weeks=8)
    last = first + timedelta(days=27)
    lines = [
        "# Four-week night demand forecast", "",
        f"**Plan for {prediction * 4:,.0f} delivered night orders** from "
        f"{first:%d %B} to {last:%d %B %Y}, or {prediction:,.2f} a week. "
        f"Repeating the slowest or busiest of the last four weeks gives a planning "
        f"range of {low * 4:,} to {high * 4:,} orders. These are scenarios, not probability bounds.",
        "",
        "## Capacity by city", "",
        "For each city, average the last four full weeks of deliveries placed from "
        "00:00 to before 04:00 IST across both experiment arms. Use that weekly mean "
        "for each upcoming week. Fractional estimates preserve additivity.", "",
        "| City | " + " | ".join(f"{first + timedelta(weeks=i):%d %b}" for i in range(4)) +
        " | Four weeks |", "|---|---:|---:|---:|---:|---:|",
    ]
    studies = {city: evaluate(cities[city]) for city in sorted(cities)}
    studies["Network"] = evaluate(total)
    for city, result in studies.items():
        estimate = result[5]
        lines.append(f"| {city} |" + f" {estimate:,.2f} |" * 4 + f" {estimate * 4:,.0f} |")
    lines += [
        "", "## Backtest", "",
        "Freeze the forecast after 25 October. Fit on 28 September through 25 October "
        "and predict each of the next four weeks through 22 November without updating. "
        "Compare with simply repeating the week of 19 October. MAE is the mean absolute "
        "weekly error in orders. WAPE divides summed absolute errors by actual volume. "
        "The network row scores combined demand, so city errors can offset each other.", "",
        "| City | Predicted total | Actual total | MAE | WAPE | Last-week MAE |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for city, (level, observed, err, pct, naive_err, *_) in studies.items():
        lines.append(f"| {city} | {4*level:,.0f} | {observed:,} | {err:,.2f} | "
                     f"{pct:.2%} | {naive_err:,.2f} |")
    delta = 4 * base - actual
    lines += [
        "", f"The four-week average {'overpredicted' if delta >= 0 else 'underpredicted'} "
        f"network demand by {abs(delta):,.0f} orders. Its weekly MAE was "
        f"{'lower than' if mae < naive else 'equal to' if mae == naive else 'higher than'} "
        "the last-week baseline. Use the average to reduce sensitivity to any one week. "
        "One holdout cannot establish reliable seasonal effects or interval coverage.", "",
        "## Limits", "",
        "This estimates completed deliveries under the observed store footprint and fee mix. "
        "It excludes unserved demand. A fee change, store closure or holiday spike could "
        "move volume outside the planning range. Reforecast after a policy change using "
        "comparable paid-fee weeks. Check actuals each Monday before adjusting shifts.", "",
        "Reproduce with `python forecast.py` after building the hourly aggregates.", "",
    ]
    (ROOT / "forecast.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    run()
