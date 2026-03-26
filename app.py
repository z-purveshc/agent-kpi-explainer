"""Streamlit app — Agent KPI Explainer Dashboard.

Displays per-agent feature attribution for KPI movement
(Total Clearance % · Pot Loss · Dec → Jan).
"""

import pathlib
import pandas as pd
import streamlit as st

CSV_PATH = pathlib.Path(__file__).parent / "agent_summary_total_clearance_pct_pot_loss.csv"
REASON_SLOTS = 5
EXCLUDE_REASONS = {"topic_website/app outage", "rules.facts_on_the_table.pay_total_amount_due_today"}
TIER_KEEP = "Evergreen"


@st.cache_data
def load_data() -> pd.DataFrame:
    """Load and pre-process the agent summary CSV."""
    return pd.read_csv(CSV_PATH)


def get_filtered_reasons(row: pd.Series) -> list[dict]:
    """Extract reason slots from a row, keeping only Evergreen tier and dropping excluded reasons."""
    reasons: list[dict] = []
    for i in range(1, REASON_SLOTS + 1):
        name = row.get(f"reason_{i}", "")
        tier = row.get(f"reason_{i}_tier", "")
        delta = row.get(f"reason_{i}_delta", "")
        attrib = row.get(f"reason_{i}_attrib_pct", "")
        if not name or pd.isna(name) or str(name).strip() == "":
            continue
        if str(tier).strip() != TIER_KEEP:
            continue
        if str(name).strip() in EXCLUDE_REASONS:
            continue
        reasons.append({
            "feature": str(name).strip(),
            "tier": str(tier).strip(),
            "delta": float(delta) if delta != "" and not pd.isna(delta) else 0.0,
            "attrib_pct": float(attrib) if attrib != "" and not pd.isna(attrib) else 0.0,
        })
    for idx, r in enumerate(reasons, start=1):
        r["rank"] = idx
    return reasons


def render_kpi_banner(row: pd.Series) -> None:
    """Render the KPI change banner at the top of the agent view."""
    kpi_a = float(row["kpi_a"])
    kpi_b = float(row["kpi_b"])
    delta = float(row["delta_kpi"])
    direction = str(row["kpi_direction"]).strip()
    is_rose = direction == "ROSE"

    kpi_color = "#16a34a" if is_rose else "#dc2626"
    arrow = "↑" if is_rose else "↓"
    delta_display = f"+{delta:.1f}" if delta > 0 else f"{delta:.1f}"

    st.markdown(
        f"""
        <div style="
            background: linear-gradient(135deg, {'#f0fdf4' if is_rose else '#fef2f2'}, {'#dcfce7' if is_rose else '#fee2e2'});
            border-left: 6px solid {kpi_color};
            border-radius: 12px;
            padding: 24px 32px;
            margin-bottom: 24px;
        ">
            <div style="display:flex; align-items:center; gap:24px; flex-wrap:wrap;">
                <div>
                    <span style="font-size:14px; color:#64748b; font-weight:500;">Dec KPI</span><br>
                    <span style="font-size:32px; font-weight:700; color:#1e293b;">{kpi_a:.1f}%</span>
                </div>
                <div style="font-size:32px; color:#94a3b8;">→</div>
                <div>
                    <span style="font-size:14px; color:#64748b; font-weight:500;">Jan KPI</span><br>
                    <span style="font-size:32px; font-weight:700; color:{kpi_color};">{kpi_b:.1f}%</span>
                </div>
                <div style="
                    background:{kpi_color};
                    color:white;
                    padding:8px 20px;
                    border-radius:24px;
                    font-size:20px;
                    font-weight:700;
                ">
                    {arrow} {delta_display}%
                </div>
                <div style="
                    background:{'#bbf7d0' if is_rose else '#fecaca'};
                    color:{kpi_color};
                    padding:6px 16px;
                    border-radius:8px;
                    font-size:14px;
                    font-weight:600;
                    text-transform:uppercase;
                    letter-spacing:1px;
                ">{direction}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_reason_card(reason: dict) -> None:
    """Render a single feature-reason card with attribution bar."""
    feat = reason["feature"]
    delta = reason["delta"]
    attrib = reason["attrib_pct"]
    rank = reason["rank"]

    feat_rose = delta > 0
    feat_color = "#16a34a" if feat_rose else "#dc2626"
    feat_arrow = "▲" if feat_rose else "▼"
    delta_str = f"+{delta:.2f}" if delta > 0 else f"{delta:.2f}"

    bar_fill_color = "#16a34a" if feat_rose else "#dc2626"

    st.markdown(
        f"""
        <div style="
            background: white;
            border: 1px solid #e2e8f0;
            border-radius: 12px;
            padding: 20px 24px;
            margin-bottom: 12px;
            box-shadow: 0 1px 3px rgba(0,0,0,0.04);
        ">
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:12px; flex-wrap:wrap; gap:8px;">
                <div style="display:flex; align-items:center; gap:10px;">
                    <span style="
                        background:#f1f5f9;
                        color:#475569;
                        font-weight:700;
                        font-size:13px;
                        padding:4px 10px;
                        border-radius:6px;
                    ">#{rank}</span>
                    <span style="font-size:16px; font-weight:600; color:#1e293b;">{feat}</span>
                </div>
                <div style="display:flex; align-items:center; gap:12px;">
                    <span style="
                        color:{feat_color};
                        font-weight:600;
                        font-size:14px;
                    ">{feat_arrow} {delta_str}</span>
                </div>
            </div>
            <div style="display:flex; align-items:center; gap:12px;">
                <span style="font-size:13px; color:#64748b; min-width:80px;">Attribution</span>
                <div style="
                    flex:1;
                    background:#f1f5f9;
                    border-radius:8px;
                    height:24px;
                    overflow:hidden;
                    position:relative;
                ">
                    <div style="
                        width:{min(attrib, 100)}%;
                        height:100%;
                        background: linear-gradient(90deg, {bar_fill_color}cc, {bar_fill_color});
                        border-radius:8px;
                        transition: width 0.5s ease;
                    "></div>
                </div>
                <span style="
                    font-size:15px;
                    font-weight:700;
                    color:{bar_fill_color};
                    min-width:52px;
                    text-align:right;
                ">{attrib:.1f}%</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    st.set_page_config(
        page_title="Agent KPI Explainer",
        page_icon="📊",
        layout="wide",
    )

    st.markdown(
        """
        <style>
            .block-container { max-width: 900px; padding-top: 2rem; }
            [data-testid="stSidebar"] { min-width: 280px; }
        </style>
        """,
        unsafe_allow_html=True,
    )

    df = load_data()

    st.markdown(
        """
        <div style="
            background: linear-gradient(135deg, #1e293b, #334155);
            border-radius: 14px;
            padding: 28px 32px;
            margin-bottom: 28px;
            color: white;
        ">
            <h1 style="margin:0 0 6px 0; font-size:26px; font-weight:700; color:white;">
                Agent KPI Explainer Dashboard
            </h1>
            <div style="display:flex; gap:24px; flex-wrap:wrap; margin-top:12px;">
                <span style="background:#475569; padding:6px 14px; border-radius:8px; font-size:14px;">
                    📅 Dec → Jan
                </span>
                <span style="background:#475569; padding:6px 14px; border-radius:8px; font-size:14px;">
                    📈 KPI: Total Clearance %
                </span>
                <span style="background:#475569; padding:6px 14px; border-radius:8px; font-size:14px;">
                    🏢 Workgroup: Pot Loss
                </span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.sidebar:
        st.markdown("### Filters")

        sorted_agents = sorted(df["user_id"].unique())
        selected_agent = st.selectbox(
            "Select Agent",
            options=sorted_agents,
            index=0,
        )

        st.markdown("---")
        st.markdown(
            f"""
            <div style="font-size:13px; color:#94a3b8;">
                <b>Total agents:</b> {len(sorted_agents)}<br>
                <b>Rose:</b> {len(df[df['kpi_direction']=='ROSE'])}<br>
                <b>Dropped:</b> {len(df[df['kpi_direction']=='DROPPED'])}<br>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown("---")
        st.markdown(
            """
            <div style="font-size:13px; color:#94a3b8;">
                <b>What is Attribution %?</b>
            </div>
            <div style="font-size:12px; color:#64748b; margin-top:6px; line-height:1.6;">
                Attribution % tells you how much each feature contributed
                to this agent's KPI change. It weighs three factors:<br><br>
                <b>1.</b> <b>Feature importance</b> — how strongly the feature
                predicts KPI outcomes across all agents.<br>
                <b>2.</b> <b>Agent-level movement</b> — how much the feature
                shifted for this specific agent (normalised to a common scale).<br>
                <b>3.</b> <b>Stability over time</b> — Evergreen features
                that are consistently predictive receive full credit.
            </div>
            """,
            unsafe_allow_html=True,
        )

    agent_row = df[df["user_id"] == selected_agent].iloc[0]

    st.markdown(f"#### Agent: `{selected_agent}`")
    render_kpi_banner(agent_row)

    reasons = get_filtered_reasons(agent_row)

    if not reasons:
        st.warning("No Evergreen-tier features found for this agent after filtering.")
        return

    st.markdown(
        f"""
        <div style="
            display:flex; align-items:center; gap:8px;
            margin-bottom:16px;
        ">
            <span style="font-size:18px; font-weight:600; color:#1e293b;">
                Feature Attribution
            </span>
            <span style="
                background:#f1f5f9;
                padding:4px 10px;
                border-radius:6px;
                font-size:13px;
                color:#64748b;
            ">{len(reasons)} feature{'s' if len(reasons) != 1 else ''}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    for reason in reasons:
        render_reason_card(reason)


if __name__ == "__main__":
    main()
