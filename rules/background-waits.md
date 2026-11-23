# Waiting on background work

When the next step depends on a job finishing, the user expects to be told as
soon as it does — whether it succeeded or failed. A waiter that never fires is
expensive: the job sits finished for hours until the user happens to check in.
A waiter that fires immediately is worse, because it looks like completion.
Treat a waiter as code that has to be checked, not as a formality.

Prefer to have no separate waiter at all: run the job itself as the background
task (Bash with `run_in_background`), so the harness's completion notice is the
signal and carries the exit code.

When the job must run detached (`nohup`, a remote scheduler, a job that should
outlive the session), wait on something that identifies *this* job:

- **Process ID, not name.** Save `$!` at launch (`echo $! > job.pid`) and wait
  with `while kill -0 "$pid" 2>/dev/null; do sleep 30; done` or
  `tail --pid="$pid" -f /dev/null`. Do not match by name with `pgrep -f`: the
  shell running the waiter has the pattern in its own command line, so the
  pattern matches the waiter and the loop never ends. A PreToolUse hook blocks
  self-matching `pgrep -f`/`pkill -f` patterns.
- **New log lines only.** A condition like "log contains STOP" can be satisfied
  by a line from an earlier run. Use `tail -n 0 -F`, record the line count
  before launch and look only past it, or match a marker unique to this run.
- **Every way the job can end.** Match failure and process exit, not only the
  success marker; otherwise a crash leaves the waiter silent forever, which
  looks the same as "still running." Check that the filter matches the job's
  real output, including color codes or prefixes added by the logger.
- **Remote waits.** A waiter that polls over `ssh` stops working when the
  connection drops. Retrying transient failures is fine, but after several
  consecutive failures emit a line or exit, so the outage is reported instead
  of absorbed.

After arming a waiter, confirm that it is armed:

- the condition is currently false (the job is running; the marker is absent);
- a few seconds later the waiter is still running. A waiter that completes
  within seconds of launch is a broken waiter until shown otherwise — check
  the job directly before reporting it finished.

Monitor watches expire after at most 30 minutes. For a job that runs for hours,
use one background Bash waiter for the final outcome, and Monitor only for
intermediate events worth reporting. When a monitor expires, re-arm it unless
you have confirmed that another live waiter covers both completion and failure.

Before ending a turn to wait, make sure some live waiter will fire on every
outcome of every job the next step depends on. If none does, say so to the
user rather than implying that you will be notified.
