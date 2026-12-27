"""Build the static dashboard with python app.py --build or use streamlit run app.py."""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def records(name):
    with (ROOT / "data" / name).open(encoding="utf-8-sig", newline="") as source:
        yield from csv.DictReader(source)


def dashboard():
    # Export only aggregate fields. Never embed source records or the source CSV itself.
    hours = [
        [int(r["week"]), r["city"], int(r["hour"]),
         int(r["orders"]), float(r["gmv"]), float(r["margin"]),
         int(r["on_time"]), int(r["eligible"]), r["arm"]]
        for r in records("hourly.csv")
    ]
    repeat = [
        [r["city"], r["period"], int(r["buyers"]), int(r["repeat_buyers"]),
         r["week"], r["arm"]]
        for r in records("repeat.csv")
    ]
    if not hours or not repeat:
        raise ValueError("Both aggregate tables must contain data.")
    payload = json.dumps([hours, repeat], allow_nan=False, separators=(",", ":"))
    template = (ROOT / "dashboard.html").read_text(encoding="utf-8")
    return template.replace("/*DATA*/null", payload.replace("<", r"\u003c"))


if __name__ == "__main__":
    if "--build" in sys.argv:
        (ROOT / "index.html").write_text(dashboard(), encoding="utf-8")
    else:
        import streamlit as st
        import streamlit.components.v1 as components

        st.set_page_config(page_title="Zippto | Night Owl", layout="wide")
        components.html(dashboard(), height=1120, scrolling=True)
