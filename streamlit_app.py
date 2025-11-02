import streamlit as st
from datetime import date, datetime, timedelta
from scheduler.logic import schedule_tasks
from scheduler.utils import parse_time_str, to_dt, merge_intervals, invert_intervals
import pandas as pd


st.set_page_config(page_title="Smart Timetable — Scheduler", layout="wide")
st.title("Smart Timetable — Scheduler")

base_date = st.date_input("Date", date.today())

col1, col2 = st.columns(2)
with col1:
    day_start = st.time_input("Day start", datetime.strptime("08:00", "%H:%M").time())
    day_end = st.time_input("Day end", datetime.strptime("20:00", "%H:%M").time())

with col2:
    min_chunk_mins = st.slider("Minimum chunk (mins)", 5, 180, 30)
    break_mins = st.slider("Break between chunks (mins)", 0, 60, 5)

st.markdown("---")
st.header("Blocked intervals")
blocked_text = st.text_area(
    "Enter blocked intervals (one per line) in the form HH:MM-HH:MM or with datetimes. Example:\n12:00-13:00\n15:30-16:00",
    value="12:00-13:00\n15:30-16:00",
    height=120,
)

def parse_blocked(text):
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    intervals = []
    for ln in lines:
        if "-" not in ln:
            continue
        a,b = ln.split("-",1)
        t1 = parse_time_str(a.strip())
        t2 = parse_time_str(b.strip())
        dt1 = to_dt(base_date, t1)
        dt2 = to_dt(base_date, t2)
        if dt2 <= dt1:
            dt2 = dt2 + timedelta(days=1)
        intervals.append((dt1, dt2))
    return merge_intervals(intervals)

blocked = parse_blocked(blocked_text)

st.markdown("---")
st.header("Tasks (one per line)")
st.write("Format: name,minutes,priority[,deadline_time_optional]")
tasks_text = st.text_area(
    "Example:\nStudy A,120,1,18:00\nProject B,90,2\nReading,45,3,16:00",
    value="Study A,120,1,18:00\nProject B,90,2\nReading,45,3,16:00",
    height=160,
)

def parse_tasks(text):
    tasks = []
    for ln in text.splitlines():
        ln = ln.strip()
        if not ln:
            continue
        parts = [p.strip() for p in ln.split(",")]
        name = parts[0]
        mins = int(parts[1]) if len(parts) > 1 and parts[1] else 0
        priority = int(parts[2]) if len(parts) > 2 and parts[2] else 1
        deadline = None
        if len(parts) > 3 and parts[3]:
            t = parse_time_str(parts[3])
            deadline = to_dt(base_date, t)
        tasks.append({"name": name, "mins": mins, "priority": priority, "deadline": deadline})
    return tasks

tasks = parse_tasks(tasks_text)

day_start_dt = to_dt(base_date, day_start)
day_end_dt = to_dt(base_date, day_end)

free = invert_intervals(blocked, day_start_dt, day_end_dt)

if st.button("Schedule"):
    st.write("Scheduling tasks...")  # Debug output
    st.write(f"Free intervals: {len(free)}")
    st.write(f"Tasks to schedule: {len(tasks)}")
    
    scheduled = schedule_tasks(free, tasks, min_chunk_mins=min_chunk_mins, break_mins=break_mins)
    
    if not scheduled:
        st.error("No scheduled items produced — check inputs or free time.")
        st.write("Debug info:")
        st.write(f"- Free intervals: {free}")
        st.write(f"- Tasks: {tasks}")
    else:
        st.success(f"✓ Generated schedule with {len(scheduled)} time slots")
        # Minimal display: date, task, start time, end time
        rows = []
        for s in sorted(scheduled, key=lambda x: x["start"]):
            rows.append({
                "date": s["start"].strftime("%Y-%m-%d"),
                "task": s["name"],
                "start_time": s["start"].strftime("%H:%M"),
                "end_time": s["end"].strftime("%H:%M"),
            })
        df_min = pd.DataFrame(rows)
        st.table(df_min.sort_values(by=['start_time']))
