"""Local read-only supply chain dashboard."""
import calendar
import re
from datetime import date
from pathlib import Path

import duckdb
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Supply chain intelligence", layout="wide")
database = Path(__file__).resolve().parent / "data/models/seed-42.duckdb"
if not database.exists():
    st.info("Build the reference database with python main.py generate and python main.py build.")
    st.stop()


def metric(column, label, value, pattern):
    column.metric(label, "—" if pd.isna(value) else format(value, pattern))


def show_rows(frame, title, filename):
    st.subheader(title)
    st.caption(f"{len(frame):,} matching records")
    st.dataframe(frame, hide_index=True, width="stretch")
    st.download_button("Download displayed rows", frame.to_csv(index=False).encode("utf-8-sig"),
                       file_name=filename, mime="text/csv")


def chart(frame, x, y, labels, kind="bar"):
    if frame.empty:
        st.caption("No observations match these filters.")
        return
    plot = px.line if kind == "line" else px.bar
    fig = plot(frame, x=x, y=y, labels=labels, color_discrete_sequence=["#11756b"])
    fig.update_layout(height=260, margin=dict(t=8, b=10, l=0, r=12))
    st.plotly_chart(fig, use_container_width=True)


with duckdb.connect(str(database), read_only=True) as db:
    db.execute("SET TimeZone='UTC'")
    st.sidebar.title("Supply chain")
    page = st.sidebar.radio("Workspace", ["Executive overview", "Supplier scorecard",
                                          "Inventory & reorder", "Procurement process"])
    months = [v[0] for v in db.execute(
        "SELECT DISTINCT month_start FROM dim_calendar ORDER BY 1 DESC").fetchall()]
    month = st.sidebar.selectbox("Reporting month", months, format_func=lambda d: d.strftime("%B %Y"))
    cutoff = date(month.year, month.month, calendar.monthrange(month.year, month.month)[1])

    def dimension(label, query):
        options = [None] + [v[0] for v in db.execute(query).fetchall()]
        return st.sidebar.selectbox(label, options, format_func=lambda v: v or "All", key=label)

    warehouse = dimension("Warehouse", "SELECT warehouse_id FROM dim_warehouse ORDER BY 1")
    category = dimension("Category", "SELECT DISTINCT category FROM dim_product ORDER BY 1")
    filters = {"month": month, "cutoff": cutoff, "warehouse": warehouse, "category": category}
    where = "($warehouse IS NULL OR warehouse_id=$warehouse) AND ($category IS NULL OR category=$category)"
    if page in ("Supplier scorecard", "Procurement process"):
        filters["supplier"] = dimension("Supplier", "SELECT supplier_id FROM dim_supplier ORDER BY 1")
        where += " AND ($supplier IS NULL OR supplier_id=$supplier)"

    def query(statement):
        parameters = {k: filters[k] for k in set(re.findall(r"\$(\w+)", statement))}
        return db.execute(statement, parameters).fetchdf()

    st.title(page)
    st.caption(f"{month:%B %Y}  ·  {warehouse or 'All warehouses'}  ·  {category or 'All categories'}  ·  Synthetic data")
    if page == "Executive overview":
        sales = f"FROM fulfillment_at($cutoff) WHERE promise_month=$month AND {where}"
        stock = f"FROM mart_inventory WHERE snapshot_date BETWEEN $month AND $cutoff AND {where}"
        service = query("SELECT rate_pct(countif(otif), count(otif)) AS otif, countif(open_overdue) AS overdue " + sales).iloc[0]
        balance = query("SELECT rate_pct(countif(stockout),count(*)) AS stockout_pct, "
                        "sum(inventory_value) FILTER (WHERE snapshot_date=$cutoff) AS closing " + stock).iloc[0]
        cols = st.columns(4)
        metric(cols[0], "On time and in full (%)", service.otif, ".2f")
        metric(cols[1], "Open overdue lines", service.overdue, ",.0f")
        metric(cols[2], "Stockout days (%)", balance.stockout_pct, ".2f")
        metric(cols[3], "Closing inventory (USD)", balance.closing, ",.0f")
        st.subheader("Daily stockout rate")
        daily = query("SELECT snapshot_date, rate_pct(countif(stockout),count(*)) AS stockout_pct " +
                      stock + " GROUP BY snapshot_date ORDER BY snapshot_date")
        chart(daily, "snapshot_date", "stockout_pct", {"snapshot_date": "Date", "stockout_pct": "Stockout rate (%)"}, "line")
        frame = query("SELECT order_line_id, product_id, warehouse_id, promised_date, delivered_date, "
                      "ordered_qty, delivered_qty, partial_delivery, open_overdue " + sales +
                      " AND (otif IS FALSE OR open_overdue) ORDER BY promised_date, order_line_id")
        show_rows(frame, "Fulfillment exceptions", "fulfillment_exceptions.csv")
    elif page == "Supplier scorecard":
        purchases = f"FROM supplier_at($cutoff) WHERE promise_month=$month AND {where}"
        scores = query("SELECT supplier_id, count(on_time) AS received_lines, "
                       "rate_pct(countif(on_time),count(on_time)) AS on_time_pct, avg(lead_days) AS mean_lead_days, "
                       "countif(open_overdue) AS open_overdue, countif(partial_receipt) AS short_receipts " +
                       purchases + " GROUP BY supplier_id ORDER BY supplier_id")
        st.subheader("Mean receipt lead time")
        chart(scores, "supplier_id", "mean_lead_days", {"supplier_id": "Supplier", "mean_lead_days": "Days"})
        st.dataframe(scores, hide_index=True, width="stretch")
        frame = query("SELECT po_line_id, supplier_id, warehouse_id, product_id, promised_date, receipt_date, "
                      "receipt_variance_days, ordered_qty, received_qty, open_overdue " + purchases +
                      " AND (open_overdue OR on_time IS FALSE OR partial_receipt) ORDER BY supplier_id, po_line_id")
        show_rows(frame, "Receipt exceptions", "receipt_exceptions.csv")
    elif page == "Inventory & reorder":
        controls = st.columns(2)
        filters["safety"] = controls[0].number_input("Scenario safety stock (units)", min_value=0, value=20)
        filters["lead"] = controls[1].number_input("Lead-time multiplier", min_value=0.0, value=1.0, step=0.1)
        positions = f"FROM inventory_scenario($cutoff,$safety,$lead) WHERE {where}"
        totals = query("SELECT count(reorder_flag) AS eligible, countif(reorder_flag) AS baseline, "
                       "countif(scenario_flag) AS scenario " + positions).iloc[0]
        for col, label, value in zip(st.columns(3), ["Eligible positions", "Baseline flags", "Scenario flags"], totals):
            metric(col, label, value, ",.0f")
        view = st.radio("Positions", ["Flagged in either case", "All positions"], horizontal=True)
        clause = " AND (reorder_flag OR scenario_flag)" if view.startswith("Flagged") else ""
        frame = query("SELECT product_id, warehouse_id, inventory_position, mean_daily_demand, days_of_supply, "
                      "lead_days, reorder_point, scenario_reorder_point, reorder_flag, scenario_flag, "
                      "on_hand_qty, on_order_qty, backorder_qty, inventory_value, excess_units, zero_demand_stock_units " +
                      positions + clause + " ORDER BY warehouse_id, product_id")
        show_rows(frame, "Replenishment decisions", "inventory_positions.csv")
    else:
        cycles = f"FROM procurement_at($cutoff) WHERE requested_at::DATE BETWEEN $month AND $cutoff AND {where}"
        totals = query("SELECT count(*) AS requests, avg(approval_hours) AS approval, "
                       "avg(order_to_receipt_days) AS receipt " + cycles).iloc[0]
        for col, label, value, pattern in zip(st.columns(3), ["Requests", "Mean approval hours", "Mean receipt days"],
                                              totals, [",.0f", ".1f", ".1f"]):
            metric(col, label, value, pattern)
        st.caption("Approval and receipt averages use cycles that reached the corresponding stage by month-end.")
        frame = query("SELECT po_line_id, supplier_id, warehouse_id, product_id, requested_at, approved_at, "
                      "ordered_at, received_at, approval_hours, order_to_receipt_days " + cycles +
                      " ORDER BY approval_hours DESC NULLS LAST, po_line_id")
        show_rows(frame, "Procurement cycles", "procurement_cycles.csv")
        st.markdown("**Proposed workflow** · Requester submits → approver approves or returns with a reason → "
                    "buyer issues the PO → receiving records actual units. The buyer follows up on overdue receipts.")
