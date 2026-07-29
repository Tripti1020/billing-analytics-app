"""
Smart Billing & Sales Analytics System
---------------------------------------
A Streamlit rewrite of a desktop (Tkinter) billing app, extended with a
SQLite-backed analytics dashboard.

Run with:
    streamlit run app.py
"""

import pandas as pd
import plotly.express as px
import streamlit as st

from database import init_db, save_bill, get_all_bills_df, get_all_items_df, clear_all_data
from seed_data import seed_demo_data

# ----------------------------------------------------------------------
# Page config & DB init
# ----------------------------------------------------------------------
st.set_page_config(page_title="Billing & Analytics System", page_icon="🧾", layout="wide")
init_db()

DISCOUNT_TIERS = [
    (5_000, 10_000, 2),
    (10_000, 15_000, 5),
    (15_000, 50_000, 10),
    (50_000, 100_000, 15),
    (100_000, 99_999_999, 20),
]
TAX_RATE = 18  # percent


def get_discount_pct(amount):
    for low, high, pct in DISCOUNT_TIERS:
        if low <= amount < high:
            return pct
    return 0


# ----------------------------------------------------------------------
# Session state for dynamic item rows
# ----------------------------------------------------------------------
if "n_items" not in st.session_state:
    st.session_state.n_items = 1

st.title("🧾 Smart Billing & Sales Analytics System")
st.caption("Generate customer invoices and explore live sales analytics — built with Python, Streamlit, SQLite & Pandas.")

tab_bill, tab_dashboard, tab_history = st.tabs(["📝 Create Bill", "📊 Analytics Dashboard", "📚 Bill History"])

# ========================================================================
# TAB 1 — CREATE BILL
# ========================================================================
with tab_bill:
    st.subheader("Customer Details")
    c1, c2, c3 = st.columns(3)
    with c1:
        customer_name = st.text_input("Customer Name")
    with c2:
        address = st.text_input("Address")
    with c3:
        phone = st.text_input("Phone", placeholder="10-digit number")

    st.subheader("Items")

    col_a, col_b = st.columns([1, 5])
    with col_a:
        if st.button("➕ Add Item Row"):
            st.session_state.n_items += 1
    with col_b:
        if st.session_state.n_items > 1 and st.button("➖ Remove Last Row"):
            st.session_state.n_items -= 1

    items = []
    header = st.columns([3, 2, 2, 2])
    header[0].markdown("**Item Name**")
    header[1].markdown("**Price (₹)**")
    header[2].markdown("**Quantity**")
    header[3].markdown("**Line Total**")

    for i in range(st.session_state.n_items):
        cols = st.columns([3, 2, 2, 2])
        name = cols[0].text_input("Item name", key=f"name_{i}", label_visibility="collapsed")
        price = cols[1].number_input("Price", key=f"price_{i}", min_value=0.0, step=1.0, label_visibility="collapsed")
        qty = cols[2].number_input("Qty", key=f"qty_{i}", min_value=0, step=1, label_visibility="collapsed")
        line_total = price * qty
        cols[3].markdown(f"₹ {line_total:,.2f}")
        if name and qty > 0:
            items.append({"item_name": name, "price": price, "quantity": qty, "total_price": line_total})

    st.divider()

    if st.button("🧮 Generate Bill", type="primary"):
        if not customer_name:
            st.error("Please enter the customer name.")
        elif not items:
            st.error("Please add at least one valid item (name, price, quantity).")
        else:
            subtotal = sum(i["total_price"] for i in items)
            tax = subtotal * TAX_RATE / 100
            gst_total = subtotal + tax
            discount_pct = get_discount_pct(gst_total)
            discount_amount = gst_total * discount_pct / 100
            grand_total = gst_total - discount_amount

            bill_id = save_bill(
                customer_name, address, phone, items,
                subtotal, tax, discount_pct, discount_amount, grand_total,
            )

            st.success(f"Bill #{bill_id} generated and saved.")

            receipt_lines = [
                "Antwal Store",
                "-" * 60,
                f"Bill No: {bill_id}",
                f"Name: {customer_name}    Address: {address}    Phone: +91 {phone}",
                "-" * 60,
                f"{'Item':<20}{'Price':>10}{'Qty':>8}{'Total':>12}",
                "-" * 60,
            ]
            for it in items:
                receipt_lines.append(
                    f"{it['item_name']:<20}{it['price']:>10,.2f}{it['quantity']:>8}{it['total_price']:>12,.2f}"
                )
            receipt_lines += [
                "-" * 60,
                f"{'Subtotal':<38}{subtotal:>20,.2f}",
                f"{'Tax (18%)':<38}{tax:>20,.2f}",
                f"{'Discount (' + str(discount_pct) + '%)':<38}{discount_amount:>20,.2f}",
                "-" * 60,
                f"{'GRAND TOTAL':<38}{grand_total:>20,.2f}",
                "-" * 60,
                "Thanks for visiting!",
            ]
            receipt_text = "\n".join(receipt_lines)

            st.text(receipt_text)
            st.download_button(
                "⬇️ Download Receipt (.txt)",
                data=receipt_text,
                file_name=f"bill_{bill_id}_{customer_name}.txt",
            )

            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Subtotal", f"₹{subtotal:,.0f}")
            m2.metric("Tax (18%)", f"₹{tax:,.0f}")
            m3.metric("Discount", f"{discount_pct}%  (₹{discount_amount:,.0f})")
            m4.metric("Grand Total", f"₹{grand_total:,.0f}")

# ========================================================================
# TAB 2 — ANALYTICS DASHBOARD
# ========================================================================
with tab_dashboard:
    bills_df = get_all_bills_df()
    items_df = get_all_items_df()

    if bills_df.empty:
        st.info("No bills yet. Generate a bill from the 'Create Bill' tab, or load demo data below.")
        if st.button("📥 Load Demo Data"):
            seed_demo_data()
            st.success("Demo data loaded! Switch tabs or refresh to see the dashboard.")
            st.rerun()
    else:
        st.subheader("Key Metrics")
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Total Revenue", f"₹{bills_df['grand_total'].sum():,.0f}")
        k2.metric("Total Bills", f"{len(bills_df):,}")
        k3.metric("Avg. Bill Value", f"₹{bills_df['grand_total'].mean():,.0f}")
        k4.metric("Total Discount Given", f"₹{bills_df['discount_amount'].sum():,.0f}")

        st.divider()

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**Revenue Over Time**")
            daily = bills_df.groupby("bill_date", as_index=False)["grand_total"].sum()
            fig = px.line(daily, x="bill_date", y="grand_total", markers=True,
                           labels={"bill_date": "Date", "grand_total": "Revenue (₹)"})
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            st.markdown("**Top-Selling Items (by quantity)**")
            top_items = (
                items_df.groupby("item_name", as_index=False)["quantity"]
                .sum()
                .sort_values("quantity", ascending=False)
                .head(10)
            )
            fig2 = px.bar(top_items, x="item_name", y="quantity",
                           labels={"item_name": "Item", "quantity": "Units Sold"})
            st.plotly_chart(fig2, use_container_width=True)

        col3, col4 = st.columns(2)

        with col3:
            st.markdown("**Revenue by Discount Tier**")
            tier_rev = bills_df.groupby("discount_pct", as_index=False)["grand_total"].sum()
            tier_rev["discount_pct"] = tier_rev["discount_pct"].astype(str) + "%"
            fig3 = px.pie(tier_rev, names="discount_pct", values="grand_total", hole=0.4)
            st.plotly_chart(fig3, use_container_width=True)

        with col4:
            st.markdown("**Top Customers (by spend)**")
            top_cust = (
                bills_df.groupby("customer_name", as_index=False)["grand_total"]
                .sum()
                .sort_values("grand_total", ascending=False)
                .head(10)
            )
            fig4 = px.bar(top_cust, x="customer_name", y="grand_total",
                           labels={"customer_name": "Customer", "grand_total": "Total Spend (₹)"})
            st.plotly_chart(fig4, use_container_width=True)

# ========================================================================
# TAB 3 — BILL HISTORY
# ========================================================================
with tab_history:
    bills_df = get_all_bills_df()
    if bills_df.empty:
        st.info("No bills generated yet.")
    else:
        st.dataframe(bills_df, use_container_width=True)
        st.download_button(
            "⬇️ Export all bills as CSV",
            data=bills_df.to_csv(index=False),
            file_name="all_bills.csv",
        )

        with st.expander("⚠️ Danger zone"):
            if st.button("Clear all data"):
                clear_all_data()
                st.warning("All data cleared. Refresh the page.")
