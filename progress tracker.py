import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, date, timedelta
import os
import json

# ========================= PAGE CONFIG =========================
st.set_page_config(
    page_title="Level Up Tracker",
    page_icon="sword",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ========================= CUSTOM CSS =========================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Exo+2:wght@400;600;700;900&display=swap');

html, body, [class*="css"] {
    font-family: 'Exo 2', sans-serif;
}

.stApp {
    background-color: #0a0a0f;
    color: #e2e8f0;
}

section[data-testid="stSidebar"] {
    background-color: #0f172a;
    border-right: 1px solid #1e293b;
}

.level-card {
    background: linear-gradient(135deg, #0f172a, #1e1035);
    border: 1px solid #312e81;
    border-radius: 16px;
    padding: 24px;
    margin-bottom: 20px;
}

.xp-popup {
    background: linear-gradient(135deg, #1a1a2e, #16213e);
    border: 2px solid #fbbf24;
    border-radius: 16px;
    padding: 20px 30px;
    text-align: center;
    color: #fbbf24;
    font-size: 28px;
    font-weight: 900;
    margin: 10px 0;
    box-shadow: 0 0 40px #fbbf2444;
}

.quest-card {
    background: #0f172a;
    border: 1px solid #1e293b;
    border-radius: 12px;
    padding: 14px 18px;
    margin-bottom: 8px;
    transition: border-color 0.2s;
}

.quest-card:hover {
    border-color: #fbbf2466;
}

.achievement-unlocked {
    background: linear-gradient(135deg, #1c1208, #111827);
    border: 1px solid #fbbf2444;
    border-radius: 12px;
    padding: 14px;
    margin-bottom: 8px;
}

.achievement-locked {
    background: #111827;
    border: 1px solid #1e293b;
    border-radius: 12px;
    padding: 14px;
    margin-bottom: 8px;
    opacity: 0.5;
}

.stat-box {
    background: #0f172a;
    border: 1px solid #1e293b;
    border-radius: 12px;
    padding: 16px;
    text-align: center;
}

.stButton > button {
    background: linear-gradient(135deg, #1e293b, #0f172a) !important;
    border: 1px solid #334155 !important;
    color: #e2e8f0 !important;
    font-family: 'Exo 2', sans-serif !important;
    font-weight: 600 !important;
    border-radius: 10px !important;
    transition: all 0.2s !important;
}

.stButton > button:hover {
    border-color: #fbbf2466 !important;
    color: #fbbf24 !important;
}

div[data-testid="metric-container"] {
    background: #0f172a;
    border: 1px solid #1e293b;
    border-radius: 12px;
    padding: 12px 16px;
}

div[data-testid="metric-container"] label {
    color: #64748b !important;
    font-size: 11px !important;
    letter-spacing: 1px !important;
    text-transform: uppercase !important;
}

div[data-testid="metric-container"] div[data-testid="stMetricValue"] {
    color: #fbbf24 !important;
    font-size: 26px !important;
    font-weight: 900 !important;
}

.stProgress > div > div {
    background: linear-gradient(90deg, #fbbf24, #f59e0b) !important;
}

.stProgress > div {
    background-color: #1e293b !important;
    border-radius: 8px !important;
    height: 12px !important;
}

.stSelectbox > div > div {
    background-color: #0f172a !important;
    border: 1px solid #334155 !important;
    color: #e2e8f0 !important;
    border-radius: 10px !important;
}

.stDataFrame {
    background-color: #0f172a !important;
}

h1, h2, h3 {
    color: #e2e8f0 !important;
}

.block-container {
    padding-top: 1rem !important;
}
</style>
""", unsafe_allow_html=True)

# ========================= CONFIG =========================
CSV_FILE = "progress_tracker.csv"

TASKS = {
    "RBI Study":           {"xp": 70,  "icon": "📚", "color": "#f59e0b"},
    "Workout":             {"xp": 15,  "icon": "💪", "color": "#22c55e"},
    "PPI Docking Project": {"xp": 20,  "icon": "🧬", "color": "#a78bfa"},
    "Freelance Work":      {"xp": 20,  "icon": "💼", "color": "#38bdf8"},
    "Job Applications":    {"xp": 10,  "icon": "📨", "color": "#fb7185"},
    "LinkedIn/GitHub Post":{"xp": 10,  "icon": "🌐", "color": "#34d399"},
    "Mock Test":           {"xp": 30,  "icon": "📝", "color": "#fbbf24"},
    "Revision":            {"xp": 15,  "icon": "🔁", "color": "#c084fc"},
}

LEVELS = [
    (1,  0,    "Initiate",    "#6b7280"),
    (2,  100,  "Apprentice",  "#22c55e"),
    (3,  250,  "Scholar",     "#38bdf8"),
    (4,  450,  "Analyst",     "#818cf8"),
    (5,  700,  "Specialist",  "#a78bfa"),
    (6,  1000, "Expert",      "#f59e0b"),
    (7,  1400, "Veteran",     "#fb923c"),
    (8,  1900, "Elite",       "#f43f5e"),
    (9,  2500, "Master",      "#e11d48"),
    (10, 3200, "Grandmaster", "#fbbf24"),
]

ACHIEVEMENTS = [
    {"id": "first",     "name": "First Quest",        "desc": "Complete your first task",    "icon": "⚡", "xp_req": 1,    "task_req": None},
    {"id": "century",   "name": "Century Mark",        "desc": "Reach 100 XP",                "icon": "💯", "xp_req": 100,  "task_req": None},
    {"id": "beast",     "name": "Productivity Beast",  "desc": "Reach 700 XP",                "icon": "🚀", "xp_req": 700,  "task_req": None},
    {"id": "deep",      "name": "Deep Work Master",    "desc": "Reach 1500 XP",               "icon": "🧠", "xp_req": 1500, "task_req": None},
    {"id": "elite",     "name": "Elite Performer",     "desc": "Reach 3000 XP",               "icon": "👑", "xp_req": 3000, "task_req": None},
    {"id": "grinder",   "name": "RBI Grinder",         "desc": "Complete RBI Study 10x",      "icon": "📚", "xp_req": None, "task_req": ("RBI Study", 10)},
    {"id": "lifter",    "name": "Iron Will",           "desc": "Workout 7 times",             "icon": "💪", "xp_req": None, "task_req": ("Workout", 7)},
    {"id": "scientist", "name": "Protein Punk",        "desc": "PPI Docking 5 times",         "icon": "🧬", "xp_req": None, "task_req": ("PPI Docking Project", 5)},
]

# ========================= HELPERS =========================
def get_level_info(total_xp):
    cur = LEVELS[0]
    for lvl in LEVELS:
        if total_xp >= lvl[1]:
            cur = lvl
    idx = LEVELS.index(cur)
    nxt = LEVELS[min(idx + 1, len(LEVELS) - 1)]
    if cur[0] == 10:
        return cur, nxt, 1.0
    rng = nxt[1] - cur[1] or 1
    prog = (total_xp - cur[1]) / rng
    return cur, nxt, min(max(prog, 0), 1)

def get_streak(df):
    if df.empty:
        return 0
    days = sorted(df["Date"].dt.date.unique())
    if not days:
        return 0
    streak = 1
    for i in range(len(days) - 1, 0, -1):
        if (days[i] - days[i - 1]).days == 1:
            streak += 1
        else:
            break
    return streak

def get_task_counts(df):
    if df.empty:
        return {}
    return df.groupby("Task").size().to_dict()

def check_achievements(total_xp, task_counts):
    unlocked = []
    for a in ACHIEVEMENTS:
        if a["xp_req"] is not None:
            if total_xp >= a["xp_req"]:
                unlocked.append(a["id"])
        elif a["task_req"]:
            task, count = a["task_req"]
            if task_counts.get(task, 0) >= count:
                unlocked.append(a["id"])
    return unlocked

# ========================= LOAD DATA =========================
@st.cache_data(ttl=1)
def load_data():
    if not os.path.exists(CSV_FILE):
        df = pd.DataFrame(columns=["Date", "Task", "XP"])
        df.to_csv(CSV_FILE, index=False)
        return df
    df = pd.read_csv(CSV_FILE)
    if not df.empty:
        df["Date"] = pd.to_datetime(df["Date"], format="mixed", dayfirst=False)
    return df

def save_entry(task_name, xp):
    entry = pd.DataFrame([{
        "Date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Task": task_name,
        "XP": xp
    }])
    if os.path.exists(CSV_FILE):
        entry.to_csv(CSV_FILE, mode="a", header=False, index=False)
    else:
        entry.to_csv(CSV_FILE, index=False)
    st.cache_data.clear()

# ========================= SIDEBAR =========================
st.sidebar.markdown("""
<div style='text-align:center; padding: 10px 0 20px;'>
    <div style='font-size:40px'>⚔️</div>
    <div style='font-size:22px; font-weight:900; color:#fbbf24; letter-spacing:2px;'>LEVEL UP</div>
    <div style='font-size:11px; color:#475569; letter-spacing:3px; text-transform:uppercase;'>Productivity RPG</div>
</div>
""", unsafe_allow_html=True)

df = load_data()
total_xp = int(df["XP"].sum()) if not df.empty else 0
cur_lvl, nxt_lvl, progress = get_level_info(total_xp)
streak = get_streak(df)
task_counts = get_task_counts(df)
unlocked_ids = check_achievements(total_xp, task_counts)

today = date.today()
today_df = df[df["Date"].dt.date == today] if not df.empty else pd.DataFrame()
today_xp = int(today_df["XP"].sum()) if not today_df.empty else 0

st.sidebar.markdown(f"""
<div style='background:#0a0a0f; border:1px solid #312e81; border-radius:14px; padding:16px; margin-bottom:14px;'>
    <div style='font-size:11px; color:#64748b; letter-spacing:2px; text-transform:uppercase;'>Current Level</div>
    <div style='font-size:42px; font-weight:900; color:{cur_lvl[3]}; line-height:1.1;'>{cur_lvl[0]}</div>
    <div style='font-size:16px; color:#cbd5e1; font-weight:600;'>{cur_lvl[2]}</div>
</div>
""", unsafe_allow_html=True)

st.sidebar.metric("Total XP", f"{total_xp:,}")
st.sidebar.metric("Today's XP", f"+{today_xp}")
st.sidebar.metric("Current Streak", f"🔥 {streak} Days")

st.sidebar.markdown("**XP Progress**")
st.sidebar.progress(progress)
if cur_lvl[0] < 10:
    xp_needed = nxt_lvl[1] - total_xp
    st.sidebar.caption(f"{xp_needed:,} XP to Level {nxt_lvl[0]} — {nxt_lvl[2]}")
else:
    st.sidebar.caption("👑 MAX LEVEL ACHIEVED")

st.sidebar.divider()
st.sidebar.markdown(f"**Quests completed:** {len(df)}")
st.sidebar.markdown(f"**Achievements:** {len(unlocked_ids)} / {len(ACHIEVEMENTS)}")

# ========================= MAIN =========================
st.markdown("""
<h1 style='font-size:30px; font-weight:900; color:#fbbf24; margin-bottom:4px;'>
    🎮 Life Progress Tracker
</h1>
<p style='color:#475569; font-size:13px; margin-bottom:20px;'>
    Turn your grind into a game. Track RBI prep, fitness, freelancing & projects.
</p>
""", unsafe_allow_html=True)

tab1, tab2, tab3, tab4 = st.tabs(["⚔️ Daily Quests", "📊 Stats", "🏅 Achievements", "📜 History"])

# ========================= TAB 1: QUESTS =========================
with tab1:
    st.markdown(f"<p style='color:#64748b; font-size:13px;'>{len(today_df)} quests completed today · Select one to earn XP</p>", unsafe_allow_html=True)

    cols = st.columns(2)
    for i, (task_name, task_info) in enumerate(TASKS.items()):
        today_count = len(today_df[today_df["Task"] == task_name]) if not today_df.empty else 0
        all_count = task_counts.get(task_name, 0)
        col = cols[i % 2]
        with col:
            st.markdown(f"""
            <div class='quest-card'>
                <span style='font-size:24px'>{task_info['icon']}</span>
                <span style='font-weight:700; font-size:15px; margin-left:8px;'>{task_name}</span>
                <span style='float:right; font-size:20px; font-weight:900; color:{task_info['color']};'>+{task_info['xp']} XP</span>
                <br><small style='color:#475569;'>All time: {all_count}x &nbsp;·&nbsp; Today: {today_count}x</small>
            </div>
            """, unsafe_allow_html=True)
            if st.button(f"Complete Quest", key=f"btn_{task_name}"):
                prev_level = get_level_info(total_xp)[0][0]
                save_entry(task_name, task_info["xp"])
                new_total = total_xp + task_info["xp"]
                new_level = get_level_info(new_total)[0][0]

                st.balloons()

                if new_level > prev_level:
                    new_lvl_info = get_level_info(new_total)[0]
                    st.markdown(f"""
                    <div style='background:linear-gradient(135deg,#1a1a2e,#16213e); border:2px solid #fbbf24;
                    border-radius:16px; padding:24px; text-align:center; box-shadow:0 0 60px #fbbf2444; margin:10px 0;'>
                        <div style='font-size:48px;'>🏆</div>
                        <div style='font-size:13px; color:#fbbf24; letter-spacing:4px; text-transform:uppercase;'>Level Up!</div>
                        <div style='font-size:44px; font-weight:900; color:#fff;'>Level {new_lvl_info[0]}</div>
                        <div style='font-size:20px; color:#a78bfa;'>{new_lvl_info[2]}</div>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown(f"""
                    <div class='xp-popup'>🎉 {task_name} completed! &nbsp; +{task_info['xp']} XP</div>
                    """, unsafe_allow_html=True)

                st.rerun()

    st.divider()
    if st.button("⚠️ Reset All Progress", type="secondary"):
        confirm = st.checkbox("I understand this cannot be undone")
        if confirm:
            if os.path.exists(CSV_FILE):
                os.remove(CSV_FILE)
            st.cache_data.clear()
            st.success("Progress reset.")
            st.rerun()

# ========================= TAB 2: STATS =========================
with tab2:
    if df.empty:
        st.info("No data yet. Complete quests to see stats!")
    else:
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Total XP", f"{total_xp:,}")
        c2.metric("Quests Done", len(df))
        c3.metric("Active Days", df["Date"].dt.date.nunique())
        c4.metric("Best Streak", f"{streak} days")

        st.markdown("### 📅 Daily XP — Last 14 Days")
        last14 = []
        for i in range(13, -1, -1):
            d = today - timedelta(days=i)
            day_xp = int(df[df["Date"].dt.date == d]["XP"].sum())
            last14.append({"Day": d.strftime("%b %d"), "XP": day_xp, "date": d})

        daily_df = pd.DataFrame(last14)
        colors = ["#fbbf24" if r["date"] == today else "#f59e0b" for _, r in daily_df.iterrows()]

        fig_daily = go.Figure(go.Bar(
            x=daily_df["Day"],
            y=daily_df["XP"],
            marker_color=colors,
            text=daily_df["XP"].apply(lambda x: str(x) if x > 0 else ""),
            textposition="outside",
            textfont=dict(color="#fbbf24", size=11),
        ))
        fig_daily.update_layout(
            paper_bgcolor="#0f172a", plot_bgcolor="#0f172a",
            font=dict(color="#e2e8f0", family="Exo 2"),
            xaxis=dict(gridcolor="#1e293b", tickfont=dict(color="#64748b")),
            yaxis=dict(gridcolor="#1e293b", tickfont=dict(color="#64748b")),
            margin=dict(l=20, r=20, t=20, b=20), height=260,
            showlegend=False,
        )
        st.plotly_chart(fig_daily, use_container_width=True)

        col_a, col_b = st.columns(2)

        with col_a:
            st.markdown("### 🎯 XP by Task")
            task_xp = df.groupby("Task")["XP"].sum().reset_index().sort_values("XP", ascending=True)
            task_colors = [TASKS[t]["color"] for t in task_xp["Task"] if t in TASKS]
            fig_task = go.Figure(go.Bar(
                x=task_xp["XP"], y=task_xp["Task"],
                orientation="h",
                marker_color=task_colors,
                text=task_xp["XP"],
                textposition="outside",
                textfont=dict(color="#e2e8f0", size=11),
            ))
            fig_task.update_layout(
                paper_bgcolor="#0f172a", plot_bgcolor="#0f172a",
                font=dict(color="#e2e8f0", family="Exo 2"),
                xaxis=dict(gridcolor="#1e293b", tickfont=dict(color="#64748b")),
                yaxis=dict(gridcolor="#1e293b", tickfont=dict(color="#a78bfa")),
                margin=dict(l=10, r=30, t=10, b=10), height=280,
                showlegend=False,
            )
            st.plotly_chart(fig_task, use_container_width=True)

        with col_b:
            st.markdown("### 🥧 Task Distribution")
            pie_df = df.groupby("Task")["XP"].sum().reset_index()
            pie_colors = [TASKS[t]["color"] for t in pie_df["Task"] if t in TASKS]
            fig_pie = go.Figure(go.Pie(
                labels=pie_df["Task"],
                values=pie_df["XP"],
                marker=dict(colors=pie_colors, line=dict(color="#0a0a0f", width=2)),
                textfont=dict(color="#e2e8f0", size=11),
                hole=0.4,
            ))
            fig_pie.update_layout(
                paper_bgcolor="#0f172a",
                font=dict(color="#e2e8f0", family="Exo 2"),
                legend=dict(font=dict(color="#94a3b8", size=10)),
                margin=dict(l=10, r=10, t=10, b=10), height=280,
            )
            st.plotly_chart(fig_pie, use_container_width=True)

        st.markdown("### 📈 Cumulative XP Over Time")
        cum_df = df.sort_values("Date").copy()
        cum_df["Cumulative XP"] = cum_df["XP"].cumsum()
        fig_cum = go.Figure(go.Scatter(
            x=cum_df["Date"], y=cum_df["Cumulative XP"],
            mode="lines", fill="tozeroy",
            line=dict(color="#fbbf24", width=2),
            fillcolor="#fbbf2418",
        ))
        fig_cum.update_layout(
            paper_bgcolor="#0f172a", plot_bgcolor="#0f172a",
            font=dict(color="#e2e8f0", family="Exo 2"),
            xaxis=dict(gridcolor="#1e293b", tickfont=dict(color="#64748b")),
            yaxis=dict(gridcolor="#1e293b", tickfont=dict(color="#64748b")),
            margin=dict(l=20, r=20, t=20, b=20), height=220,
            showlegend=False,
        )
        st.plotly_chart(fig_cum, use_container_width=True)

# ========================= TAB 3: ACHIEVEMENTS =========================
with tab3:
    st.markdown(f"<p style='color:#64748b; font-size:13px;'>{len(unlocked_ids)} of {len(ACHIEVEMENTS)} achievements unlocked</p>", unsafe_allow_html=True)

    for a in ACHIEVEMENTS:
        unlocked = a["id"] in unlocked_ids
        css_class = "achievement-unlocked" if unlocked else "achievement-locked"

        if a["xp_req"] is not None:
            prog_val = min(total_xp / a["xp_req"], 1.0) if a["xp_req"] else 1.0
            prog_text = f"{min(total_xp, a['xp_req']):,} / {a['xp_req']:,} XP"
        elif a["task_req"]:
            task, count = a["task_req"]
            cur_count = task_counts.get(task, 0)
            prog_val = min(cur_count / count, 1.0)
            prog_text = f"{min(cur_count, count)} / {count} times"
        else:
            prog_val, prog_text = 1.0, ""

        badge = "✅ Unlocked" if unlocked else f"{int(prog_val*100)}%"
        badge_color = "#fbbf24" if unlocked else "#475569"

        st.markdown(f"""
        <div class='{css_class}'>
            <span style='font-size:28px;'>{a['icon']}</span>
            <span style='font-size:15px; font-weight:700; margin-left:10px;'>{a['name']}</span>
            <span style='float:right; font-size:12px; color:{badge_color}; font-weight:700;'>{badge}</span>
            <br>
            <small style='color:#64748b; margin-left:40px;'>{a['desc']} &nbsp;·&nbsp; {prog_text}</small>
        </div>
        """, unsafe_allow_html=True)
        st.progress(prog_val)

# ========================= TAB 4: HISTORY =========================
with tab4:
    if df.empty:
        st.info("No history yet. Complete your first quest!")
    else:
        st.markdown(f"<p style='color:#64748b; font-size:13px;'>{len(df)} total quests completed</p>", unsafe_allow_html=True)

        display_df = df.copy().sort_values("Date", ascending=False).head(100)
        display_df["Date"] = display_df["Date"].dt.strftime("%Y-%m-%d %H:%M")

        task_icons = {t: v["icon"] for t, v in TASKS.items()}
        display_df["Icon"] = display_df["Task"].map(task_icons).fillna("⚡")
        display_df["Quest"] = display_df["Icon"] + " " + display_df["Task"]
        display_df = display_df[["Date", "Quest", "XP"]].reset_index(drop=True)

        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "XP": st.column_config.NumberColumn("XP Earned", format="+%d XP"),
                "Date": "Completed At",
                "Quest": "Quest",
            }
        )

        st.divider()
        csv_data = df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="Download Progress CSV",
            data=csv_data,
            file_name="level_up_progress.csv",
            mime="text/csv",
        )

# ========================= FOOTER =========================
st.divider()
st.caption("Built for disciplined chaos ⚡ | Level Up Tracker v2.0")

# ========================= HOW TO RUN =========================
"""
SAVE THIS FILE AS: level_up_tracker.py

INSTALL:
pip install streamlit pandas plotly

RUN:
streamlit run level_up_tracker.py
"""