# The audit log

`plain job.plain --audit-log audit.jsonl` (or the `audit_log` policy setting) appends one JSON line per event. Each line carries the hash of the line before it, so a changed, removed or inserted line is detected by `plain --verify-audit audit.jsonl`.

| Event | Fields (besides seq, time in UTC, job, user, host) |
|---|---|
| `job_start` | Plain version, SHA-256 of the program, safe-mode flags, whether a policy applied, Python version, platform, process id |
| `file_read`, `file_write` | file name as written in the program, row count, whether it was streamed |
| `web_call` | method, host name only, result (`ok` or `failed`) |
| `policy_block` | what was blocked (a web host or a function name) |
| `job_end` | status, exit code, seconds, error message (first 300 characters), counts of rows, files, web calls, retries, AI calls, rows removed |

**It never records data values, web addresses with their query parts, passwords, keys or prompts.**

## How far can you trust it?
It is **tamper-evident, not tamper-proof**. Anyone who can rewrite the whole file can also recompute every hash. Make it strong by: shipping the file off the computer as it grows (to a log service or SIEM, which can read JSON lines), storing it where jobs can add lines but not edit them (append-only or write-once storage), and saving the last `hash` value somewhere separate now and then.
Several jobs may share one log file; writes are serialised with a lock file.
