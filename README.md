# alarmclock-cli

One-shot blocking alarm clock CLI. Python stdlib only; pytest is the only dev dependency.
Built in a 30-minute timebox — the commit log is the decision trail.

## Run

    python alarm.py 07:30 standup 25m tea 10s demo

`HH:MM` = absolute (past times roll to tomorrow) · `10s`/`25m`/`2h` = relative ·
words after a time token label that alarm.

*(WIP — decisions/tradeoffs, non-goals, and "How I used AI" filled in at wrap.)*
