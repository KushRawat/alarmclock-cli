"""One-shot blocking alarm clock CLI. Stdlib only."""
import re
from datetime import datetime, time, timedelta

_TIME_RE = re.compile(r"^(\d{1,2}):(\d{2})$")
_DUR_RE = re.compile(r"^(\d+)([smh])$")
_UNIT_SECONDS = {"s": 1, "m": 60, "h": 3600}


def parse_when(token):
    """'HH:MM' -> datetime.time · '10s'/'25m'/'2h' -> timedelta · else None."""
    m = _TIME_RE.match(token)
    if m:
        hh, mm = int(m.group(1)), int(m.group(2))
        return time(hh, mm) if hh < 24 and mm < 60 else None
    m = _DUR_RE.match(token)
    if m:
        return timedelta(seconds=int(m.group(1)) * _UNIT_SECONDS[m.group(2)])
    return None


def next_occurrence(when, now):
    """Resolve a parsed value to an absolute datetime relative to `now`.

    A time-of-day at or before `now` rolls to tomorrow.
    """
    if isinstance(when, timedelta):
        return now + when
    target = datetime.combine(now.date(), when)
    if target <= now:
        target += timedelta(days=1)
    return target
