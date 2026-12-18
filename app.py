
import streamlit as st
import pandas as pd
import plotly.express as px
import time
from datetime import datetime, date

st.set_page_config(
    page_title="MindSpace",
    page_icon="🧠",
    layout="wide"
)

# ---------- SESSION DATA ----------
defaults = {
    "tasks": [],
    "habits": [],
    "journal": [],
    "focus_sessions": [],
    "timer_running": False,
    "timer_start": None,
    "timer_duration": 25,
    "timer_elapsed_before_pause": 0
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# ---------- DESIGN ----------
st.markdown("""
<style>
.stApp {
    background: #0b1020;
    color: #f1f5f9;
}
[data-testid="stSidebar"] {
    background: #11182b;
}
h1, h2, h3 {
    color: #e2e8f0;
}
div[data-testid="stMetric"] {
    background: #151e33;
    padding: 18px;
    border-radius: 14px;
    border: 1px solid #26334e;
}
.stButton button {
    border-radius: 9px;
}
</style>
""", unsafe_allow_html=True)

# ---------- SIDEBAR ----------
st.sidebar.markdown("# 🧠 MindSpace")
st.sidebar.caption("Your personal productivity workspace")

page = st.sidebar.radio(
    "WORKSPACE",
    [
        "🏠 Dashboard",
        "✅ Task Manager",
        "⏱️ Focus Timer",
        "🌱 Habit Tracker",
        "📔 Daily Journal",
        "📊 Analytics"
    ]
)

st.sidebar.divider()
st.sidebar.caption("Think clearly. Work intentionally.")

# ---------- DASHBOARD ----------
if page == "🏠 Dashboard":
    st.title("Good day. Welcome to MindSpace.")
    st.write("A little progress every day adds up.")

    completed = sum(1 for task in st.session_state.tasks if task["done"])
    total = len(st.session_state.tasks)
    focus_total = sum(s["minutes"] for s in st.session_state.focus_sessions)

    c1, c2, c3 = st.columns(3)
    c1.metric("Total Tasks", total)
    c2.metric("Completed", completed)
    c3.metric("Focus Minutes", focus_total)

    st.divider()

    left, right = st.columns(2)

    with left:
        st.subheader("Today's Priorities")
        today_tasks = [
            t for t in st.session_state.tasks
            if not t["done"]
        ]
        if today_tasks:
            for task in today_tasks[:5]:
                st.write(f"• **{task['name']}** — {task['priority']}")
        else:
            st.info("No pending tasks. Add something you want to accomplish!")

    with right:
        st.subheader("Your Habits")
        if st.session_state.habits:
            for habit in st.session_state.habits:
                done_today = date.today().isoformat() in habit["completed"]
                st.write(
                    f"{'🟢' if done_today else '⚪'} {habit['name']}"
                )
        else:
            st.info("Start building your daily habits.")

    st.divider()
    st.subheader("A thought for today")
    st.markdown(
        "> You don't need to have everything figured out. "
        "Just focus on the next small step."
    )

# ---------- TASK MANAGER ----------
elif page == "✅ Task Manager":
    st.title("Task Manager")
    st.write("Capture your tasks. Prioritize what matters.")

    with st.form("task_form", clear_on_submit=True):
        task_name = st.text_input("What needs to get done?")
        priority = st.selectbox(
            "Priority",
            ["High", "Medium", "Low"]
        )
        due_date = st.date_input("Due date", value=date.today())
        submitted = st.form_submit_button("＋ Add Task")

        if submitted:
            if task_name.strip():
                st.session_state.tasks.append({
                    "name": task_name.strip(),
                    "priority": priority,
                    "due": due_date.isoformat(),
                    "done": False
                })
                st.success("Task added!")
            else:
                st.warning("Please enter a task name.")

    st.divider()
    st.subheader("Your Tasks")

    if not st.session_state.tasks:
        st.info("Your task list is empty.")
    else:
        for i, task in enumerate(st.session_state.tasks):
            col1, col2, col3 = st.columns([5, 2, 1])

            with col1:
                checked = st.checkbox(
                    task["name"],
                    value=task["done"],
                    key=f"task_{i}"
                )
                st.session_state.tasks[i]["done"] = checked

            with col2:
                st.caption(f"{task['priority']} priority")
                st.caption(f"Due: {task['due']}")

            with col3:
                if st.button("🗑️", key=f"delete_task_{i}"):
                    st.session_state.tasks.pop(i)
                    st.rerun()

# ---------- FOCUS TIMER ----------
elif page == "⏱️ Focus Timer":
    st.title("Focus Timer")
    st.write("Work with intention. Take breaks. Repeat.")

    @st.fragment(run_every="1s")
    def focus_clock():
        running = st.session_state.timer_running
        duration = st.session_state.timer_duration * 60

        if running:
            elapsed = (
                st.session_state.timer_elapsed_before_pause
                + time.time() - st.session_state.timer_start
            )
        else:
            elapsed = st.session_state.timer_elapsed_before_pause

        remaining = max(0, int(duration - elapsed))
        minutes, seconds = divmod(remaining, 60)

        st.markdown(
            f"<h1 style='text-align:center;font-size:76px;'>"
            f"{minutes:02d}:{seconds:02d}</h1>",
            unsafe_allow_html=True
        )

        if running and remaining == 0:
            st.session_state.focus_sessions.append({
                "minutes": st.session_state.timer_duration,
                "date": date.today().isoformat()
            })
            st.session_state.timer_running = False
            st.session_state.timer_elapsed_before_pause = 0
            st.success("Focus session completed! Take a break.")
            st.rerun()

        if running:
            st.caption("🟢 Focus session in progress")
        else:
            st.caption("Ready when you are.")

    st.session_state.timer_duration = st.number_input(
        "Focus duration (minutes)",
        min_value=1,
        max_value=120,
        value=int(st.session_state.timer_duration),
        disabled=st.session_state.timer_running
    )

    focus_clock()

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("▶ Start / Resume", use_container_width=True):
            if not st.session_state.timer_running:
                st.session_state.timer_start = time.time()
                st.session_state.timer_running = True
                st.rerun()

    with col2:
        if st.button("⏸ Pause", use_container_width=True):
            if st.session_state.timer_running:
                st.session_state.timer_elapsed_before_pause += (
                    time.time() - st.session_state.timer_start
                )
                st.session_state.timer_running = False
                st.rerun()

    with col3:
        if st.button("↺ Reset", use_container_width=True):
            st.session_state.timer_running = False
            st.session_state.timer_start = None
            st.session_state.timer_elapsed_before_pause = 0
            st.rerun()

# ---------- HABIT TRACKER ----------
elif page == "🌱 Habit Tracker":
    st.title("Habit Tracker")
    st.write("Small habits. Meaningful change.")

    with st.form("habit_form", clear_on_submit=True):
        habit_name = st.text_input("Add a habit")
        add_habit = st.form_submit_button("＋ Add Habit")

        if add_habit:
            if habit_name.strip():
                st.session_state.habits.append({
                    "name": habit_name.strip(),
                    "completed": []
                })
                st.success("Habit added!")
            else:
                st.warning("Enter a habit name.")

    st.divider()

    today = date.today().isoformat()

    for i, habit in enumerate(st.session_state.habits):
        col1, col2, col3 = st.columns([5, 2, 1])

        with col1:
            done = st.checkbox(
                habit["name"],
                value=today in habit["completed"],
                key=f"habit_{i}"
            )

            if done and today not in habit["completed"]:
                habit["completed"].append(today)
            elif not done and today in habit["completed"]:
                habit["completed"].remove(today)

        with col2:
            st.caption(f"{len(habit['completed'])} days completed")

        with col3:
            if st.button("🗑️", key=f"delete_habit_{i}"):
                st.session_state.habits.pop(i)
                st.rerun()

    if not st.session_state.habits:
        st.info("Add your first habit to get started.")

# ---------- DAILY JOURNAL ----------
elif page == "📔 Daily Journal":
    st.title("Daily Journal")
    st.write("A quiet space for your thoughts.")

    journal_date = st.date_input("Journal date", value=date.today())
    mood = st.select_slider(
        "How are you feeling?",
        options=["😔 Low", "😐 Okay", "🙂 Good", "😄 Great"]
    )
    reflection = st.text_area(
        "What's on your mind?",
        placeholder="Write your thoughts, wins, lessons or plans...",
        height=180
    )

    if st.button("Save Journal Entry"):
        if reflection.strip():
            st.session_state.journal.append({
                "date": journal_date.isoformat(),
                "mood": mood,
                "reflection": reflection.strip()
            })
            st.success("Your entry has been saved for this session.")
        else:
            st.warning("Write something before saving.")

    st.divider()
    st.subheader("Past Entries")

    for i, entry in enumerate(reversed(st.session_state.journal)):
        with st.expander(f"{entry['date']} · {entry['mood']}"):
            st.write(entry["reflection"])

# ---------- ANALYTICS ----------
elif page == "📊 Analytics":
    st.title("Productivity Analytics")
    st.write("Understand your progress and patterns.")

    completed = sum(1 for t in st.session_state.tasks if t["done"])
    pending = len(st.session_state.tasks) - completed
    focus_total = sum(s["minutes"] for s in st.session_state.focus_sessions)

    a, b, c = st.columns(3)
    a.metric("Completed Tasks", completed)
    b.metric("Pending Tasks", pending)
    c.metric("Total Focus Time", f"{focus_total} min")

    st.divider()

    if st.session_state.tasks:
        task_data = pd.DataFrame([
            {"Status": "Completed" if t["done"] else "Pending"}
            for t in st.session_state.tasks
        ])
        counts = task_data["Status"].value_counts().reset_index()
        counts.columns = ["Status", "Count"]

        fig = px.pie(
            counts,
            names="Status",
            values="Count",
            hole=0.55,
            title="Task Completion"
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Add tasks to see your productivity analytics.")

    if st.session_state.focus_sessions:
        focus_data = pd.DataFrame(st.session_state.focus_sessions)
        daily = focus_data.groupby("date", as_index=False)["minutes"].sum()

        fig = px.bar(
            daily,
            x="date",
            y="minutes",
            title="Daily Focus Minutes",
            labels={"date": "Date", "minutes": "Minutes"}
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Complete focus sessions to see your focus chart.")

    st.divider()
    st.caption("MindSpace • Build better days, one step at a time.")
