from datetime import datetime, date, time, timedelta
from dateutil import parser

def to_dt(base_date: date, t: time):
    return datetime.combine(base_date, t)

def parse_time_str(s):
    if isinstance(s, time):
        return s
    if isinstance(s, str):
        return parser.parse(s).time()
    raise ValueError("Can't parse time")

def merge_intervals(intervals):
    if not intervals:
        return []
    intervals = sorted(intervals, key=lambda x: x[0])
    merged = [intervals[0]]
    for s,e in intervals[1:]:
        last_s, last_e = merged[-1]
        if s <= last_e:
            merged[-1] = (last_s, max(last_e, e))
        else:
            merged.append((s,e))
    return merged

def invert_intervals(blocked, day_start, day_end):
    free = []
    cur = day_start
    for s,e in blocked:
        if e <= day_start or s >= day_end:
            continue
        s_clamped = max(s, day_start)
        e_clamped = min(e, day_end)
        if s_clamped > cur:
            free.append((cur, s_clamped))
        cur = max(cur, e_clamped)
    if cur < day_end:
        free.append((cur, day_end))
    return free

def minutes(td):
    return td.total_seconds() / 60
