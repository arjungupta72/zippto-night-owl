"""Render the twelve SQLite statements with their aggregate results."""
import re
import sqlite3
from pathlib import Path


def run(connection, output_dir):
    sql = Path(__file__).with_suffix(".sql").read_text(encoding="utf-8")
    parts = re.split(r"^-- Q(\d+) \| (.+)$", sql, flags=re.MULTILINE)
    assert parts[1::3] == [str(i) for i in range(1, 13)]
    lines = [
        "# Night Owl | 12 business answers", "",
        "All hours use IST. Night covers 00:00 up to 04:00, excluding 04:00. "
        "Launch was 28 September 2026. Order metrics use cleaned deliveries. "
        "Refund amounts are positive deductions linked to the original order. "
        "The margin column excludes fixed costs, so Q6 and Q7 subtract them once "
        "using every eligible store-night, including idle nights.", "",
        "These SQLite queries run against the private analysis database. "
        "Percentages are in percentage units. A dash indicates an undefined ratio.", "",
    ]
    for number, title, query in zip(parts[1::3], parts[2::3], parts[3::3]):
        cursor = connection.execute(query.strip())
        names = [item[0].replace("_", " ") for item in cursor.description]
        rows = cursor.fetchall()
        if not rows:
            raise ValueError(f"Q{number} returned no rows")
        lines += [f"## Q{number} · {title}", "", "| " + " | ".join(names) + " |",
                  "| " + " | ".join("---" for _ in names) + " |"]
        for row in rows:
            values = ["—" if v is None else f"{v:,}" if isinstance(v, (float, int))
                      else str(v) for v in row]
            lines.append("| " + " | ".join(values) + " |")
        lines += ["", "```sql", query.strip(), "```", ""]
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    (output / "answers.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path)
    parser.add_argument("output_dir", type=Path)
    args = parser.parse_args()
    with sqlite3.connect(args.database.resolve().as_uri() + "?mode=ro", uri=True) as con:
        run(con, args.output_dir)
