"""
Digital Workplace AI Trends Dashboard
Tracks emerging trends in AI-powered digital workplace tools
and surfaces strategic opportunities for enterprise employee experience teams.
"""

import json
import os
from pathlib import Path

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Digital Workplace AI Trends",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Load data ──────────────────────────────────────────────────────────────────
BASE = Path(__file__).parent

@st.cache_data
def load_tools():
    return json.loads((BASE / "data/tools_landscape.json").read_text())

@st.cache_data
def load_trends():
    return json.loads((BASE / "data/trend_signals.json").read_text())

tools_data = load_tools()
trends_data = load_trends()

# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🏢 Digital Workplace\n**AI Trends Dashboard**")
    st.markdown("---")

    st.markdown("### Filters")
    categories = sorted(set(t["category"] for t in trends_data))
    selected_cats = st.multiselect("Trend Categories", categories, default=categories)

    horizons = ["Now", "12 Months", "18 Months"]
    selected_horizons = st.multiselect("Time Horizon", horizons, default=horizons)

    min_signal = st.slider("Min Signal Strength", 1, 5, 1)

    st.markdown("---")
    st.markdown("### AI Analysis")
    api_key = st.text_input("Anthropic API Key", type="password",
                             value=os.environ.get("ANTHROPIC_API_KEY", ""),
                             help="Required for AI-generated strategic analysis")
    if api_key:
        os.environ["ANTHROPIC_API_KEY"] = api_key

    st.markdown("---")
    st.caption("Data: curated Q1-Q2 2026 | Built for Salesforce ES PM research")

# ── Filter trends ──────────────────────────────────────────────────────────────
filtered_trends = [
    t for t in trends_data
    if t["category"] in selected_cats
    and t["horizon"] in selected_horizons
    and t["signal_strength"] >= min_signal
]

# ── Header ─────────────────────────────────────────────────────────────────────
st.title("🏢 Digital Workplace AI Trends")
st.markdown("Strategic intelligence for Employee Success product and experience teams — Q1-Q2 2026")

# ── KPI Row ────────────────────────────────────────────────────────────────────
col1, col2, col3, col4 = st.columns(4)

opps  = sum(1 for t in filtered_trends if t["sentiment"] == "opportunity")
risks = sum(1 for t in filtered_trends if t["sentiment"] == "risk")
now_count = sum(1 for t in filtered_trends if t["horizon"] == "Now")
avg_signal = round(sum(t["signal_strength"] for t in filtered_trends) / max(len(filtered_trends), 1), 1)

col1.metric("Trends Tracked", len(filtered_trends), f"{len(trends_data)} total signals")
col2.metric("Opportunities", opps, "actionable now" if opps else None)
col3.metric("Risk Signals", risks, "require mitigation" if risks else None)
col4.metric("Avg Signal Strength", f"{avg_signal}/5", f"{now_count} active now")

st.markdown("---")

# ── Tab layout ─────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs([
    "📡 Trend Signals", "🗺 Technology Radar", "🏆 Competitive Landscape", "🤖 AI Strategy Lab"
])


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 1 — Trend Signals
# ═══════════════════════════════════════════════════════════════════════════════
with tab1:
    st.subheader("Emerging Trend Signals")
    st.caption(f"Showing {len(filtered_trends)} signals · sorted by signal strength")

    # Sort by signal strength desc
    sorted_trends = sorted(filtered_trends, key=lambda t: t["signal_strength"], reverse=True)

    # Signal strength bar chart
    if sorted_trends:
        fig_bar = go.Figure()
        colors = ["#ef4444" if t["sentiment"] == "risk" else "#10b981" for t in sorted_trends]
        fig_bar.add_trace(go.Bar(
            x=[t["signal_strength"] for t in sorted_trends],
            y=[t["title"] for t in sorted_trends],
            orientation="h",
            marker_color=colors,
            text=[f"  {t['horizon']}" for t in sorted_trends],
            textposition="outside",
        ))
        fig_bar.update_layout(
            height=max(300, len(sorted_trends) * 42),
            margin=dict(l=0, r=60, t=10, b=10),
            xaxis=dict(range=[0, 5.5], title="Signal Strength", tickvals=[1,2,3,4,5]),
            yaxis=dict(autorange="reversed"),
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            showlegend=False,
        )
        st.plotly_chart(fig_bar, use_container_width=True)

    st.markdown("---")

    # Trend cards
    for trend in sorted_trends:
        sentiment_color = "#fef2f2" if trend["sentiment"] == "risk" else "#f0fdf4"
        sentiment_icon  = "⚠️" if trend["sentiment"] == "risk" else "✦"
        signal_dots = "●" * trend["signal_strength"] + "○" * (5 - trend["signal_strength"])

        with st.expander(f"{sentiment_icon} **{trend['title']}** — {trend['category']} · `{trend['horizon']}`", expanded=False):
            c1, c2 = st.columns([3, 1])
            with c1:
                st.markdown(f"**Overview**\n\n{trend['description']}")
                st.markdown(f"**Strategic Implication**\n\n> {trend['implication']}")
                st.caption(f"📊 {trend['data_point']}")
            with c2:
                st.markdown(f"**Signal Strength**\n\n`{signal_dots}` {trend['signal_strength']}/5")
                st.markdown(f"**Horizon**\n\n`{trend['horizon']}`")
                st.markdown(f"**Sentiment**\n\n`{'⚠ Risk' if trend['sentiment'] == 'risk' else '✦ Opportunity'}`")
                if trend.get("relevant_tools"):
                    st.markdown("**Relevant Tools**")
                    for tool in trend["relevant_tools"]:
                        st.caption(f"· {tool}")
            st.markdown("**Tags:** " + " ".join(f"`{tag}`" for tag in trend.get("tags", [])))


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 2 — Technology Radar
# ═══════════════════════════════════════════════════════════════════════════════
with tab2:
    st.subheader("AI Tools Technology Radar")
    st.caption("Bubble size = AI depth score · X = market maturity · Y = current adoption · Color = category")

    tool_cats = sorted(set(t["category"] for t in tools_data))
    sel_tool_cats = st.multiselect("Filter categories", tool_cats, default=tool_cats, key="radar_cats")
    filtered_tools = [t for t in tools_data if t["category"] in sel_tool_cats]

    if filtered_tools:
        fig_radar = px.scatter(
            filtered_tools,
            x="maturity", y="adoption",
            size="ai_depth", color="category",
            text="name",
            hover_data={"name": True, "vendor": True, "key_feature": True,
                        "maturity": True, "adoption": True, "ai_depth": True},
            labels={"maturity": "Market Maturity (1-5)", "adoption": "Enterprise Adoption (1-5)", "ai_depth": "AI Depth"},
            title="",
            color_discrete_sequence=px.colors.qualitative.Bold,
        )
        fig_radar.update_traces(
            textposition="top center",
            marker=dict(opacity=0.8, sizemode="diameter", sizeref=0.4),
        )
        fig_radar.update_layout(
            height=560,
            plot_bgcolor="rgba(248,249,252,1)",
            paper_bgcolor="rgba(0,0,0,0)",
            xaxis=dict(range=[2.5, 5.3], gridcolor="#e2e6ef", title="Market Maturity →"),
            yaxis=dict(range=[2.0, 5.3], gridcolor="#e2e6ef", title="Enterprise Adoption →"),
            legend=dict(orientation="h", yanchor="bottom", y=-0.35),
        )

        # Quadrant labels
        for label, x, y in [
            ("EARLY ADOPTERS", 2.8, 4.8),
            ("LEADERS", 4.2, 4.8),
            ("NICHE PLAYERS", 2.8, 2.3),
            ("MATURING / STABLE", 4.2, 2.3),
        ]:
            fig_radar.add_annotation(x=x, y=y, text=label, showarrow=False,
                                     font=dict(size=9, color="#9ca3af"), xanchor="left")

        # Quadrant dividers
        fig_radar.add_hline(y=3.75, line_dash="dot", line_color="#d1d5db", line_width=1)
        fig_radar.add_vline(x=3.75, line_dash="dot", line_color="#d1d5db", line_width=1)

        st.plotly_chart(fig_radar, use_container_width=True)

    # Tool comparison table
    st.markdown("### Tool Comparison Table")
    cols_show = ["name", "vendor", "category", "maturity", "adoption", "ai_depth", "price_tier", "key_feature", "trend"]
    import pandas as pd
    df = pd.DataFrame(filtered_tools)[cols_show]
    df.columns = ["Tool", "Vendor", "Category", "Maturity", "Adoption", "AI Depth", "Price Tier", "Key Feature", "Trend"]
    df = df.sort_values("Adoption", ascending=False)

    def color_trend(val):
        if val == "rising": return "color: #10b981; font-weight:600"
        if val == "dominant": return "color: #0061fe; font-weight:600"
        return "color: #9ca3af"

    st.dataframe(df.style.applymap(color_trend, subset=["Trend"]), use_container_width=True, hide_index=True)


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 3 — Competitive Landscape
# ═══════════════════════════════════════════════════════════════════════════════
with tab3:
    st.subheader("Competitive Landscape — AI Depth by Category")

    import pandas as pd
    df_tools = pd.DataFrame(tools_data)

    # Heatmap: Vendor × Category → AI Depth
    pivot = df_tools.groupby(["vendor", "category"])["ai_depth"].max().reset_index()
    pivot_wide = pivot.pivot(index="vendor", columns="category", values="ai_depth").fillna(0)

    fig_heat = px.imshow(
        pivot_wide,
        color_continuous_scale=[[0, "#f8f9fc"], [0.3, "#dbeafe"], [0.7, "#3b82f6"], [1, "#1d4ed8"]],
        labels=dict(color="AI Depth"),
        aspect="auto",
        title="AI Depth by Vendor × Category (0 = not present, 5 = highest)",
        text_auto=True,
    )
    fig_heat.update_layout(
        height=420,
        margin=dict(l=0, r=0, t=40, b=0),
        paper_bgcolor="rgba(0,0,0,0)",
        coloraxis_showscale=False,
    )
    st.plotly_chart(fig_heat, use_container_width=True)

    st.markdown("---")

    # Adoption vs AI depth per vendor (grouped bar)
    vendor_agg = df_tools.groupby("vendor").agg(
        avg_adoption=("adoption", "mean"),
        avg_ai_depth=("ai_depth", "mean"),
        tools_count=("name", "count"),
    ).reset_index().sort_values("avg_adoption", ascending=False)

    fig_bar2 = go.Figure()
    fig_bar2.add_trace(go.Bar(name="Avg Adoption", x=vendor_agg["vendor"], y=vendor_agg["avg_adoption"],
                               marker_color="#0061fe", opacity=0.85))
    fig_bar2.add_trace(go.Bar(name="Avg AI Depth", x=vendor_agg["vendor"], y=vendor_agg["avg_ai_depth"],
                               marker_color="#8b5cf6", opacity=0.85))
    fig_bar2.update_layout(
        barmode="group", height=360,
        title="Vendor Comparison: Adoption vs AI Depth",
        yaxis=dict(range=[0, 5.5], title="Score (1-5)"),
        legend=dict(orientation="h", y=1.1),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(248,249,252,1)",
        margin=dict(l=0, r=0, t=50, b=0),
    )
    st.plotly_chart(fig_bar2, use_container_width=True)

    # Salesforce positioning callout
    st.info("""
**Salesforce Competitive Position**

Salesforce leads in **CRM AI** (Agentforce) and **Communication AI** (Slack AI), with strong mid-market reach.
Key gaps vs Microsoft: breadth of productivity suite AI, native document/email integration.
Key advantage: Agentforce's autonomous agent architecture is 12-18 months ahead of Microsoft's Copilot Agents in flexibility.
**Recommendation:** Double down on agent orchestration and workflow depth — don't compete on breadth.
    """)


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 4 — AI Strategy Lab
# ═══════════════════════════════════════════════════════════════════════════════
with tab4:
    st.subheader("AI Strategy Lab")
    st.caption("Use Claude to generate strategic analysis and 'big bet' recommendations from the trend data")

    if not os.environ.get("ANTHROPIC_API_KEY"):
        st.warning("Enter your Anthropic API key in the sidebar to enable AI analysis.")
    else:
        from utils.ai_analyzer import analyze_trends, generate_big_bet

        # ── Strategic Q&A ──────────────────────────────────────────────────────
        st.markdown("### Ask a Strategic Question")
        presets = [
            "What are the top 3 priorities for our Employee Success product roadmap in 2026?",
            "Which trends pose the biggest risk to employee experience if we ignore them?",
            "How should we position Salesforce Agentforce vs Microsoft Copilot for internal employees?",
            "What digital workplace trends should inform our onboarding experience redesign?",
        ]
        preset_choice = st.selectbox("Choose a preset question or write your own:", ["(custom)"] + presets)
        if preset_choice == "(custom)":
            query = st.text_area("Your strategic question:", height=80)
        else:
            query = preset_choice

        if st.button("🤖 Generate Analysis", type="primary"):
            if query.strip():
                with st.spinner("Claude is analyzing the trend data…"):
                    result = analyze_trends(filtered_trends, query)
                st.markdown("**AI Analysis:**")
                st.markdown(result)
            else:
                st.warning("Enter a question first.")

        st.markdown("---")

        # ── Big Bet Generator ──────────────────────────────────────────────────
        st.markdown("### Big Bet Generator")
        st.caption("Generate a bold strategic opportunity grounded in the trend data for a specific function.")

        functions = ["Employee Onboarding", "Performance Management", "L&D / Skills Development",
                     "Internal Mobility", "HR Service Delivery", "Workplace Productivity"]
        chosen_fn = st.selectbox("Choose a function:", functions)

        if st.button("⚡ Generate Big Bet", type="secondary"):
            with st.spinner("Generating strategic opportunity…"):
                bet = generate_big_bet(filtered_trends, chosen_fn)
            st.markdown("**Strategic Opportunity:**")
            st.success(bet)

        st.markdown("---")

        # ── Trend-to-Roadmap ───────────────────────────────────────────────────
        st.markdown("### Trend → Roadmap Mapping")
        st.caption("Select specific trends and map them to product roadmap themes.")
        sel_trends_names = st.multiselect(
            "Select trends to map:",
            [t["title"] for t in filtered_trends],
            default=[t["title"] for t in filtered_trends[:3]],
        )
        sel_trends = [t for t in filtered_trends if t["title"] in sel_trends_names]

        if sel_trends and st.button("📋 Map to Roadmap Themes"):
            roadmap_q = (
                "Based on these trends, suggest 3-5 specific product roadmap themes for an "
                "Employee Success product team. For each theme, give it a name, one-line description, "
                "and the top trend driving it."
            )
            with st.spinner("Mapping trends to roadmap…"):
                roadmap = analyze_trends(sel_trends, roadmap_q)
            st.markdown("**Roadmap Themes:**")
            st.markdown(roadmap)
