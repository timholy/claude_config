#!/usr/bin/env python3
"""PreToolUse guard: deny `pgrep -f` / `pkill -f` patterns that match their own shell.

Claude Code runs each Bash and Monitor command as
`/bin/bash -c "source <snapshot> && ... eval '<command>' && pwd -P >| <file>"`,
and that wrapper shell (plus any subshell forked from it) lives as long as the
command does. `pgrep -f` and `pkill -f` match against full process command
lines, so a pattern written literally in the command also matches the wrapper.
`until ! pgrep -f "run.jl"; do sleep 20; done` then never ends,
`pgrep -f run.jl && echo alive` always reports "alive", and `pkill -f run.jl`
signals the shell that issued it.

For each pgrep/pkill invocation that uses -f, the pattern is extracted and
tested, as an extended regex, against the command text the wrapper carries.
Patterns that cannot match their own spelling (`'[r]un.jl'`, or anchored ones
like `'only=B-LAT$'`) pass. A self-matching pattern, or one that cannot be
checked because it contains a shell expansion, is denied with a message that
describes PID-based alternatives.
"""
import json
import re
import sys

# pgrep/pkill options (procps-ng) that consume the following word.
ARG_SHORT = set("dgGPstuUFrqO")
ARG_LONG = {
    "--delimiter", "--pgroup", "--group", "--parent", "--session", "--terminal",
    "--euid", "--uid", "--pidfile", "--runstates", "--signal", "--queue",
    "--ns", "--nslist", "--older", "--env", "--cgroup",
}
# `pkill -9`, `pkill -TERM`, `pkill -SIGUSR1`
SIGNAL_OPT = re.compile(r"-(?:\d+|(?:SIG)?[A-Z]{2,}\d*)$")

# pgrep/pkill as a command word: at the start of a line, or after whitespace,
# an operator, an opening paren/backtick/quote, or a path prefix.
INVOCATION = re.compile(r"(?:^|(?<=[\s;|&(`'\"!]))(?:[\w.~-]*/)*(pgrep|pkill)(?=[ \t])", re.M)

OPERATORS = set(";|&()<>`\n")

# A heredoc's body is executed only when it feeds a shell; otherwise it is data
# (a commit message, a file being written) and may mention pgrep freely.
HEREDOC = re.compile(r"<<-?[ \t]*(['\"]?)([A-Za-z_][\w-]*)\1")
SHELLS = {"bash", "sh", "zsh", "dash", "ksh", "ssh"}
EXPANSION = re.compile(r"\$[A-Za-z_{(0-9@*#?$!-]")

POSIX_CLASSES = {
    "[:digit:]": "0-9", "[:alpha:]": "a-zA-Z", "[:alnum:]": "a-zA-Z0-9",
    "[:upper:]": "A-Z", "[:lower:]": "a-z", "[:space:]": r"\s",
    "[:blank:]": r" \t", "[:xdigit:]": "0-9A-Fa-f",
}


def words(text):
    """Split `text` into shell words up to the first unquoted operator.

    Returns (word, has_expansion) pairs. This is an approximation of shell
    lexing: enough to recover the options and pattern of one simple command.
    """
    out = []
    i, n = 0, len(text)
    while i < n:
        while i < n and text[i] in " \t":
            i += 1
        if i >= n or text[i] in OPERATORS:
            break
        word, expands = [], False
        while i < n and text[i] not in " \t" and text[i] not in OPERATORS:
            ch = text[i]
            if ch == "'":
                j = text.find("'", i + 1)
                j = n if j < 0 else j
                word.append(text[i + 1:j])
                i = j + 1
            elif ch == '"':
                i += 1
                while i < n and text[i] != '"':
                    if text[i] == "\\" and i + 1 < n and text[i + 1] in '$`"\\\n':
                        word.append(text[i + 1])
                        i += 2
                        continue
                    if EXPANSION.match(text, i) or text[i] == "`":
                        expands = True
                    word.append(text[i])
                    i += 1
                i += 1
            elif ch == "\\" and i + 1 < n:
                word.append(text[i + 1])
                i += 2
            else:
                if EXPANSION.match(text, i):
                    expands = True
                word.append(ch)
                i += 1
        out.append(("".join(word), expands))
    return out


def without_data_heredocs(command):
    """Blank out the bodies of heredocs that are not fed to a shell."""
    lines = command.split("\n")
    out, k = [], 0
    while k < len(lines):
        line = lines[k]
        out.append(line)
        k += 1
        for m in HEREDOC.finditer(line):
            segment = re.split(r"&&|\|\||[;|&(]", line[:m.start()])[-1]
            fed_to_shell = any(w.rsplit("/", 1)[-1] in SHELLS for w in segment.split())
            delim = m.group(2)
            while k < len(lines) and lines[k].lstrip("\t") != delim:
                out.append(lines[k] if fed_to_shell else "")
                k += 1
            if k < len(lines):
                out.append(lines[k])
                k += 1
    return "\n".join(out)


def parse(argv):
    """Return (full, exact, icase, pattern, pattern_expands) for pgrep/pkill args."""
    full = exact = icase = False
    k = 0
    while k < len(argv):
        w, _ = argv[k]
        if w == "--":
            k += 1
            break
        if w.startswith("--"):
            name = w.split("=", 1)[0]
            full |= name == "--full"
            exact |= name == "--exact"
            icase |= name == "--ignore-case"
            k += 2 if (name in ARG_LONG and "=" not in w) else 1
            continue
        if w.startswith("-") and len(w) > 1:
            if SIGNAL_OPT.match(w):
                k += 1
                continue
            k += 1
            for pos, letter in enumerate(w[1:], start=1):
                if letter in ARG_SHORT:
                    if pos == len(w) - 1:
                        k += 1  # argument is the next word
                    break
                full |= letter == "f"
                exact |= letter == "x"
                icase |= letter == "i"
            continue
        break
    if k >= len(argv):
        return full, exact, icase, None, False
    pattern, expands = argv[k]
    return full, exact, icase, pattern, expands


def to_python_regex(ere):
    for cls, repl in POSIX_CLASSES.items():
        ere = ere.replace(cls, repl)
    return ere


def wrapper_cmdline(command):
    quoted = command.replace("'", "'\"'\"'")
    return ("/bin/bash -c source snapshot.sh 2>/dev/null || true && "
            f"eval '{quoted}' && pwd -P >| /tmp/claude-cwd")


def self_matches(pattern, exact, icase, command):
    flags = re.DOTALL | (re.IGNORECASE if icase else 0)
    try:
        rx = re.compile(to_python_regex(pattern), flags)
    except re.error:
        return None
    wrapper = wrapper_cmdline(command)
    if exact:
        return rx.fullmatch(wrapper) is not None
    return rx.search(wrapper) is not None or rx.search(command) is not None


def problems(command):
    found = []
    executable = without_data_heredocs(command)
    for m in INVOCATION.finditer(executable):
        tool = m.group(1)
        full, exact, icase, pattern, expands = parse(words(executable[m.end():]))
        if not full or pattern is None:
            continue
        if expands:
            found.append((tool, pattern, "contains a shell expansion, so it cannot be checked"))
            continue
        hit = self_matches(pattern, exact, icase, command)
        if hit is None:
            found.append((tool, pattern, "is not a regex this hook can check"))
        elif hit:
            found.append((tool, pattern, "matches the shell that runs this command"))
    return found


MESSAGE = """\
Blocked: {details}.

Claude Code runs every Bash and Monitor command as `bash -c "... eval '<command>'"`, \
and that shell stays alive while the command runs. `pgrep -f`/`pkill -f` match full \
command lines, so a pattern that appears in the command text also matches this shell: \
a wait loop on it never exits, `pgrep -f X && echo alive` is always true, and \
`pkill -f X` signals this shell.

Instead:
- Start the job in the same command and wait on its PID: \
`nohup julia script.jl > log 2>&1 & echo $! > job.pid`, later \
`pid=$(cat job.pid); while kill -0 "$pid" 2>/dev/null; do sleep 30; done` \
(or `tail --pid="$pid" -f /dev/null`).
- Better still, run the job itself as the background task, so its completion \
notification is the signal and no separate watcher is needed.
- If you must find a process by name, write the pattern so it cannot match its own \
text, e.g. `pgrep -f '[r]un.jl cheap'`, and do not also spell out the name \
elsewhere in the same command."""


def main():
    data = json.load(sys.stdin)
    if data.get("tool_name") not in ("Bash", "Monitor"):
        return
    command = (data.get("tool_input") or {}).get("command")
    if not command:
        return
    found = problems(command)
    if not found:
        return
    details = "; ".join(f"`{tool} -f` pattern `{pat}` {why}" for tool, pat, why in found)
    json.dump({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": MESSAGE.format(details=details),
        }
    }, sys.stdout)


if __name__ == "__main__":
    main()
