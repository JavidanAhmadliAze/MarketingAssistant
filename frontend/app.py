import os
import time
import requests
import pandas as pd
import altair as alt
import streamlit as st

# ─────────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────────
BASE_URL = os.getenv("BACKEND_URL", "http://backend:8000")
POLL_TIMEOUT = 300  # seconds

st.set_page_config(
    page_title="DermaMetrics AI",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
# STYLING
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display:ital@0;1&family=DM+Mono:wght@300;400;500&display=swap');

/* Base */
html, body, [class*="css"] {
    font-family: 'DM Mono', monospace;
    background-color: #0a0a0f;
    color: #e8e4dc;
}

/* Hide default streamlit chrome */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 2rem; padding-bottom: 2rem; }

/* Sidebar */
section[data-testid="stSidebar"] {
    background-color: #0f0f18;
    border-right: 1px solid #1e1e2e;
}

section[data-testid="stSidebar"] .stButton button {
    background: transparent;
    border: 1px solid #2a2a3e;
    color: #a0a0c0;
    font-family: 'DM Mono', monospace;
    font-size: 0.78rem;
    letter-spacing: 0.05em;
    transition: all 0.2s ease;
}

section[data-testid="stSidebar"] .stButton button:hover {
    border-color: #c8ff00;
    color: #c8ff00;
    background: rgba(200, 255, 0, 0.05);
}

/* Primary button */
.stButton button[kind="primary"] {
    background: #c8ff00 !important;
    color: #0a0a0f !important;
    border: none !important;
    font-family: 'DM Mono', monospace !important;
    font-weight: 500 !important;
    letter-spacing: 0.08em !important;
}

.stButton button[kind="primary"]:hover {
    background: #d4ff33 !important;
    transform: translateY(-1px);
    box-shadow: 0 4px 20px rgba(200, 255, 0, 0.3) !important;
}

/* Metric cards */
[data-testid="metric-container"] {
    background: #0f0f18;
    border: 1px solid #1e1e2e;
    border-radius: 4px;
    padding: 1rem;
    transition: border-color 0.2s;
}

[data-testid="metric-container"]:hover {
    border-color: #2a2a4e;
}

[data-testid="stMetricLabel"] {
    font-size: 0.7rem !important;
    letter-spacing: 0.12em !important;
    color: #606080 !important;
    text-transform: uppercase !important;
}

[data-testid="stMetricValue"] {
    font-family: 'DM Serif Display', serif !important;
    font-size: 1.6rem !important;
    color: #e8e4dc !important;
}

/* Title */
h1 {
    font-family: 'DM Serif Display', serif !important;
    font-size: 2.4rem !important;
    color: #e8e4dc !important;
    letter-spacing: -0.02em !important;
    margin-bottom: 0.2rem !important;
}

h2, h3 {
    font-family: 'DM Serif Display', serif !important;
    color: #c8c4bc !important;
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    background: transparent;
    border-bottom: 1px solid #1e1e2e;
    gap: 0;
}

.stTabs [data-baseweb="tab"] {
    font-family: 'DM Mono', monospace;
    font-size: 0.75rem;
    letter-spacing: 0.08em;
    color: #606080;
    background: transparent;
    border: none;
    padding: 0.6rem 1.2rem;
}

.stTabs [aria-selected="true"] {
    color: #c8ff00 !important;
    border-bottom: 2px solid #c8ff00 !important;
    background: transparent !important;
}

/* Input */
.stTextInput input {
    background: #0f0f18 !important;
    border: 1px solid #2a2a3e !important;
    border-radius: 4px !important;
    color: #e8e4dc !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 0.85rem !important;
}

.stTextInput input:focus {
    border-color: #c8ff00 !important;
    box-shadow: 0 0 0 1px rgba(200,255,0,0.3) !important;
}

/* Selectbox */
.stSelectbox > div > div {
    background: #0f0f18 !important;
    border: 1px solid #2a2a3e !important;
    color: #e8e4dc !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 0.82rem !important;
}

/* Dataframe */
[data-testid="stDataFrame"] {
    border: 1px solid #1e1e2e;
    border-radius: 4px;
}

/* Divider */
hr {
    border-color: #1e1e2e !important;
}

/* Status / spinner */
.stStatus {
    background: #0f0f18 !important;
    border: 1px solid #1e1e2e !important;
}

/* Accent tag */
.tag {
    display: inline-block;
    background: rgba(200,255,0,0.08);
    border: 1px solid rgba(200,255,0,0.25);
    color: #c8ff00;
    font-size: 0.68rem;
    letter-spacing: 0.1em;
    padding: 2px 8px;
    border-radius: 2px;
    text-transform: uppercase;
}

/* Model monitor card */
.monitor-card {
    background: #0f0f18;
    border: 1px solid #1e1e2e;
    border-radius: 4px;
    padding: 1.2rem;
    margin-bottom: 0.8rem;
}

.monitor-label {
    font-size: 0.68rem;
    letter-spacing: 0.12em;
    color: #606080;
    text-transform: uppercase;
    margin-bottom: 0.3rem;
}

.monitor-value {
    font-family: 'DM Serif Display', serif;
    font-size: 1.8rem;
    color: #e8e4dc;
}

.status-ok    { color: #c8ff00; }
.status-warn  { color: #ffb800; }
.status-error { color: #ff4466; }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# API SERVICE
# ─────────────────────────────────────────────
class APIService:

    @staticmethod
    def _get(endpoint: str):
        try:
            r = requests.get(f"{BASE_URL}{endpoint}", timeout=10)
            r.raise_for_status()
            return r.json()
        except requests.exceptions.ConnectionError:
            st.error("⚠️ Cannot reach backend service. Is it running?")
            return None
        except requests.exceptions.Timeout:
            st.error("⚠️ Backend request timed out.")
            return None
        except requests.exceptions.HTTPError as e:
            st.error(f"⚠️ API error {e.response.status_code}: {e.response.text}")
            return None
        except Exception as e:
            st.error(f"⚠️ Unexpected error: {str(e)}")
            return None

    @staticmethod
    def _post(endpoint: str, payload: dict):
        try:
            r = requests.post(f"{BASE_URL}{endpoint}", json=payload, timeout=10)
            r.raise_for_status()
            return r.json()
        except requests.exceptions.ConnectionError:
            st.error("⚠️ Cannot reach backend service.")
            return None
        except requests.exceptions.HTTPError as e:
            st.error(f"⚠️ API error {e.response.status_code}: {e.response.text}")
            return None
        except Exception as e:
            st.error(f"⚠️ Unexpected error: {str(e)}")
            return None

    @staticmethod
    def get_influencers():
        return APIService._get("/influencers/") or []

    @staticmethod
    def get_influencer_videos(inf_id):
        return APIService._get(f"/influencers/{inf_id}/videos") or []

    @staticmethod
    def post_audit(url: str):
        return APIService._post("/audit/", {"url": url})

    @staticmethod
    def get_video_details(vid_id):
        return APIService._get(f"/videos/{vid_id}/details")

    @staticmethod
    def get_all_metrics():
        return APIService._get("/videos/metrics/all") or []

    @staticmethod
    def get_health():
        return APIService._get("/health")


# ─────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────
def transform_audit_data(raw: dict):
    kpi = {
        "Reach":           raw.get("reach", 0),
        "Impressions":     raw.get("impressions", 0),
        "Views":           raw.get("video_views", 0),
        "Likes":           raw.get("likes", 0),
        "Comments":        raw.get("comments_count", 0),
        "Shares":          raw.get("shares", 0),
        "Engagement Rate": raw.get("engagement_rate", 0.0),
        "CTR":             raw.get("ctr", 0.0),
        "Conv Rate":       raw.get("conversion_rate", 0.0),
        "Revenue":         raw.get("sales_revenue", 0.0),
        "CPA":             raw.get("cpa", 0.0),
        "ROI":             raw.get("roi", 0.0),
    }
    insights = raw.get("insights", {})
    df_c = pd.DataFrame(insights.get("comments", []))
    df_t = pd.DataFrame(insights.get("transcripts", []))
    return kpi, df_c, df_t


def clean_df(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df
    if "aspect" in df.columns:
        df["aspect"] = df["aspect"].astype(str).str.replace("/", " ").str.title().str.strip()
    if "sentiment" in df.columns:
        df["sentiment"] = df["sentiment"].astype(str).str.lower().str.strip()
    if "score" in df.columns:
        df["score"] = pd.to_numeric(df["score"], errors="coerce").fillna(0)
    return df


def sentiment_chart(df: pd.DataFrame) -> alt.Chart:
    return (
        alt.Chart(df)
        .mark_bar(cornerRadiusTopLeft=2, cornerRadiusTopRight=2)
        .encode(
            y=alt.Y("aspect:N", sort="-x", title=None,
                    axis=alt.Axis(labelColor="#a0a0c0", labelFontSize=11,
                                  labelFont="DM Mono")),
            x=alt.X("mean(score):Q", title="Avg Confidence",
                    scale=alt.Scale(domain=[0, 1]),
                    axis=alt.Axis(labelColor="#606080", gridColor="#1e1e2e",
                                  labelFont="DM Mono", labelFontSize=10)),
            color=alt.Color(
                "sentiment:N",
                scale=alt.Scale(
                    domain=["positive", "negative", "neutral"],
                    range=["#c8ff00", "#ff4466", "#404060"],
                ),
                legend=alt.Legend(
                    labelColor="#a0a0c0", titleColor="#606080",
                    labelFont="DM Mono", titleFont="DM Mono",
                ),
            ),
            yOffset="sentiment:N",
            tooltip=[
                alt.Tooltip("aspect:N", title="Aspect"),
                alt.Tooltip("sentiment:N", title="Sentiment"),
                alt.Tooltip("mean(score):Q", title="Avg Confidence", format=".2f"),
                alt.Tooltip("count():Q", title="Mentions"),
            ],
        )
        .properties(
            height=alt.Step(22),
            background="#0a0a0f",
        )
        .configure_view(strokeOpacity=0)
        .interactive()
    )


def render_absa_tab(df: pd.DataFrame, source: str):
    df = clean_df(df)
    if df.empty:
        st.info(f"No {source} data available.")
        return

    summary = (
        df.groupby("aspect")
        .agg(avg_conf=("score", "mean"), mentions=("aspect", "count"))
        .reset_index()
        .sort_values("mentions", ascending=False)
    )

    pos = df[df["sentiment"] == "positive"]
    neg = df[df["sentiment"] == "negative"]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Unique Aspects", len(summary))
    c2.metric("Top Aspect", summary.iloc[0]["aspect"] if not summary.empty else "—")
    c3.metric("Pos. Confidence",
              f"{pos['score'].mean():.1%}" if not pos.empty else "0%")
    c4.metric("Neg. Confidence",
              f"{neg['score'].mean():.1%}" if not neg.empty else "0%")

    st.divider()

    left, right = st.columns([1, 1.2])
    with left:
        st.altair_chart(sentiment_chart(df), use_container_width=True)
    with right:
        st.dataframe(
            df.sort_values("score", ascending=False),
            column_config={
                "score": st.column_config.ProgressColumn(
                    "Confidence", min_value=0, max_value=1, format="%.2f"
                ),
                "aspect":    "Aspect",
                "sentiment": "Sentiment",
            },
            hide_index=True,
            use_container_width=True,
        )


# ─────────────────────────────────────────────
# SESSION STATE
# ─────────────────────────────────────────────
for key, default in {
    "view":             "audit",
    "polling_active":   False,
    "selected_video_id": None,
}.items():
    if key not in st.session_state:
        st.session_state[key] = default


# ─────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='padding: 1rem 0 1.5rem 0;'>
        <div style='font-family: DM Serif Display, serif; font-size: 1.4rem;
                    color: #e8e4dc; letter-spacing: -0.02em;'>
            DermaMetrics
        </div>
        <div style='font-size: 0.68rem; color: #606080;
                    letter-spacing: 0.15em; text-transform: uppercase;
                    margin-top: 2px;'>
            AI Intelligence Hub
        </div>
    </div>
    """, unsafe_allow_html=True)

    nav_items = [
        ("audit",    "→ New Audit"),
        ("rankings", "→ Influencer Rankings"),
        ("monitor",  "→ Model Monitor"),
    ]

    for view_key, label in nav_items:
        btn_type = "primary" if st.session_state.view == view_key else "secondary"
        if st.button(label, use_container_width=True,
                     type=btn_type, key=f"nav_{view_key}"):
            st.session_state.view = view_key
            st.rerun()

    st.divider()

    influencers = APIService.get_influencers()
    if influencers:
        platform_icons = {"tiktok": "TT", "youtube": "YT", "instagram": "IG"}
        options = [
            f"{platform_icons.get(i.get('platform','').lower(),'  ')}  {i['influencer_name']}"
            for i in influencers if i.get("influencer_name")
        ]
        selected = st.selectbox(
            "INFLUENCERS",
            options=[""] + options,
            format_func=lambda x: "Search..." if x == "" else x,
        )
        if selected:
            name = selected.split("  ", 1)[-1].strip()
            inf  = next((i for i in influencers
                         if i.get("influencer_name") == name), None)
            if inf:
                videos = APIService.get_influencer_videos(inf["id"])
                with st.expander("VIDEO LIBRARY", expanded=True):
                    for v in videos:
                        title = v.get("video_name") or "Untitled"
                        if st.button(
                            f"▸  {title[:30]}{'…' if len(title)>30 else ''}",
                            key=f"v_{v['id']}",
                            use_container_width=True,
                        ):
                            st.session_state.selected_video_id = v["id"]
                            st.session_state.view = "details"
                            st.rerun()

    # Health indicator
    st.divider()
    health = APIService.get_health()
    if health:
        overall = health.get("status", "unknown")
        color   = "#c8ff00" if overall == "healthy" else "#ffb800" if overall == "degraded" else "#ff4466"
        st.markdown(
            f"<div style='font-size:0.68rem; letter-spacing:0.1em; "
            f"color:{color}; text-transform:uppercase;'>● {overall}</div>",
            unsafe_allow_html=True,
        )


# ─────────────────────────────────────────────
# VIEW 1 — AUDIT
# ─────────────────────────────────────────────
if st.session_state.view == "audit":
    st.markdown("<h1>AI Clinical Audit</h1>", unsafe_allow_html=True)
    st.markdown(
        "<p style='color:#606080; font-size:0.82rem; letter-spacing:0.05em;'>"
        "Paste a TikTok or YouTube URL to begin deep sentiment analysis.</p>",
        unsafe_allow_html=True,
    )

    st.markdown("<br>", unsafe_allow_html=True)
    url = st.text_input(
        "",
        placeholder="https://www.youtube.com/watch?v=...",
        label_visibility="collapsed",
    )

    col_btn, _ = st.columns([1, 3])
    with col_btn:
        start = st.button("Run Analysis", type="primary", use_container_width=True)

    if start and url:
        with st.spinner("Initializing pipeline..."):
            result = APIService.post_audit(url)
            if result:
                st.session_state.selected_video_id = result.get("video_id")
                st.session_state.polling_active = True

    if st.session_state.polling_active:
        st.markdown("<br>", unsafe_allow_html=True)
        steps = [
            "Fetching video metadata",
            "Downloading & transcribing audio",
            "Running ABSA on comments",
            "Running ABSA on transcript",
            "Generating synthetic KPIs",
            "Persisting results",
        ]

        with st.status("Pipeline running...", expanded=True) as status:
            for step in steps:
                st.write(f"◦ {step}")

            start_time = time.time()
            timed_out  = True

            while time.time() - start_time < POLL_TIMEOUT:
                details = APIService.get_video_details(
                    st.session_state.selected_video_id
                )
                if details:
                    insights = details.get("insights", {})
                    comments_done    = len(insights.get("comments", [])) > 0
                    transcripts_done = len(insights.get("transcripts", [])) > 0

                    if comments_done and transcripts_done:
                        timed_out = False
                        status.update(label="✓ Analysis complete", state="complete")
                        st.toast("Redirecting to results...", icon="📊")
                        time.sleep(1.5)
                        st.session_state.polling_active = False
                        st.session_state.view = "details"
                        st.rerun()
                        break

                time.sleep(3)

            if timed_out:
                status.update(label="Analysis timed out", state="error")
                st.error(
                    "The analysis took too long. "
                    "Check Celery worker logs and try again."
                )
                st.session_state.polling_active = False


# ─────────────────────────────────────────────
# VIEW 2 — DETAILS
# ─────────────────────────────────────────────
elif st.session_state.view == "details":
    raw = APIService.get_video_details(st.session_state.selected_video_id)

    if not raw:
        st.error("Could not load video details.")
        st.stop()

    kpi, df_c, df_t = transform_audit_data(raw)

    st.markdown("<h1>Performance Audit</h1>", unsafe_allow_html=True)

    # — KPI Row 1
    st.markdown(
        "<div style='font-size:0.68rem; letter-spacing:0.15em; "
        "color:#606080; text-transform:uppercase; margin-bottom:0.8rem;'>"
        "Reach & Engagement</div>",
        unsafe_allow_html=True,
    )
    r1 = st.columns(6)
    r1[0].metric("Reach",       f"{int(kpi['Reach']):,}")
    r1[1].metric("Impressions", f"{int(kpi['Impressions']):,}")
    r1[2].metric("Views",       f"{int(kpi['Views']):,}")
    r1[3].metric("Likes",       f"{int(kpi['Likes']):,}")
    r1[4].metric("Comments",    f"{int(kpi['Comments']):,}")
    r1[5].metric("Shares",      f"{int(kpi['Shares']):,}")

    st.markdown("<br>", unsafe_allow_html=True)

    # — KPI Row 2
    st.markdown(
        "<div style='font-size:0.68rem; letter-spacing:0.15em; "
        "color:#606080; text-transform:uppercase; margin-bottom:0.8rem;'>"
        "Financial & Conversion</div>",
        unsafe_allow_html=True,
    )
    r2 = st.columns(6)
    r2[0].metric("Eng. Rate",  f"{kpi['Engagement Rate']}%")
    r2[1].metric("CTR",        f"{kpi['CTR']}%")
    r2[2].metric("Conv. Rate", f"{kpi['Conv Rate']}%")
    r2[3].metric("Revenue",    f"${kpi['Revenue']:,.2f}")
    r2[4].metric("CPA",        f"${kpi['CPA']:.2f}")
    r2[5].metric("ROI",        f"{kpi['ROI']}%")

    st.divider()

    # — ABSA Insights
    st.markdown("<h2>Sentiment Intelligence</h2>", unsafe_allow_html=True)

    tab_c, tab_t = st.tabs(["COMMENTS", "TRANSCRIPT"])
    with tab_c:
        render_absa_tab(df_c, "comment")
    with tab_t:
        render_absa_tab(df_t, "transcript")


# ─────────────────────────────────────────────
# VIEW 3 — RANKINGS
# ─────────────────────────────────────────────
elif st.session_state.view == "rankings":
    st.markdown("<h1>Influencer Rankings</h1>", unsafe_allow_html=True)

    with st.spinner("Loading rankings..."):
        all_metrics = APIService.get_all_metrics()

    if not all_metrics:
        st.info("No data yet. Run some audits first.")
        st.stop()

    df = pd.DataFrame(all_metrics)
    df["revenue"]         = df["conversions"] * df["unit_price"]
    df["campaign_spend"]  = df["campaign_spend"].astype(float)
    df["roi"]             = (
        (df["revenue"] - df["campaign_spend"])
        / df["campaign_spend"].replace(0, 1) * 100
    ).round(2)
    df["engagement_rate"] = (
        (df["likes"] + df["comments_count"] + df["shares"])
        / df["video_views"].replace(0, 1) * 100
    ).round(2)

    ranked = (
        df.groupby("username")
        .agg(
            videos=("video_id", "count"),
            avg_views=("video_views", "mean"),
            avg_reach=("reach", "mean"),
            avg_er=("engagement_rate", "mean"),
            avg_revenue=("revenue", "mean"),
            avg_roi=("roi", "mean"),
            total_revenue=("revenue", "sum"),
        )
        .reset_index()
        .sort_values("total_revenue", ascending=False)
    )

    # — Top 3 podium
    if len(ranked) >= 3:
        st.markdown("<br>", unsafe_allow_html=True)
        podium = st.columns(3)
        medals = ["🥇", "🥈", "🥉"]
        for i, col in enumerate(podium):
            row = ranked.iloc[i]
            with col:
                st.markdown(
                    f"""
                    <div class='monitor-card' style='text-align:center;'>
                        <div style='font-size:1.6rem;'>{medals[i]}</div>
                        <div style='font-family: DM Serif Display, serif;
                                    font-size:1rem; color:#e8e4dc;
                                    margin: 0.4rem 0;'>{row['username']}</div>
                        <div style='font-size:0.68rem; color:#c8ff00;
                                    letter-spacing:0.1em;'>
                            ${row['total_revenue']:,.0f} revenue
                        </div>
                        <div style='font-size:0.65rem; color:#606080;
                                    margin-top:0.3rem;'>
                            {int(row['videos'])} videos · {row['avg_roi']:.0f}% avg ROI
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    st.markdown("<br>", unsafe_allow_html=True)

    # — Table
    st.markdown(
        "<div style='font-size:0.68rem; letter-spacing:0.15em; "
        "color:#606080; text-transform:uppercase; margin-bottom:0.8rem;'>"
        "Full Rankings</div>",
        unsafe_allow_html=True,
    )

    display = ranked.copy()
    display["avg_views"]   = display["avg_views"].apply(lambda x: f"{int(x):,}")
    display["avg_reach"]   = display["avg_reach"].apply(lambda x: f"{int(x):,}")
    display["avg_revenue"] = display["avg_revenue"].apply(lambda x: f"${x:,.2f}")
    display["total_revenue"] = display["total_revenue"].apply(lambda x: f"${x:,.2f}")
    display["avg_roi"]     = display["avg_roi"].apply(lambda x: f"{x:.1f}%")
    display["avg_er"]      = display["avg_er"].apply(lambda x: f"{x:.2f}%")

    st.dataframe(
        display.rename(columns={
            "username":      "Influencer",
            "videos":        "Videos",
            "avg_views":     "Avg Views",
            "avg_reach":     "Avg Reach",
            "avg_er":        "Avg ER",
            "avg_revenue":   "Avg Revenue",
            "total_revenue": "Total Revenue",
            "avg_roi":       "Avg ROI",
        }),
        hide_index=True,
        use_container_width=True,
    )

    st.divider()

    # — Comparison chart
    st.markdown("<h2>Compare</h2>", unsafe_allow_html=True)

    metric_map = {
        "Total Revenue":       "total_revenue",
        "Avg ROI (%)":         "avg_roi",
        "Avg Engagement Rate": "avg_er",
        "Avg Views":           "avg_views",
        "Avg Reach":           "avg_reach",
    }

    selected_label  = st.selectbox("Metric", list(metric_map.keys()))
    selected_metric = metric_map[selected_label]

    chart = (
        alt.Chart(ranked[["username", selected_metric]].copy())
        .mark_bar(cornerRadiusTopLeft=2, cornerRadiusTopRight=2)
        .encode(
            x=alt.X("username:N", sort="-y", title=None,
                    axis=alt.Axis(labelColor="#a0a0c0",
                                  labelFont="DM Mono", labelFontSize=11)),
            y=alt.Y(f"{selected_metric}:Q", title=selected_label,
                    axis=alt.Axis(labelColor="#606080", gridColor="#1e1e2e",
                                  labelFont="DM Mono", labelFontSize=10)),
            color=alt.Color("username:N", legend=None,
                            scale=alt.Scale(scheme="viridis")),
            tooltip=[
                alt.Tooltip("username:N", title="Influencer"),
                alt.Tooltip(f"{selected_metric}:Q",
                            title=selected_label, format=",.2f"),
            ],
        )
        .properties(height=380, background="#0a0a0f")
        .configure_view(strokeOpacity=0)
        .interactive()
    )
    st.altair_chart(chart, use_container_width=True)


# ─────────────────────────────────────────────
# VIEW 4 — MODEL MONITOR
# ─────────────────────────────────────────────
elif st.session_state.view == "monitor":
    st.markdown("<h1>Model Monitor</h1>", unsafe_allow_html=True)
    st.markdown(
        "<p style='color:#606080; font-size:0.82rem;'>"
        "Live health of backend services and ML model.</p>",
        unsafe_allow_html=True,
    )

    health = APIService.get_health()

    if not health:
        st.error("Cannot reach backend health endpoint.")
        st.stop()

    # — Service status cards
    st.markdown(
        "<div style='font-size:0.68rem; letter-spacing:0.15em; "
        "color:#606080; text-transform:uppercase; margin-bottom:0.8rem;'>"
        "Service Status</div>",
        unsafe_allow_html=True,
    )

    services = {
        "Database":  health.get("database",  "unknown"),
        "Redis":     health.get("redis",     "unknown"),
        "ML Model":  health.get("ml_model",  "unknown"),
        "App":       health.get("app",       "unknown"),
    }

    cols = st.columns(4)
    for col, (name, status) in zip(cols, services.items()):
        color = (
            "#c8ff00" if status == "ok"
            else "#ffb800" if "not" in str(status)
            else "#ff4466"
        )
        icon = "●" if status == "ok" else "◐" if "not" in str(status) else "○"
        col.markdown(
            f"""
            <div class='monitor-card'>
                <div class='monitor-label'>{name}</div>
                <div style='font-size:1.4rem; color:{color};
                            font-family: DM Serif Display, serif;'>
                    {icon} {status.upper() if status == "ok" else status.title()}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.divider()

    # — Overall health banner
    overall = health.get("status", "unknown")
    banner_color = (
        "rgba(200,255,0,0.08)"   if overall == "healthy"
        else "rgba(255,184,0,0.08)" if overall == "degraded"
        else "rgba(255,68,102,0.08)"
    )
    border_color = (
        "rgba(200,255,0,0.3)"   if overall == "healthy"
        else "rgba(255,184,0,0.3)" if overall == "degraded"
        else "rgba(255,68,102,0.3)"
    )
    text_color = (
        "#c8ff00"  if overall == "healthy"
        else "#ffb800" if overall == "degraded"
        else "#ff4466"
    )

    st.markdown(
        f"""
        <div style='background:{banner_color}; border:1px solid {border_color};
                    border-radius:4px; padding:1.2rem 1.5rem; margin: 1rem 0;'>
            <span style='font-size:0.68rem; letter-spacing:0.15em;
                         color:#606080; text-transform:uppercase;'>
                Overall System Status
            </span>
            <div style='font-family: DM Serif Display, serif;
                        font-size:1.8rem; color:{text_color}; margin-top:0.3rem;'>
                {overall.upper()}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.divider()

    # — Model info
    st.markdown("<h2>ABSA Model</h2>", unsafe_allow_html=True)

    m1, m2, m3 = st.columns(3)
    m1.metric("Model Type",    "SetFit ABSA")
    m2.metric("Framework",     "HuggingFace")
    m3.metric("Serving Layer", "FastAPI + Async")

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown(
        """
        <div class='monitor-card'>
            <div class='monitor-label'>Monitoring Notes</div>
            <div style='font-size:0.8rem; color:#808090; line-height:1.8;'>
                ◦ Confidence score drift → tracked via Evidently AI<br>
                ◦ Model versions → registered in MLflow Model Registry<br>
                ◦ Retraining trigger → when avg confidence drops below 0.65<br>
                ◦ Data drift detection → weekly Evidently report
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.button("↻  Refresh Status", type="primary"):
        st.rerun()