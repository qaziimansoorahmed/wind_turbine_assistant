import json
import streamlit as st

# Import your working Azure AI Foundry assistant and all 3 wind turbine functions
from agent.foundry_agent import ask_assistant
from features.expected_energy.energy_calculator import calculate_expected_energy
from features.turbine_efficiency.efficiency_calculator import (
    calculate_turbine_efficiency,
)
from features.performance_analysis.performance_analyzer import (
    analyze_turbine_performance,
)

# Step 1: Set browser tab title, icon, and wide dashboard layout
st.set_page_config(
    page_title="Wind Turbine Performance Monitor",
    page_icon="🌬️",
    layout="wide",
)

# Step 2: Add modern styling (teal/emerald energy theme, clean cards, soft shadows)
st.markdown(
    """
    <style>
        .hero-banner {
            background: linear-gradient(120deg, #0f172a 0%, #0f766e 60%, #10b981 100%);
            color: white;
            padding: 1.8rem 2.2rem;
            border-radius: 16px;
            margin-bottom: 1.4rem;
            box-shadow: 0 8px 24px rgba(15, 23, 42, 0.14);
        }
        .hero-banner h1 {
            margin: 0;
            font-size: 2rem;
            font-weight: 700;
            color: white;
        }
        .hero-banner p {
            margin: 0.45rem 0 0 0;
            color: #d1fae5;
            font-size: 1.02rem;
        }
        .rule-card {
            border-radius: 10px;
            padding: 0.75rem 1rem;
            margin-bottom: 0.6rem;
            font-size: 0.92rem;
            border: 1px solid rgba(0, 0, 0, 0.06);
        }
        .rule-excellent { background: #ecfdf5; border-left: 4px solid #10b981; color: #065f46; }
        .rule-normal    { background: #fffbeb; border-left: 4px solid #f59e0b; color: #92400e; }
        .rule-poor      { background: #fef2f2; border-left: 4px solid #ef4444; color: #991b1b; }
        .welcome-box {
            background: #f8fafc;
            border: 1px solid #e2e8f0;
            border-radius: 12px;
            padding: 1.1rem 1.4rem;
            margin-bottom: 1rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# Step 3: Build the sidebar with color-coded rules and quick sample prompts
with st.sidebar:
    st.markdown("## ⚡ Performance Rules")
    st.caption("Company-defined turbine health thresholds.")

    st.markdown(
        '<div class="rule-card rule-excellent">🟢 <b>Excellent (90%+)</b><br>No immediate action required</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="rule-card rule-normal">🟡 <b>Normal (75% – 89.99%)</b><br>Continue monitoring</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="rule-card rule-poor">🔴 <b>Poor (Below 75%)</b><br>Maintenance inspection required</div>',
        unsafe_allow_html=True,
    )

    st.divider()
    st.markdown("### 🚀 Quick Sample Prompts")
    st.caption("Click any button to test your AI assistant:")

    if st.button("⚡ Expected Energy (WT-101)", use_container_width=True):
        st.session_state["pending_prompt"] = (
            "Calculate the expected energy generation for turbine WT-101, "
            "which has a rated power capacity of 100 kW and operated for 10 hours."
        )

    if st.button("📈 Efficiency Check (650 kWh)", use_container_width=True):
        st.session_state["pending_prompt"] = (
            "Calculate the efficiency of turbine WT-101 if its expected energy "
            "generation was 1,000 kWh and its actual generation was 650 kWh."
        )

    if st.button("🛠️ Performance Analysis (65%)", use_container_width=True):
        st.session_state["pending_prompt"] = (
            "Analyze the performance of turbine WT-101 with an efficiency of 65%."
        )

    if st.button("🔄 Full Turbine Report", use_container_width=True):
        st.session_state["pending_prompt"] = (
            "Turbine WT-101 has a rated power of 100 kW, ran for 10 hours, "
            "and actually generated 650 kWh. Give me expected energy, efficiency, "
            "performance status, and maintenance recommendation."
        )

    st.divider()
    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state["messages"] = []
        st.rerun()

# Step 4: Display the top hero banner
st.markdown(
    """
    <div class="hero-banner">
        <h1>🌬️ Wind Turbine Performance Monitoring Assistant</h1>
        <p>Powered by Azure AI Foundry &nbsp;•&nbsp; Real-Time Energy Forecasting, Efficiency &amp; Maintenance Insights</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# Step 5: Create two clean tabs — AI Chat and Quick Dashboard Tools
tab_chat, tab_dashboard = st.tabs(["💬 AI Monitoring Chat", "📊 Quick Turbine Check"])

# ---------------- TAB 1: AI MONITORING CHAT ----------------
with tab_chat:
    # Keep chat history in session memory
    if "messages" not in st.session_state:
        st.session_state["messages"] = []

    # Show a friendly welcome card when chat is empty
    if not st.session_state["messages"]:
        st.markdown(
            """
            <div class="welcome-box">
                <b>👋 Welcome to the Monitoring Desk!</b><br>
                Ask naturally about any turbine's <b>expected energy</b>, <b>efficiency percentage</b>,
                or <b>maintenance recommendation</b> — or click a quick prompt in the left sidebar.
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Display previous messages in the conversation
    for msg in st.session_state["messages"]:
        avatar = "👷" if msg["role"] == "user" else "🌬️"
        with st.chat_message(msg["role"], avatar=avatar):
            st.markdown(msg["content"])

    # Get question from either typing box or sidebar quick button
    typed_prompt = st.chat_input("Ask about a turbine (e.g., WT-101)...")
    pending_prompt = st.session_state.pop("pending_prompt", None)
    user_prompt = pending_prompt or typed_prompt

    # Send question to Azure AI Foundry and show the reply
    if user_prompt:
        st.session_state["messages"].append({"role": "user", "content": user_prompt})
        with st.chat_message("user", avatar="👷"):
            st.markdown(user_prompt)

        with st.chat_message("assistant", avatar="🌬️"):
            with st.spinner("⚙️ Analyzing turbine data with Azure AI Foundry..."):
                reply = ask_assistant(user_prompt)
            st.markdown(reply)

        st.session_state["messages"].append({"role": "assistant", "content": reply})

# ---------------- TAB 2: QUICK TURBINE CHECK ----------------
with tab_dashboard:
    col1, col2, col3 = st.columns(3)

    # Card 1: Expected Energy
    with col1:
        with st.container(border=True):
            st.markdown("### ⚡ Expected Energy")
            st.caption("Rated Power × Operating Hours")

            t_id_1 = st.text_input("Turbine ID", value="WT-101", key="t1")
            rated_power = st.number_input("Rated Power (kW)", min_value=0.0, value=100.0, step=10.0)
            op_hours = st.number_input("Operating Hours", min_value=0.0, value=10.0, step=1.0)

            if st.button("Calculate Energy", type="primary", use_container_width=True):
                raw = calculate_expected_energy(t_id_1, float(rated_power), float(op_hours))
                data = json.loads(raw)
                st.metric("Expected Energy", f"{data['expected_energy']:,.2f} kWh")
                with st.expander("View JSON output"):
                    st.json(data)

    # Card 2: Turbine Efficiency
    with col2:
        with st.container(border=True):
            st.markdown("### 📈 Turbine Efficiency")
            st.caption("(Actual / Expected) × 100")

            t_id_2 = st.text_input("Turbine ID", value="WT-101", key="t2")
            exp_energy = st.number_input("Expected Energy (kWh)", min_value=0.0, value=1000.0, step=50.0)
            act_energy = st.number_input("Actual Energy (kWh)", min_value=0.0, value=650.0, step=50.0)

            if st.button("Calculate Efficiency", type="primary", use_container_width=True):
                raw = calculate_turbine_efficiency(t_id_2, float(exp_energy), float(act_energy))
                data = json.loads(raw)
                if "error" in data:
                    st.error(f"❌ {data['error']}")
                else:
                    eff = data["efficiency_percentage"]
                    st.metric("Efficiency", f"{eff}%")
                    # Keep the progress bar safely between 0 and 100
                    st.progress(min(max(eff / 100.0, 0.0), 1.0))
                    with st.expander("View JSON output"):
                        st.json(data)

    # Card 3: Performance Analysis
    with col3:
        with st.container(border=True):
            st.markdown("### 🛠️ Health Analysis")
            st.caption("Company threshold check")

            t_id_3 = st.text_input("Turbine ID", value="WT-101", key="t3")
            eff_input = st.number_input("Efficiency (%)", min_value=0.0, max_value=150.0, value=65.0, step=1.0)

            if st.button("Analyze Turbine", type="primary", use_container_width=True):
                raw = analyze_turbine_performance(t_id_3, float(eff_input))
                data = json.loads(raw)
                status = data["performance_status"]
                rec = data["recommendation"]

                # Show a color-coded status banner based on turbine health
                if status == "Excellent":
                    st.success(f"🟢 **{status}** — {rec}")
                elif status == "Normal":
                    st.warning(f"🟡 **{status}** — {rec}")
                else:
                    st.error(f"🔴 **{status}** — {rec}")

                with st.expander("View JSON output"):
                    st.json(data)

# Step 6: Clean footer
st.divider()
st.caption("🌬️ Intelligent Wind Turbine Performance Monitoring Assistant • Built with Azure AI Foundry & Streamlit")
