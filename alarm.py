"""One-shot blocking alarm clock CLI. Stdlib only."""
import re
import subprocess
import sys
from datetime import datetime, time, timedelta
from time import sleep

SOUND = "/System/Library/Sounds/Ping.aiff"
SNOOZE = timedelta(minutes=5)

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


USAGE = "usage: alarm WHEN [label ...] [WHEN [label ...] ...]   (WHEN = HH:MM | 10s | 25m | 2h)"


def parse_args(argv):
    """Tokens -> list of (when, label). Time-shaped tokens start an alarm;
    the words after one form its label. Raises ValueError on bad input."""
    if not argv:
        raise ValueError(USAGE)
    alarms = []
    for tok in argv:
        when = parse_when(tok)
        if when is not None:
            alarms.append((when, []))
        elif alarms:
            alarms[-1][1].append(tok)
        else:
            raise ValueError(f"expected a time, got {tok!r}\n{USAGE}")
    return [(when, " ".join(words) or "alarm") for when, words in alarms]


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


def ring(label):
    print(f"\n\a*** ALARM: {label} ***", flush=True)
    for _ in range(3):
        try:
            subprocess.run(["afplay", SOUND], check=True,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except (OSError, subprocess.CalledProcessError):
            print("\a", end="", flush=True)
            sleep(0.5)


def countdown(target, label, now):
    while True:
        secs = int((target - now()).total_seconds())
        if secs <= 0:
            return
        hms = f"{secs // 3600:02d}:{secs % 3600 // 60:02d}:{secs % 60:02d}"
        print(f"\r{label!r} at {target:%H:%M:%S} — rings in {hms} ", end="", flush=True)
        sleep(1)


def main(argv):
    try:
        alarms = parse_args(argv)
    except ValueError as e:
        print(e, file=sys.stderr)
        return 2
    now = datetime.now
    queue = sorted((next_occurrence(when, now()), label) for when, label in alarms)
    try:
        while queue:
            target, label = queue.pop(0)
            countdown(target, label, now)
            ring(label)
            try:
                choice = input("snooze? s=5m, or e.g. 10s/25m/07:30 · Enter dismisses: ").strip().lower()
            except EOFError:
                choice = ""
            when = SNOOZE if choice == "s" else parse_when(choice)
            if when is not None:
                snooze_target = next_occurrence(when, now())
                queue.append((snooze_target, label))
                queue.sort()
                print(f"snoozed {label!r} until {snooze_target:%H:%M:%S}")
    except KeyboardInterrupt:
        print(f"\ncancelled — {len(queue)} alarm(s) abandoned")
        return 130
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
