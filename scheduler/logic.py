from datetime import timedelta, datetime
from .utils import minutes

def schedule_tasks(free_intervals, tasks, min_chunk_mins=30, break_mins=5):
    scheduled = []
    tasks_sorted = sorted(tasks, key=lambda t: (t['priority'], t.get('deadline', datetime.max)))
    free = free_intervals.copy()

    for task in tasks_sorted:
        remaining = task['mins']
        while remaining > 0:
            placed = False
            for i, (fs, fe) in enumerate(free):
                interval_mins = minutes(fe - fs)
                if interval_mins < 1:
                    continue
                chunk = min(remaining, interval_mins)
                if chunk < min_chunk_mins and interval_mins >= min_chunk_mins:
                    chunk = min(min_chunk_mins, remaining)

                start = fs
                end = fs + timedelta(minutes=chunk)
                scheduled.append({'name': task['name'], 'start': start, 'end': end})
                remaining -= chunk

                # Update free interval
                new_intervals = []
                if end < fe:
                    new_intervals.append((end, fe))
                free = free[:i] + new_intervals + free[i+1:]

                placed = True
                break
            if not placed:
                break
        task['unscheduled'] = remaining
    return sorted(scheduled, key=lambda x: x['start'])
