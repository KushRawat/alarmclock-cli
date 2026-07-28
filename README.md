# alarmclock-cli

One-shot blocking alarm clock CLI. Python stdlib only; pytest is the only dev dependency.
Built in a 30-minute timebox — the commit log is the decision trail.

## Run

    python3 alarm.py 07:30 standup 25m tea 10s demo

- `HH:MM` — absolute time; if already past today, rolls to tomorrow
- `10s` / `25m` / `2h` — relative to now (single unit, integer)
- Words after a time token label that alarm (no quotes needed)

Multiple alarms run soonest-first in one blocking process: live countdown line →
ring (macOS `afplay` Ping, terminal-bell fallback) → snooze prompt. At the prompt:
`s` = 5m, any time token (`10s`, `25m`, `07:30`) = snooze that long / until then,
Enter or anything else dismisses. Ctrl+C anywhere exits cleanly.

## Tests

    python3 -m pytest        # or: uv run --with pytest pytest -q

All tests target the pure core on a fake clock — the suite finishes in ~0.01s with
zero real waiting.

## Decisions & tradeoffs

- **Token-shape grammar, no argparse.** `HH:MM`/`25m` shapes are the discriminator
  between times and label words. One parsing loop, no flag-pairing ambiguity.
  Tradeoff: a label word that *looks* like a time (an alarm literally named "5m")
  starts a new alarm instead. Accepted.
- **Injected clock.** `next_occurrence(when, now)` takes `now` as a value, so
  rollover logic (past→tomorrow, midnight) is tested without waiting. The runtime
  loop is deliberately dumb (`tick 1s, recompute, sleep`) and gets **no tests** —
  all test effort lands on the pure functions.
- **Remaining time is recomputed from `now()` every tick**, never decremented — a
  laptop lid-close mid-countdown fast-forwards correctly on wake.
- **`afplay` primary, `\a` fallback** — modern terminals usually ship with the
  audible bell muted, so the bell is the backup, not the plan.
- **Anything but `s` at the prompt dismisses** — the failure mode of a typo at 7am
  should be silence, not another ring.
- **Naive datetimes; DST ignored.** A cross-DST alarm may drift an hour. Out of scope.
- **Ring blocks (~3 plays)** — async ringing needs threading, a non-goal.

## Non-goals

No daemon/cron, no persistence, no TUI framework, no threading, no compound
durations (`1h30m`).

## How I used AI

Claude Code as pair, me driving. I brought a draft scope/design/plan and had the AI
stress-test rather than replace it — its main contributions were catching that the
multi-alarm CLI grammar was undefined (→ token-shape grammar), inverting bell/afplay
priority, tick-and-recompute instead of one long sleep, and "don't test the dumb
loop." Code was generated slice by slice, small enough to review line by line; I
arbitrated every accept/reject. One commit per slice; messages record the decisions.
