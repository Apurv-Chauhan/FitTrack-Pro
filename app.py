import streamlit as st
from streamlit_option_menu import option_menu
from datetime import datetime, date
import random

# Import Custom Modules
from db_handler import FitnessAnalyticsDB
import visuals as vis

# --- SETUP & CONFIG ---
st.set_page_config(page_title="FitTrack Pro", page_icon="💪", layout="wide")

# Initialize DB & Styles
db = FitnessAnalyticsDB()
vis.load_custom_css()

# --- HELPER: TIME GREETING ---
def get_greeting():
    hour = datetime.now().hour
    if 5 <= hour < 12:
        return "Good Morning"
    elif 12 <= hour < 17:
        return "Good Afternoon"
    elif 17 <= hour < 21:
        return "Good Evening"
    else:
        return "Night Owl"

# --- HELPER: MOTIVATION ---
def get_motivation():
    quotes = [
        "Your only limit is you.",
        "Don't stop when you're tired. Stop when you're done.",
        "Discipline is doing what needs to be done, even if you don't want to.",
        "The body achieves what the mind believes."
    ]
    return random.choice(quotes)

# --- SIDEBAR NAVIGATION ---
with st.sidebar:
    vis.display_lottie(
        "https://assets5.lottiefiles.com/packages/lf20_V9t630.json",
        height=120
    )

    st.markdown("""
    <div style="text-align: center; margin-bottom: 20px;
                background: rgba(255,255,255,0.05);
                padding: 10px;
                border-radius: 10px;
                border: 1px solid rgba(255,65,108,0.2);">
        <h3 style="margin:0; font-family: 'Montserrat'; font-size: 1.2rem;">
            Apurv ⚡
        </h3>
        <span style="background: linear-gradient(45deg, #FF416C, #FF4B2B);
                     padding: 2px 8px;
                     border-radius: 5px;
                     font-size: 0.7rem;
                     font-weight: bold;">
            PRO MEMBER
        </span>
    </div>
    """, unsafe_allow_html=True)

    selected = option_menu(
        menu_title=None,
        options=["Dashboard", "Analytics", "Workouts"],
        icons=["grid-fill", "bar-chart-fill", "clipboard-data-fill"],
        default_index=0,
        styles={
            "container": {"padding": "0!important", "background-color": "transparent"},
            "icon": {"color": "#FF416C", "font-size": "18px"},
            "nav-link": {
                "font-size": "15px",
                "text-align": "left",
                "margin": "5px",
                "color": "rgba(255,255,255,0.8)"
            },
            "nav-link-selected": {
                "background-color": "rgba(255, 65, 108, 0.1)",
                "color": "#FF416C",
                "border-left": "3px solid #FF416C"
            },
        }
    )

    st.markdown("---")

    # BMI Calculator
    with st.expander("🧮 BMI Calculator"):
        weight = st.number_input("Weight (kg)", 30, 150, 70)
        height_cm = st.number_input("Height (cm)", 100, 250, 175)

        if st.button("Calculate BMI"):
            height_m = height_cm / 100
            bmi = weight / (height_m ** 2)

            if bmi < 18.5:
                status = "Underweight 🔵"
            elif 18.5 <= bmi < 24.9:
                status = "Healthy ✅"
            elif 25 <= bmi < 29.9:
                status = "Overweight 🟠"
            else:
                status = "Obese 🔴"

            st.markdown(f"**BMI: {bmi:.1f}**")
            st.caption(f"Status: {status}")

    with st.expander("💡 Daily Grind"):
        st.caption(get_motivation())

    st.markdown("---")
    st.caption("FITNESS TRACKER")

# --- LOAD DATA ---
df = db.fetch_all_data()

# =========================================================
#  VIEW 1: DASHBOARD
# =========================================================
if selected == "Dashboard":

    st.markdown(f"""
    <div>
        <h1 style='font-size: 2.5rem; font-weight: 800; margin: 0;'>
            {get_greeting()}, <span class='neon-text'>Champion</span>
        </h1>
        <p style='color: rgba(255,255,255,0.6); font-size: 1.1rem;'>
            Let's crush some goals today.
            Current Streak:
            <strong style='color:#FF4B2B'>
                {db.calculate_streak(df)} Days
            </strong> 🔥
        </p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3, col4 = st.columns(4)

    total_kcal = df['calories'].sum() if not df.empty else 0
    total_time = df['duration'].sum() if not df.empty else 0
    _, progress = db.get_weekly_progress(df)

    with col1:
        vis.metric_card("Workouts", f"{len(df)}", "🏋️")
    with col2:
        vis.metric_card("Kcal Burned", f"{total_kcal:,}", "🔥")
    with col3:
        vis.metric_card("Minutes", f"{total_time:,}", "⏱️")
    with col4:
        vis.metric_card("Weekly Goal", f"{int(progress * 100)}%", "🎯")

    col_chart, col_radar = st.columns([2, 1])

    with col_chart:
        if not df.empty:
            st.plotly_chart(
                vis.plot_calories_area(df),
                use_container_width=True
            )
        else:
            st.info("Log your first workout to unlock the timeline!")

    with col_radar:
        st.markdown("##### ⚖️ Training Balance")
        if not df.empty:
            st.plotly_chart(
                vis.plot_radar_balance(df),
                use_container_width=True
            )
        else:
            st.caption("No data yet.")

# =========================================================
#  VIEW 2: ANALYTICS
# =========================================================
elif selected == "Analytics":

    st.markdown(
        "## 🧠 <span class='neon-text'>Performance Analytics</span>",
        unsafe_allow_html=True
    )

    if df.empty:
        st.warning("No data found. Please log some workouts first.")
    else:
        c1, c2 = st.columns(2)

        with c1:
            st.markdown("#### 📊 Activity Distribution")
            dist_df = db.get_activity_distribution(df)
            if not dist_df.empty:
                st.bar_chart(
                    dist_df.set_index('activity_type')['duration']
                )

        with c2:
            st.markdown("#### 📉 Intensity Matrix")
            import plotly.express as px
            fig = px.scatter(
                df,
                x="duration",
                y="calories",
                color="activity_type",
                size="calories",
                title="Duration vs Calories Correlation"
            )
            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font_color="white"
            )
            st.plotly_chart(fig, use_container_width=True)

        # 🔥 FIXED HISTORY LOG (DATE ONLY)
        st.markdown("### 📋 History Log")

        display_df = df.copy()
        display_df['date'] = display_df['date'].dt.date

        st.dataframe(
            display_df.drop(columns=['id'])
            .style.background_gradient(cmap="Reds", subset=['calories']),
            use_container_width=True
        )

# =========================================================
#  VIEW 3: WORKOUTS
# =========================================================
elif selected == "Workouts":

    st.markdown(
        "## 📝 <span class='neon-text'>Log Activity</span>",
        unsafe_allow_html=True
    )

    c1, c2 = st.columns([1, 1.5])

    with c1:
        st.markdown("#### New Entry")
        with st.form("entry_form", clear_on_submit=True):
            date_in = st.date_input("Date", date.today())
            activity = st.selectbox(
                "Activity Type",
                ["Running", "Cycling", "Gym", "Yoga", "Swimming", "HIIT"]
            )
            duration = st.slider("Duration (mins)", 10, 180, 45)
            calories = st.number_input(
                "Calories",
                min_value=0,
                step=10,
                value=300
            )
            notes = st.text_area(
                "Notes",
                placeholder="How did you feel?"
            )

            if st.form_submit_button("🚀 Log Workout"):
                db.add_workout(
                    date_in, activity, duration, calories, notes
                )
                st.success("Entry Saved!")
                st.rerun()

    with c2:
        st.markdown("#### 🗑️ Manage Records")
        if not df.empty:
            df['label'] = df.apply(
                lambda x: f"{x['date'].date()} | {x['activity_type']} ({x['calories']} kcal)",
                axis=1
            )
            del_option = st.selectbox(
                "Select record to delete:",
                df['label'].tolist()
            )

            if del_option:
                row_id = df[df['label'] == del_option].iloc[0]['id']
                if st.button("Delete Selected Record", type="primary"):
                    db.delete_workout(row_id)
                    st.warning("Deleted successfully.")
                    st.rerun()
        else:
            st.info("No records to manage.")
