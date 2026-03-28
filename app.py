import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

# ---------------------------------------------------------------------------
# PAGE CONFIG
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="PhonePe Transaction Insights",
    page_icon="📱",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------------------------------------------------------------------
# CUSTOM CSS
# ---------------------------------------------------------------------------
st.markdown("""
<style>
.stApp { background-color: #0d0f14; color: #e8eaf0; }
section[data-testid="stSidebar"] { background-color: #161a23; border-right: 1px solid #2a2f3e; }
.kpi-card { background:#1c2030; border:1px solid #2a2f3e; border-radius:12px; padding:18px 20px; margin-bottom:8px; }
.kpi-label { font-size:11px; color:#7a8099; text-transform:uppercase; letter-spacing:0.8px; margin-bottom:6px; }
.kpi-value { font-size:24px; font-weight:700; font-family:monospace; }
.kpi-delta { font-size:12px; margin-top:5px; }
.col-purple { color:#a78bfa; }
.col-teal   { color:#06d6a0; }
.col-coral  { color:#ff6b6b; }
.col-amber  { color:#fbbf24; }
.delta-up   { color:#06d6a0; }
.delta-dn   { color:#ff6b6b; }
h1, h2, h3  { color:#e8eaf0 !important; }
#MainMenu   { visibility:hidden; }
footer      { visibility:hidden; }
header      { visibility:hidden; }
[data-testid="metric-container"] {
    background:#1c2030; border:1px solid #2a2f3e; border-radius:12px; padding:16px;
}
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# PLOT LAYOUT DEFAULTS
# ---------------------------------------------------------------------------
DARK = dict(
    paper_bgcolor="#1c2030",
    plot_bgcolor="#1c2030",
    font=dict(color="#7a8099", family="sans-serif", size=12),
    xaxis=dict(gridcolor="#2a2f3e", linecolor="#2a2f3e"),
    yaxis=dict(gridcolor="#2a2f3e", linecolor="#2a2f3e"),
    margin=dict(l=20, r=20, t=40, b=20),
    legend=dict(bgcolor="#1c2030", bordercolor="#2a2f3e",
                borderwidth=1, font=dict(color="#7a8099"))
)

PAL = ["#7c5cfc", "#06d6a0", "#fbbf24", "#ff6b6b",
       "#a78bfa", "#38bdf8", "#fb923c", "#4a5168"]

# ---------------------------------------------------------------------------
# SAMPLE DATA
# ---------------------------------------------------------------------------
STATES = [
    "Maharashtra", "Karnataka", "Telangana", "Tamil Nadu", "Rajasthan",
    "Uttar Pradesh", "Gujarat", "Delhi", "Andhra Pradesh", "West Bengal",
    "Madhya Pradesh", "Punjab", "Haryana", "Kerala", "Bihar",
    "Odisha", "Jharkhand", "Assam", "Chhattisgarh", "Uttarakhand"
]
TXN_AMT = [284,241,198,187,162,155,148,141,128,117,
           104, 98, 91, 86, 79, 72, 68, 61, 54, 48]
TXN_CNT = [18.4,16.2,14.8,13.9,12.1,11.7,11.2,10.8,9.9,9.1,
            8.4, 7.8, 7.2, 6.9, 6.4, 5.8, 5.4, 4.9, 4.3, 3.8]

QUARTERS = [
    "Q1 21","Q2 21","Q3 21","Q4 21",
    "Q1 22","Q2 22","Q3 22","Q4 22",
    "Q1 23","Q2 23","Q3 23","Q4 23",
    "Q1 24","Q2 24"
]
TREND_A = [8.2,9.1,10.4,11.8,13.2,14.7,16.3,18.1,None,None,None,None,None,None]
TREND_B = [None,None,None,None,None,None,None,None,20.4,22.9,25.6,28.7,None,None]
TREND_C = [None,None,None,None,None,None,None,None,None,None,None,None,31.8,35.4]

TXN_TYPES = ["Merchant Payment","Peer to Peer","Recharge & Bills",
             "Financial Services","Others"]
TXN_PCTS  = [38.4, 29.7, 16.2, 10.8, 4.9]

BRANDS    = ["Xiaomi","Samsung","Vivo","OPPO","Realme","OnePlus","Apple","Others"]
BRAND_PCT = [26.4, 21.8, 14.2, 11.7, 9.4, 6.3, 4.8, 5.4]

USER_STATES = ["Maharashtra","UP","Karnataka","Tamil Nadu",
               "Gujarat","Rajasthan","West Bengal","Delhi"]
REG_USERS   = [68, 59, 52, 47, 44, 41, 38, 35]
APP_OPENS   = [42, 38, 33, 29, 28, 25, 24, 22]
GROWTH_YRS  = [2019, 2020, 2021, 2022, 2023, 2024]
GROWTH_USR  = [78, 142, 248, 362, 468, 534]

INS_CATS    = ["Term Life","Vehicle","Health","Home","Travel","Others"]
INS_PCTS    = [34, 28, 21, 9, 5, 3]
INS_STATES  = ["Maharashtra","Karnataka","Tamil Nadu","Gujarat","Delhi",
               "Telangana","Rajasthan","Andhra Pradesh","West Bengal","UP"]
INS_AMT     = [182, 154, 138, 122, 114, 108, 97, 89, 81, 74]
INS_QTRS    = ["Q1 22","Q2 22","Q3 22","Q4 22","Q1 23",
               "Q2 23","Q3 23","Q4 23","Q1 24","Q2 24"]
INS_GROW    = [18, 22, 26, 31, 38, 44, 52, 61, 71, 83]

DISTRICTS   = ["Bengaluru Urban","Mumbai","Hyderabad","Chennai","Pune",
               "New Delhi","Ahmedabad","Kolkata","Jaipur","Surat"]
DIST_AMT    = [41, 38, 31, 28, 24, 22, 19, 17, 15, 13]

REGIONS     = ["South","West","North","East","Central"]
REGION_PCTS = [32, 27, 22, 11, 8]

INDIA_STATES = {
    "Andaman & Nicobar":12, "Andhra Pradesh":128, "Arunachal Pradesh":11,
    "Assam":61, "Bihar":79, "Chandigarh":45, "Chhattisgarh":54,
    "Dadra and Nagar Haveli and Daman and Diu":18, "Delhi":141,
    "Goa":34, "Gujarat":148, "Haryana":91, "Himachal Pradesh":38,
    "Jammu & Kashmir":42, "Jharkhand":68, "Karnataka":241, "Kerala":86,
    "Ladakh":8, "Lakshadweep":5, "Madhya Pradesh":104, "Maharashtra":284,
    "Manipur":18, "Meghalaya":22, "Mizoram":9, "Nagaland":14,
    "Odisha":72, "Puducherry":28, "Punjab":98, "Rajasthan":162,
    "Sikkim":6, "Tamil Nadu":187, "Telangana":198, "Tripura":28,
    "Uttar Pradesh":155, "Uttarakhand":48, "West Bengal":117
}

# ---------------------------------------------------------------------------
# HELPER: KPI CARD
# ---------------------------------------------------------------------------
def kpi_card(label, value, delta, color_cls, up=True):
    arrow = "▲" if up else "▼"
    d_cls = "delta-up" if up else "delta-dn"
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value {color_cls}">{value}</div>
        <div class="kpi-delta {d_cls}">{arrow} {delta}</div>
    </div>""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# SIDEBAR
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("""
    <div style="padding:4px 0 20px">
        <div style="font-size:16px;font-weight:700;color:#e8eaf0">📱 PhonePe Pulse</div>
        <div style="font-size:11px;color:#7a8099;font-family:monospace">INSIGHTS DASHBOARD v2.0</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("**Filters**")

    year = st.selectbox(
        "Year",
        ["All Years","2019","2020","2021","2022","2023","2024"]
    )
    quarter = st.selectbox(
        "Quarter",
        ["All Quarters","Q1 (Jan-Mar)","Q2 (Apr-Jun)","Q3 (Jul-Sep)","Q4 (Oct-Dec)"]
    )
    region = st.selectbox(
        "Region",
        ["All India","North","South","East","West","Central"]
    )

    # Dynamic multiplier
    year_mult = {
        "All Years":1.0,"2024":1.0,"2023":0.82,
        "2022":0.65,"2021":0.48,"2020":0.31,"2019":0.18
    }
    qtr_mult = {
        "All Quarters":1.0,"Q1 (Jan-Mar)":0.84,
        "Q2 (Apr-Jun)":0.96,"Q3 (Jul-Sep)":1.08,"Q4 (Oct-Dec)":1.12
    }
    m = year_mult.get(year, 1.0)
    if year != "All Years":
        m = m * qtr_mult.get(quarter, 1.0)

    st.markdown("---")
    st.markdown(f"""
    <div style="background:#1c2030;border:1px solid #2a2f3e;
                border-radius:10px;padding:14px;font-size:13px">
        <div style="color:#7a8099;font-size:11px;margin-bottom:10px;
                    text-transform:uppercase;letter-spacing:0.8px">Live Stats</div>
        <div style="color:#e8eaf0;margin-bottom:6px">
            Txns: <b style="color:#a78bfa">{round(84.7*m,1)}B</b>
        </div>
        <div style="color:#e8eaf0;margin-bottom:6px">
            Amount: <b style="color:#06d6a0">Rs {round(142.4*m,1)}T</b>
        </div>
        <div style="color:#e8eaf0">
            States: <b style="color:#fbbf24">36</b>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("""
    <div style="background:rgba(6,214,160,0.08);border:1px solid rgba(6,214,160,0.3);
                color:#06d6a0;font-size:11px;padding:8px 12px;border-radius:8px;
                text-align:center;font-family:monospace">
        LIVE · PhonePe Pulse Data
    </div>""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# MAIN HEADER
# ---------------------------------------------------------------------------
st.markdown("""
<div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:24px">
    <div>
        <div style="font-size:22px;font-weight:700;color:#e8eaf0;letter-spacing:-0.5px">
            📱 PhonePe Transaction Insights
        </div>
        <div style="font-size:13px;color:#7a8099;margin-top:3px">
            Aggregated digital payment analytics across India
        </div>
    </div>
    <div style="background:rgba(6,214,160,0.08);border:1px solid rgba(6,214,160,0.2);
                padding:6px 14px;border-radius:20px;font-size:12px;color:#06d6a0">
        Updated Daily
    </div>
</div>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# TABS
# ---------------------------------------------------------------------------
tab1, tab2, tab3, tab4 = st.tabs(
    ["💳 Transactions", "🗺️ Map View", "👥 Users", "🛡️ Insurance"]
)

# ============================================================
# TAB 1 — TRANSACTIONS
# ============================================================
with tab1:
    st.subheader("Transaction Overview")

    # KPI row
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        kpi_card("Total Transactions", f"{round(84.7*m,1)}B",
                 "23.4% vs last period", "col-purple")
    with c2:
        kpi_card("Total Amount", f"Rs {round(142.4*m,1)}T",
                 "31.2% vs last period", "col-teal")
    with c3:
        kpi_card("Avg Transaction", "Rs 1,682",
                 "6.3% vs last period", "col-coral")
    with c4:
        kpi_card("Active States", "36",
                 "All UTs included", "col-amber", up=False)

    st.markdown("<br>", unsafe_allow_html=True)

    # Row 1: Donut + Line
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**Transaction Volume by Type**")
        fig1 = go.Figure(go.Pie(
            labels=TXN_TYPES,
            values=TXN_PCTS,
            hole=0.65,
            marker=dict(
                colors=PAL[:5],
                line=dict(color="#0d0f14", width=2)
            ),
            textinfo="label+percent",
            textfont=dict(size=11, color="#e8eaf0"),
            hovertemplate="<b>%{label}</b><br>%{value}%<extra></extra>"
        ))
        fig1.update_layout(
            **DARK, height=300, showlegend=False,
            annotations=[dict(
                text="Payment<br>Mix", x=0.5, y=0.5,
                font=dict(size=13, color="#7a8099"), showarrow=False
            )]
        )
        st.plotly_chart(fig1, use_container_width=True)

    with col2:
        st.markdown("**Quarterly Growth Trend**")
        fig2 = go.Figure()
        fig2.add_trace(go.Scatter(
            x=QUARTERS, y=TREND_A, name="2021-22",
            line=dict(color="#4a5168", width=2),
            mode="lines+markers", marker=dict(size=4),
            connectgaps=False
        ))
        fig2.add_trace(go.Scatter(
            x=QUARTERS, y=TREND_B, name="2022-23",
            line=dict(color="#a78bfa", width=2),
            mode="lines+markers", marker=dict(size=4),
            connectgaps=False
        ))
        fig2.add_trace(go.Scatter(
            x=QUARTERS, y=TREND_C, name="2023-24",
            line=dict(color="#06d6a0", width=2.5),
            mode="lines+markers", marker=dict(size=5),
            connectgaps=False
        ))
        fig2.update_layout(
            **DARK, height=300,
            yaxis=dict(gridcolor="#2a2f3e", ticksuffix="B"),
            xaxis=dict(gridcolor="#2a2f3e", tickangle=-30),
            legend=dict(
                bgcolor="#1c2030", bordercolor="#2a2f3e",
                orientation="h", yanchor="bottom", y=1.02,
                xanchor="right", x=1,
                font=dict(color="#7a8099")
            )
        )
        st.plotly_chart(fig2, use_container_width=True)

    # Row 2: Horizontal bar
    st.markdown("**Top 10 States by Transaction Amount**")
    df_s = pd.DataFrame({
        "State": STATES[:10],
        "Amount (Rs K Cr)": TXN_AMT[:10]
    })
    fig3 = px.bar(
        df_s.sort_values("Amount (Rs K Cr)"),
        x="Amount (Rs K Cr)", y="State",
        orientation="h", color="Amount (Rs K Cr)",
        color_continuous_scale=["#3d3478","#7c5cfc","#a78bfa"]
    )
    fig3.update_layout(**DARK, height=380, coloraxis_showscale=False)
    fig3.update_traces(marker_line_width=0)
    st.plotly_chart(fig3, use_container_width=True)

    # Row 3: Data table
    st.markdown("**State Performance Leaderboard**")
    cats = [
        "Peer-to-Peer","Merchant","Peer-to-Peer","Merchant","Recharge",
        "Merchant","Financial","Merchant","Peer-to-Peer","Recharge"
    ]
    total = sum(TXN_AMT[:10])
    df_tbl = pd.DataFrame({
        "Rank":           [f"#{i+1}" for i in range(10)],
        "State":          STATES[:10],
        "Transactions B": TXN_CNT[:10],
        "Amount Rs K Cr": TXN_AMT[:10],
        "Category":       cats,
        "Share %":        [round(a / total * 100, 1) for a in TXN_AMT[:10]]
    })
    st.dataframe(
        df_tbl, use_container_width=True, hide_index=True,
        column_config={
            "Transactions B": st.column_config.NumberColumn(format="%.1f B"),
            "Amount Rs K Cr": st.column_config.NumberColumn(format="Rs %d K Cr"),
            "Share %":        st.column_config.ProgressColumn(
                format="%.1f%%", min_value=0, max_value=30
            )
        }
    )

# ============================================================
# TAB 2 — MAP VIEW
# ============================================================
with tab2:
    st.subheader("Geographic Distribution")

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        kpi_card("Highest State",  "Maharashtra", "Rs 28.4T total",   "col-purple")
    with c2:
        kpi_card("Top District",   "Bengaluru",   "Rs 4.1T total",    "col-teal")
    with c3:
        kpi_card("Top Pincode",    "560001",      "Rs 890Cr txns",    "col-coral")
    with c4:
        kpi_card("Coverage",       "99.4%",       "Districts mapped", "col-amber", up=False)

    st.markdown("<br>", unsafe_allow_html=True)

    col1, col2 = st.columns([2, 1])

    with col1:
        st.markdown("**India — Transaction Density by State**")
        df_map = pd.DataFrame({
            "State":  list(INDIA_STATES.keys()),
            "Amount": list(INDIA_STATES.values())
        })
        fig_map = px.choropleth(
            df_map,
            geojson=(
                "https://gist.githubusercontent.com/jbrobst/"
                "56c13bbbf9d97d187fea01ca62ea5112/raw/"
                "e388c4cae20aa53cb5090210a42ebb9b765c0a36/"
                "india_states.geojson"
            ),
            featureidkey="properties.ST_NM",
            locations="State",
            color="Amount",
            color_continuous_scale=[
                "#1c2030","#3d3478","#5a4ab0",
                "#7c5cfc","#a78bfa","#c4b5fd"
            ],
            hover_name="State",
            labels={"Amount": "Rs K Crore"}
        )
        fig_map.update_geos(fitbounds="locations", visible=False,
                            bgcolor="#0d0f14")
        fig_map.update_layout(
            paper_bgcolor="#1c2030",
            plot_bgcolor="#1c2030",
            margin=dict(l=0, r=0, t=10, b=0),
            height=460,
            coloraxis_colorbar=dict(
                title="Rs K Cr",
                tickfont=dict(color="#7a8099"),
                title_font=dict(color="#7a8099"),
                bgcolor="#1c2030",
                bordercolor="#2a2f3e"
            ),
            font=dict(color="#7a8099")
        )
        st.plotly_chart(fig_map, use_container_width=True)

    with col2:
        st.markdown("**Region Split**")
        fig_reg = go.Figure(go.Pie(
            labels=REGIONS, values=REGION_PCTS, hole=0.6,
            marker=dict(colors=PAL[:5],
                        line=dict(color="#0d0f14", width=2)),
            textinfo="label+percent",
            textfont=dict(size=11, color="#e8eaf0"),
            hovertemplate="<b>%{label}</b><br>%{value}%<extra></extra>"
        ))
        fig_reg.update_layout(
            **DARK, height=260, showlegend=False,
            annotations=[dict(
                text="Regions", x=0.5, y=0.5,
                font=dict(size=12, color="#7a8099"), showarrow=False
            )]
        )
        st.plotly_chart(fig_reg, use_container_width=True)

        st.markdown("**Top Districts**")
        for dist, val in zip(DISTRICTS[:5], DIST_AMT[:5]):
            pct = int(val / DIST_AMT[0] * 100)
            st.markdown(f"""
            <div style="margin-bottom:10px">
                <div style="display:flex;justify-content:space-between;
                            font-size:12px;margin-bottom:3px">
                    <span style="color:#e8eaf0">{dist.split()[0]}</span>
                    <span style="color:#7a8099;font-family:monospace">
                        Rs {val}K Cr
                    </span>
                </div>
                <div style="height:4px;background:#2a2f3e;border-radius:2px">
                    <div style="height:4px;width:{pct}%;
                                background:linear-gradient(90deg,#7c5cfc,#a78bfa);
                                border-radius:2px"></div>
                </div>
            </div>""", unsafe_allow_html=True)

    st.markdown("**Top 10 Districts by Transaction Amount**")
    df_dist = pd.DataFrame({
        "District": DISTRICTS,
        "Amount (Rs K Cr)": DIST_AMT
    })
    fig_dist = px.bar(
        df_dist.sort_values("Amount (Rs K Cr)"),
        x="Amount (Rs K Cr)", y="District",
        orientation="h", color="Amount (Rs K Cr)",
        color_continuous_scale=["#1d5c4a","#0f9e78","#06d6a0"]
    )
    fig_dist.update_layout(**DARK, height=360, coloraxis_showscale=False)
    fig_dist.update_traces(marker_line_width=0)
    st.plotly_chart(fig_dist, use_container_width=True)

# ============================================================
# TAB 3 — USERS
# ============================================================
with tab3:
    st.subheader("User Analytics")

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        kpi_card("Registered Users", "530M+",  "18.7% YoY",          "col-purple")
    with c2:
        kpi_card("App Opens",        "47.2B",  "22.1% YoY",          "col-teal")
    with c3:
        kpi_card("Avg Opens/User",   "89",     "3.8% this quarter",  "col-coral")
    with c4:
        kpi_card("Top Brand",        "Xiaomi", "26.4% market share", "col-amber", up=False)

    st.markdown("<br>", unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**Device Brand Market Share**")
        st.caption("% of PhonePe users by handset brand")
        for brand, pct, color in zip(BRANDS, BRAND_PCT, PAL):
            bar_w = int(pct / max(BRAND_PCT) * 100)
            st.markdown(f"""
            <div style="display:flex;align-items:center;gap:10px;margin-bottom:14px">
                <div style="min-width:72px;font-size:13px;color:#e8eaf0">{brand}</div>
                <div style="flex:1;height:7px;background:#2a2f3e;border-radius:3px">
                    <div style="height:7px;width:{bar_w}%;
                                background:{color};border-radius:3px"></div>
                </div>
                <div style="min-width:40px;font-size:12px;font-family:monospace;
                            color:#7a8099;text-align:right">{pct}%</div>
            </div>""", unsafe_allow_html=True)

    with col2:
        st.markdown("**Registered Users vs App Opens by State**")
        fig_u = go.Figure()
        fig_u.add_trace(go.Bar(
            name="Registered Users (M)", x=USER_STATES, y=REG_USERS,
            marker_color="#7c5cfc", marker_line_width=0
        ))
        fig_u.add_trace(go.Bar(
            name="App Opens (100M)", x=USER_STATES, y=APP_OPENS,
            marker_color="#06d6a0", marker_line_width=0
        ))
        fig_u.update_layout(
            **DARK, height=300, barmode="group",
            xaxis=dict(gridcolor="#2a2f3e", tickangle=-30),
            legend=dict(
                bgcolor="#1c2030", bordercolor="#2a2f3e",
                orientation="h", yanchor="bottom", y=1.02,
                font=dict(color="#7a8099")
            )
        )
        st.plotly_chart(fig_u, use_container_width=True)

    st.markdown("**User Growth Trajectory 2019 - 2024**")
    fig_grow = go.Figure()
    fig_grow.add_trace(go.Scatter(
        x=GROWTH_YRS, y=GROWTH_USR,
        fill="tozeroy",
        fillcolor="rgba(124,92,252,0.12)",
        line=dict(color="#7c5cfc", width=2.5),
        mode="lines+markers+text",
        marker=dict(size=7, color="#7c5cfc",
                    line=dict(color="#0d0f14", width=2)),
        text=[f"{v}M" for v in GROWTH_USR],
        textposition="top center",
        textfont=dict(size=11, color="#a78bfa")
    ))
    fig_grow.update_layout(
        **DARK, height=280,
        yaxis=dict(gridcolor="#2a2f3e", ticksuffix="M"),
        xaxis=dict(gridcolor="#2a2f3e", dtick=1)
    )
    st.plotly_chart(fig_grow, use_container_width=True)

# ============================================================
# TAB 4 — INSURANCE
# ============================================================
with tab4:
    st.subheader("Insurance Insights")

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        kpi_card("Total Policies", "2.1B",     "44.2% YoY",    "col-purple")
    with c2:
        kpi_card("Total Premium",  "Rs 9.8T",  "38.6% YoY",    "col-teal")
    with c3:
        kpi_card("Avg Premium",    "Rs 4,667", "2.3% YoY",     "col-coral")
    with c4:
        kpi_card("Coverage",       "36 States","Pan India",    "col-amber", up=False)

    st.markdown("<br>", unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**Insurance by Category**")
        fig_ip = go.Figure(go.Pie(
            labels=INS_CATS, values=INS_PCTS, hole=0.62,
            marker=dict(
                colors=["#7c5cfc","#06d6a0","#fbbf24",
                        "#ff6b6b","#a78bfa","#38bdf8"],
                line=dict(color="#0d0f14", width=2)
            ),
            textinfo="label+percent",
            textfont=dict(size=11, color="#e8eaf0"),
            hovertemplate="<b>%{label}</b><br>%{value}%<extra></extra>"
        ))
        fig_ip.update_layout(
            **DARK, height=300, showlegend=False,
            annotations=[dict(
                text="Coverage<br>Mix", x=0.5, y=0.5,
                font=dict(size=12, color="#7a8099"), showarrow=False
            )]
        )
        st.plotly_chart(fig_ip, use_container_width=True)

    with col2:
        st.markdown("**Premium Growth (Quarterly)**")
        df_ig = pd.DataFrame({
            "Quarter": INS_QTRS,
            "Premium (Rs K Cr)": INS_GROW
        })
        fig_ig = px.bar(
            df_ig, x="Quarter", y="Premium (Rs K Cr)",
            color="Premium (Rs K Cr)",
            color_continuous_scale=["#4a1b1b","#993c3c","#ff6b6b"]
        )
        fig_ig.update_layout(**DARK, height=300, coloraxis_showscale=False)
        fig_ig.update_traces(marker_line_width=0)
        st.plotly_chart(fig_ig, use_container_width=True)

    st.markdown("**Top 10 States by Insurance Premium**")
    df_is = pd.DataFrame({
        "State": INS_STATES,
        "Premium (Rs K Cr)": INS_AMT
    })
    fig_is = px.bar(
        df_is.sort_values("Premium (Rs K Cr)"),
        x="Premium (Rs K Cr)", y="State",
        orientation="h", color="Premium (Rs K Cr)",
        color_continuous_scale=["#4a1b0c","#993c1d","#ff6b6b"]
    )
    fig_is.update_layout(**DARK, height=380, coloraxis_showscale=False)
    fig_is.update_traces(marker_line_width=0)
    st.plotly_chart(fig_is, use_container_width=True)

# ---------------------------------------------------------------------------
# FOOTER
# ---------------------------------------------------------------------------
st.markdown("---")
st.markdown("""
<div style="text-align:center;padding:12px 0;color:#4a5168;font-size:12px">
    Built with Streamlit and Plotly &nbsp;|&nbsp;
    Data: PhonePe Pulse GitHub &nbsp;|&nbsp;
    PhonePe Transaction Insights v2.0
</div>
""", unsafe_allow_html=True)
