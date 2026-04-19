import streamlit as st
import requests
import pandas as pd

st.set_page_config(page_title="Antriofin Risk App", layout="centered")

# -----------------------------
# HEADER
# -----------------------------
st.title("💸 Antriofin Risk Analyzer")
st.markdown("### Make smarter financial decisions 🚀")

# -----------------------------
# INPUT SECTION
# -----------------------------
st.subheader("🧾 Enter Expense Details")

col1, col2 = st.columns(2)

with col1:
    amount = st.number_input("💰 Amount", min_value=1.0, value=1000.0)
    category = st.selectbox("📂 Category", [
        "Food", "Bills", "Health", "Transport",
        "Education", "Entertainment", "Shopping", "Luxury"
    ])

with col2:
    monthly_budget = st.number_input("📊 Monthly Budget", min_value=1.0, value=5000.0)
    spent_so_far = st.number_input("📉 Spent So Far", min_value=0.0, value=1000.0)

day = st.slider("📅 Day of Month", 1, 31, 10)

# -----------------------------
# ACTION BUTTON
# -----------------------------
if st.button("🚀 Analyze Risk"):

    data = {
        "amount": amount,
        "category": category,
        "monthly_budget": monthly_budget,
        "spent_so_far": spent_so_far,
        "day_of_month": day
    }

    try:
        response = requests.post("http://127.0.0.1:8000/risk", json=data)
        result = response.json()

        # -----------------------------
        # RESULT SECTION
        # -----------------------------
        st.subheader("📊 Risk Analysis")

        col1, col2 = st.columns(2)

        with col1:
            st.metric("Risk Score", f"{result['risk_score']}/100")

        with col2:
            st.metric("Risk Level", result["risk_level"])

        # Progress bar
        st.progress(result["risk_score"] / 100)

        # Message styling
        if result["risk_level"] == "Low":
            st.success(result["message"])
        elif result["risk_level"] == "Medium":
            st.warning(result["message"])
        else:
            st.error(result["message"])

        # -----------------------------
        # INSIGHTS SECTION
        # -----------------------------
        st.subheader("📈 Budget Insights")

        total_spent = result["insights"]["total_spent_after_purchase"]
        remaining = result["insights"]["budget_remaining"]

        col1, col2 = st.columns(2)

        with col1:
            st.metric("Total After Purchase", f"₹{total_spent:.2f}")

        with col2:
            st.metric("Remaining Budget", f"₹{remaining:.2f}")

        usage_percent = (total_spent / monthly_budget) * 100

        st.markdown(f"### 📊 Budget Usage: {usage_percent:.1f}%")
        st.progress(min(usage_percent / 100, 1.0))

        # -----------------------------
        # SMART INSIGHT
        # -----------------------------
        st.subheader("🧠 Smart Insight")

        if usage_percent < 50:
            st.info("You're managing your budget well. Keep it up! 💪")

        elif usage_percent < 80:
            st.warning("You're entering the caution zone. Watch discretionary spending.")

        else:
            st.error("You're at high risk of overspending this month!")

        # -----------------------------
        # CHART VISUALIZATION
        # -----------------------------
        st.subheader("📊 Spending Visualization")

        chart_data = pd.DataFrame({
            "Category": ["Spent", "Remaining"],
            "Amount": [total_spent, remaining]
        })

        st.bar_chart(chart_data.set_index("Category"))

        # -----------------------------
        # PREDICTION ENGINE
        # -----------------------------
        st.subheader("🔮 Spending Prediction")

        daily_avg = total_spent / day
        projected_month_end = daily_avg * 30

        st.write(f"📅 Estimated total spending by month end: ₹{projected_month_end:.2f}")

        if projected_month_end > monthly_budget:
            st.error("⚠️ At this rate, you will exceed your budget before the month ends.")
        else:
            st.success("✅ You're on track to stay within your budget.")

        # -----------------------------
        # RAW DATA (DEV VIEW)
        # -----------------------------
        with st.expander("🔍 View Raw API Data"):
            st.json(result)

    except:
        st.error("⚠️ Backend not running. Please start FastAPI server.")